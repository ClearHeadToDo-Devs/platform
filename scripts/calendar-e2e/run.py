#!/usr/bin/env python3
"""Disposable localhost CalDAV contract tests. Run from the platform checkout.

The adjacent config templates are also the cookbook's executable example.
No real accounts, calendar endpoints, or existing workspace paths are accepted.
"""

import argparse
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import shutil
import socket
from string import Template
import subprocess
import sys
import tempfile
import time
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
START = datetime(2037, 1, 5, 9, tzinfo=timezone.utc)
BLOCK = "2037-01-05T09:00:00Z/2037-01-05T10:00:00Z"
MOVED = "2037-01-06T11:00:00Z/2037-01-06T12:00:00Z"
SERIES_ID = "01a2359c-0000-7000-8000-000000000004"
Calendar = None  # Loaded after preflight so missing tools produce one useful error.


class InfrastructureError(RuntimeError):
    pass


def require(condition, message):
    if not condition:
        raise AssertionError(message)


class Scenario:
    def __init__(self, binary, name, artifacts):
        self.binary = binary
        self.root = Path(tempfile.mkdtemp(prefix=f"{name}-", dir=artifacts))
        # Config's CLEARHEAD_* environment layer outranks --config. Never inherit
        # a host data_dir/workspace override into a disposable rehearsal.
        self.env = {key: value for key, value in os.environ.items()
                    if not key.startswith("CLEARHEAD_")} | {
            "HOME": str(self.root / "home"),
            "XDG_CONFIG_HOME": str(self.root / "config"),
            "XDG_DATA_HOME": str(self.root / "data"),
            "XDG_CACHE_HOME": str(self.root / "cache"),
            "XDG_STATE_HOME": str(self.root / "state"),
            "TZ": "UTC",
            "NO_PROXY": "127.0.0.1,localhost",
            "no_proxy": "127.0.0.1,localhost",
        }
        Path(self.env["HOME"]).mkdir()
        self.data = self.root / "data/clearhead"
        self.config = self.root / "clearhead.json"
        self.config.write_text(json.dumps({
            "data_dir": str(self.data), "plan_component": "vevent",
        }))
        # Port reservation is released immediately before starting Radicale.
        # A bind race is a setup ERROR, never a behavioural xfail.
        with socket.socket() as reservation:
            reservation.bind(("127.0.0.1", 0))
            self.port = reservation.getsockname()[1]
        self.base = f"http://127.0.0.1:{self.port}"
        self.collection = self.base + "/e2e/rehearsal/"
        self.server = None
        self.log = None

    def command(self, args, *, input=None, checked=True):
        with (self.root / "commands.log").open("a") as log:
            log.write(f"$ {args!r}\n")
            try:
                result = subprocess.run(
                    args, input=input, capture_output=True, cwd=self.root,
                    stdin=subprocess.DEVNULL if input is None else None,
                    env=self.env, timeout=45,
                )
            except (OSError, subprocess.TimeoutExpired) as error:
                raise InfrastructureError(str(error)) from error
            log.write(result.stdout.decode(errors="replace"))
            log.write(result.stderr.decode(errors="replace"))
            log.write(f"\nexit={result.returncode}\n")
        if checked and result.returncode:
            raise InfrastructureError(
                f"{args!r} exited {result.returncode}: "
                + result.stderr.decode(errors="replace")
            )
        return result

    def cli(self, *args, checked=True):
        # cwd is outside the checkout: a project .clearhead must not shadow --config.
        return self.command(
            [self.binary, "--config", str(self.config), *args], checked=checked,
        )

    def curl(self, method, url, *, body=None, headers=(), statuses=(200, 207)):
        target = urlsplit(url)
        if (target.scheme, target.hostname, target.port) != (
            "http", "127.0.0.1", self.port,
        ):
            raise InfrastructureError(f"refusing non-test endpoint: {url}")
        header_file = self.root / "curl-headers"
        body_file = self.root / "curl-body"
        args = [
            "curl", "--silent", "--show-error", "--noproxy", "*",
            "--connect-timeout", "2", "--max-time", "10",
            "--user", "e2e:throwaway-local-only", "--request", method,
            "--dump-header", str(header_file), "--output", str(body_file),
            "--write-out", "%{http_code}",
        ]
        for header in headers:
            args += ["--header", header]
        if body is not None:
            args += ["--data-binary", "@-"]
        result = self.command(args + [url], input=body)
        status = int(result.stdout)
        if status not in statuses:
            raise InfrastructureError(
                f"{method} {url}: HTTP {status}: {body_file.read_text()}"
            )
        return status, header_file.read_text(), body_file.read_bytes()

    def render(self, name, **values):
        template = Template((HERE / f"{name}.conf.in").read_text())
        (self.root / f"{name}.conf").write_text(template.substitute(
            ROOT=str(self.root), PORT=str(self.port), **values,
        ))

    def setup(self):
        self.render("radicale")
        (self.root / "users").write_text("e2e:throwaway-local-only\n")
        (self.root / "users").chmod(0o600)
        self.log = (self.root / "radicale.log").open("wb")
        self.server = subprocess.Popen(
            ["radicale", "--config", str(self.root / "radicale.conf")],
            cwd=self.root, env=self.env, stdout=self.log, stderr=subprocess.STDOUT,
        )
        for _ in range(100):
            if self.server.poll() is not None:
                raise InfrastructureError("Radicale exited; see radicale.log")
            try:
                with socket.create_connection(("127.0.0.1", self.port), timeout=.1):
                    break
            except OSError:
                time.sleep(.05)
        else:
            raise InfrastructureError("Radicale did not listen within five seconds")
        self.curl("MKCOL", self.base + "/e2e/", statuses=(201, 405))
        self.curl("MKCALENDAR", self.collection, body=b'''<?xml version="1.0"?>
<C:mkcalendar xmlns:D="DAV:" xmlns:C="urn:ietf:params:xml:ns:caldav">
<D:set><D:prop><D:displayname>ClearHead E2E</D:displayname>
<C:supported-calendar-component-set><C:comp name="VEVENT"/>
</C:supported-calendar-component-set></D:prop></D:set></C:mkcalendar>''',
                  headers=("Content-Type: application/xml",), statuses=(201,))
        self.cli("init", "--user", "--name", "calendar-e2e")
        self.cli("add", "charter", "Rehearsal", "--alias", "rehearsal")
        # A charter's collection is named by the id its document declares.
        document = (self.data / "charters/rehearsal.md").read_text()
        charter_id = next(line.removeprefix("id: ").strip()
                          for line in document.splitlines() if line.startswith("id: "))
        self.collection_dir = self.data / "plans" / charter_id
        self.collection_dir.mkdir(parents=True, exist_ok=True)
        self.render("vdirsyncer", COLLECTION=charter_id)
        self.command(["vdirsyncer", "--config", str(self.root / "vdirsyncer.conf"),
                      "discover", "clearhead"])

    def close(self):
        if self.server is not None:
            if self.server.poll() is None:
                self.server.terminate()
                try:
                    self.server.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    self.server.kill()
                    self.server.wait()
            if self.log is not None:
                self.log.close()

    def transport(self):
        return self.command([
            "vdirsyncer", "--config", str(self.root / "vdirsyncer.conf"),
            "sync", "clearhead",
        ], checked=False)

    def cycle(self):
        """Exactly the service order, stopping at the first failed step."""
        result = self.transport()
        if result.returncode:
            return "pull", result
        result = self.cli("sync", "calendar", checked=False)
        if result.returncode:
            return "clearhead", result
        return "push", self.transport()

    def sync(self):
        step, result = self.cycle()
        if result.returncode:
            raise InfrastructureError(f"cycle {step} exited {result.returncode}; see commands.log")

    def actions(self):
        result = self.cli("read", "actions", "--charter", "rehearsal", "--format", "json")
        return json.loads(result.stdout)["actions"]

    def add_action(self):
        self.cli("add", "action", "One-off rehearsal", "--charter", "rehearsal",
                 "--scheduled-at", BLOCK)
        return self.actions()[0]["id"]

    def resources(self):
        _, _, body = self.curl("PROPFIND", self.collection, headers=("Depth: 1",))
        result = {}
        for response in ET.fromstring(body).findall("{DAV:}response"):
            href = response.findtext("{DAV:}href")
            if not href or not urlsplit(href).path.endswith(".ics"):
                continue
            url = href if urlsplit(href).scheme else self.base + href
            _, headers, content = self.curl("GET", url)
            etag = next((line.split(":", 1)[1].strip() for line in headers.splitlines()
                         if line.lower().startswith("etag:")), None)
            if etag is None:
                raise InfrastructureError("CalDAV GET has no ETag")
            result[url] = (etag, content)
        return result

    def event(self):
        resources = self.resources()
        require(len(resources) == 1, f"expected one remote resource, got {len(resources)}")
        url, (etag, content) = next(iter(resources.items()))
        calendar = Calendar.from_ical(content)
        events = calendar.walk("VEVENT")
        require(len(events) == 1, f"expected one event, got {len(events)}")
        return url, etag, calendar, events[0]

    def put(self, url, calendar, etag=None):
        self.curl("PUT", url, body=calendar.to_ical(), headers=(
            "Content-Type: text/calendar; charset=utf-8",
            f"If-Match: {etag}" if etag else "If-None-Match: *",
        ), statuses=(201, 204))

    def edit_event(self, *, title=None, start=None):
        url, etag, calendar, event = self.event()
        if title:
            event["SUMMARY"] = title
        if start:
            event["DTSTART"].dt = start
            if "DTEND" in event:
                event["DTEND"].dt = start + timedelta(hours=1)
        self.put(url, calendar, etag)

    def add_habit(self):
        # Decision 64's rename, not an alias back to the retiring add-plan path.
        result = self.cli("add", "habit", "Daily rehearsal", "--charter", "rehearsal",
                          "--scheduled-at", BLOCK, "--rrule", "FREQ=DAILY;COUNT=3",
                          checked=False)
        require(result.returncode == 0,
                "Decision 64: add habit --rrule is not implemented: "
                + result.stderr.decode(errors="replace"))


def one_off_stays_one_action(s):
    action_id = s.add_action()
    for _ in range(3):
        s.sync()
    _, _, _, event = s.event()
    require("RRULE" not in event, "one-off became recurring")
    require(event.decoded("DTSTART") == START, "one-off event has the wrong start")
    require([a["id"] for a in s.actions()] == [action_id],
            "=one-off-dup: own calendar resource was realized as another Action")


def habit_becomes_one_series(s):
    s.add_habit()
    for _ in range(3):
        s.sync()
    _, _, _, event = s.event()
    require(event.decoded("DTSTART") == START, "Habit series has the wrong anchor")
    require(event["RRULE"].to_ical() == b"FREQ=DAILY;COUNT=3", "Habit rule changed")
    require(str(event["SUMMARY"]) == "Daily rehearsal", "Habit title changed")
    habits = s.data / "charters/rehearsal.habits.actions"
    require(habits.exists() and habits.read_text().count("R:FREQ=DAILY;COUNT=3") == 1,
            "Habit is not stored once in its charter's habits file")


def caldav_move_lands_on_action(s):
    action_id = s.add_action()
    s.sync()
    s.edit_event(start=START + timedelta(days=1, hours=2))
    s.sync()
    action = next(a for a in s.actions() if a["id"] == action_id)
    require(action["scheduledDateTime"] == MOVED,
            "=caldav-move-zone: CalDAV move stored the wrong schedule on the original Action; "
            f"expected scheduledDateTime={MOVED!r}, got {action['scheduledDateTime']!r}")
    require(action["name"] == "One-off rehearsal", "CalDAV move changed the Action title")
    s.sync()
    require(next(a for a in s.actions() if a["id"] == action_id) == action,
            "calendar move is not stable on the following cycle")


def caldav_retitle_lands_on_action(s):
    action_id = s.add_action()
    s.sync()
    s.edit_event(title="Phone title")
    s.sync()
    action = next(a for a in s.actions() if a["id"] == action_id)
    require(action["scheduledDateTime"] == BLOCK,
            "CalDAV retitle changed the Action schedule; "
            f"expected scheduledDateTime={BLOCK!r}, got {action['scheduledDateTime']!r}")
    # Core reconcile.rs:2894 currently pins VEVENT title imports as NoOp.
    require(action["name"] == "Phone title",
            "Decision 64: CalDAV retitle did not reach the original Action")
    s.sync()
    require(next(a for a in s.actions() if a["id"] == action_id) == action,
            "calendar retitle is not stable on the following cycle")


def caldav_series_edit_lands_on_habit(s):
    # Exercise the other Decision 64 direction: a phone-created series is a Habit,
    # not a legacy Plan or a bag of Actions. No future CLI command gates this test.
    calendar = Calendar.from_ical((
        "BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//ClearHead//E2E//EN\r\n"
        "BEGIN:VEVENT\r\nUID:" + SERIES_ID + "\r\nDTSTAMP:20370101T000000Z\r\n"
        "DTSTART:20370105T090000Z\r\nDTEND:20370105T100000Z\r\n"
        "SUMMARY:Phone series\r\nRRULE:FREQ=DAILY;COUNT=3\r\n"
        "END:VEVENT\r\nEND:VCALENDAR\r\n"
    ).encode())
    s.put(s.collection + "phone-series.ics", calendar)
    s.sync()
    s.edit_event(title="Moved phone series", start=START + timedelta(days=1, hours=2))
    s.sync()
    habits = s.data / "charters/rehearsal.habits.actions"
    require(habits.exists(), "Decision 64: phone series was not adopted as a Habit")
    text = habits.read_text()
    require("Moved phone series" in text and "R:FREQ=DAILY;COUNT=3" in text,
            "CalDAV series retitle/rule did not reach the Habit")
    require("@" + MOVED in text, "CalDAV series move did not reach the Habit")
    s.sync()
    require(habits.read_text() == text, "Habit changed again on the following cycle")
    s.event()  # Still one remote series, not a second resource.


def same_field_conflict_exits_2(s):
    action_id = s.add_action()
    s.sync()
    local_block = "2037-01-07T13:00:00Z/2037-01-07T14:00:00Z"
    # read actions gives a bare UUID, which the CLI reads as an alias.
    s.cli("update", "action", f"urn:uuid:{action_id}", "--scheduled-at", local_block)
    s.edit_event(start=START + timedelta(days=1, hours=2))
    step, result = s.cycle()
    require((step, result.returncode) == ("clearhead", 2),
            f"same-field conflict must stop at clearhead with exit 2, got {step}/{result.returncode}")
    action = next(a for a in s.actions() if a["id"] == action_id)
    require(action["scheduledDateTime"] == local_block,
            "conflict overwrote the local value; "
            f"expected scheduledDateTime={local_block!r}, got {action['scheduledDateTime']!r}")
    # No server-unchanged assertion here: cycle stops before the push, so it
    # cannot exercise a remote-write guard. Assert the actual conflict instead.
    result = s.cli("sync", "calendar", "--dry-run", checked=False)
    require(result.returncode == 2, "conflict was not left unresolved")


def workspace_snapshot(root):
    """Directories and exact bytes, including local Actions, sync state and vdir."""
    return {str(path.relative_to(root)): None if path.is_dir() else path.read_bytes().hex()
            for path in sorted(root.rglob("*"))}


def empty_or_moved_vdir_deletes_nothing(s):
    action_id = s.add_action()
    s.sync()
    remote = s.resources()
    require(len(remote) == 1, "safety test needs a populated server")
    plans = s.data / "plans"
    plans.rename(s.data / "plans-moved")
    for state in ("moved", "empty", "direct-empty", "force-empty"):
        if state != "moved":
            # A safe pull or ClearHead may have restored the directory. Reset
            # it before each empty probe, retaining vdirsyncer's status database.
            if plans.exists():
                shutil.rmtree(plans)
            s.collection_dir.mkdir(parents=True)
        before = s.resources()
        local_before = workspace_snapshot(s.data)
        if state in ("direct-empty", "force-empty"):
            # Bypass transport to check both ClearHead's refusal and the
            # explicit opt-in to accepting an emptied calendar (Decision 69).
            flags = ("--force-delete",) if state == "force-empty" else ()
            step, result = "clearhead", s.cli("sync", "calendar", *flags, checked=False)
        else:
            step, result = s.cycle()
        local_after = workspace_snapshot(s.data)
        after = s.resources()
        # Keep byte-exact server snapshots plus the stopping step even on FAIL.
        snapshots = {
            label: {href: {"etag": etag, "content_hex": content.hex()}
                    for href, (etag, content) in resources.items()}
            for label, resources in (("before", before), ("after", after))
        }
        with (s.root / "safety-probes.jsonl").open("a") as log:
            log.write(json.dumps({"state": state, "step": step,
                                  "returncode": result.returncode, **snapshots,
                                  "local_before": local_before, "local_after": local_after}) + "\n")
        require(before == remote and after == before,
                f"{state} vdir changed a server resource (href, ETag or content); "
                f"{step} exited {result.returncode}; see safety-probes.jsonl")
        if state == "direct-empty":
            require(result.returncode != 0, "direct-empty vdir must be refused with nonzero exit")
            require(local_before == local_after,
                    "direct-empty refusal changed local workspace bytes; see safety-probes.jsonl")
        actions = s.actions()
        if state == "force-empty":
            require(result.returncode == 0, "--force-delete failed to accept the emptied calendar")
            require(any(a["id"] == action_id and not a.get("scheduledDateTime") for a in actions),
                    f"--force-delete did not unschedule the original Action: {actions!r}")
            continue
        require(any(a["id"] == action_id and a.get("scheduledDateTime") == BLOCK for a in actions),
                f"=empty-vdir-unschedules: {state} vdir lost the original Action schedule; "
                f"expected scheduledDateTime={BLOCK!r} for Action {action_id}; "
                f"Actions now hold {actions!r}")


CHECKS = [
    ("01_one_off_stays_one_action_after_three_cycles", one_off_stays_one_action, False),
    ("02_habit_becomes_one_recurring_series", habit_becomes_one_series, True),
    ("03a_caldav_move_lands_on_action", caldav_move_lands_on_action, False),
    ("03b_caldav_retitle_lands_on_action", caldav_retitle_lands_on_action, False),
    ("04_caldav_series_edit_lands_on_habit", caldav_series_edit_lands_on_habit, False),
    ("05_same_field_conflict_is_held_with_exit_2", same_field_conflict_exits_2, False),
    ("06_empty_or_moved_vdir_deletes_nothing", empty_or_moved_vdir_deletes_nothing, False),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clearhead", default="clearhead", help="binary under test (built beforehand)")
    parser.add_argument("--artifacts", type=Path,
                        help="parent for throwaway workspaces and logs (default: a fresh private temporary directory; retained)")
    parser.add_argument("--scenario", choices=[name for name, _, _ in CHECKS], action="append")
    parser.add_argument("--list", action="store_true", help="list checks without requiring services")
    args = parser.parse_args()
    if args.list:
        for name, _, xfail in CHECKS:
            print(name + (" [XFAIL: Decision 64]" if xfail else ""))
        return 0
    binary = shutil.which(args.clearhead)
    missing = [tool for tool in ("radicale", "vdirsyncer", "curl") if not shutil.which(tool)]
    if not binary:
        missing.append(args.clearhead)
    global Calendar
    try:
        from icalendar import Calendar
    except ImportError:
        missing.append("Python icalendar (install requirements.txt)")
    if missing:
        print("ERROR: missing prerequisites: " + ", ".join(missing), file=sys.stderr)
        print("No scenarios ran; see the Radicale/vdirsyncer cookbook for the host command.", file=sys.stderr)
        return 2
    if args.artifacts is None:
        args.artifacts = Path(tempfile.mkdtemp(prefix="clearhead-calendar-e2e-"))
    args.artifacts = args.artifacts.resolve()
    if any((parent / ".clearhead").is_dir()
           for parent in (args.artifacts, *args.artifacts.parents)):
        parser.error("--artifacts must be outside any project .clearhead workspace")
    args.artifacts.mkdir(parents=True, exist_ok=True, mode=0o700)
    failures = 0
    counts = dict(PASS=0, FAIL=0, XFAIL=0, XPASS=0, ERROR=0)
    for name, check, xfail in CHECKS:
        if args.scenario and name not in args.scenario:
            continue
        scenario = Scenario(str(Path(binary).resolve()), name, args.artifacts)
        detail = ""
        try:
            scenario.setup()  # Infrastructure errors never count as expected failures.
            try:
                check(scenario)
            except AssertionError as error:
                detail = str(error)
                status = "XFAIL" if xfail and detail.startswith("Decision 64:") else "FAIL"
            else:
                status = "XPASS" if xfail else "PASS"
                if xfail:
                    detail = "Decision 64 now passes: remove the expected-failure marker in a test commit"
        except Exception as error:
            status, detail = "ERROR", str(error)
        finally:
            scenario.close()
        counts[status] += 1
        failures += status in ("FAIL", "XPASS", "ERROR")
        print(f"{status}: {name}" + (f": {detail}" if detail else ""), flush=True)
        print(f"  artifacts: {scenario.root}", flush=True)
    print(" ".join(f"{status}={count}" for status, count in counts.items()))
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
