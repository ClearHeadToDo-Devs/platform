---
type: Fact
title: Architectural Decisions
description: Aggregate log of key architectural decisions for the ClearHead Platform, each with context, rationale, alternatives, and trade-offs.
status: stable
generated: { by: human:Darrion, at: 2025-11-01 }
---

**Last Updated:** December 29th 2026 **Status:** Living Document

This document records decisions that bind more than one repository: the specification, repository topology, and shared tooling. A decision only one repository must honor lives in that repository's `docs/DECISIONS.md` (see [Where knowledge lives](CONTRIBUTING.md#where-knowledge-lives)). Some older entries below predate that split. Each decision includes context, rationale, alternatives considered, and trade-offs.

---

## Decision 80: Checks for Coherence Are Opt-In; Participation Is Never Assumed

Decided by Darrion on 2026-12-29, after asking whether a central database should replace the files to keep the data
sound. The files stay the authority (Decision 19); this settles where their mess has to stop.

- **A working copy may be messy.** Hand edits are accepted as they come, and `doctor` reports on them (Decision 34).
- **The gate refuses only a change that adds a `doctor` Error.** Errors already there are reported, never blocking, so
  a workspace in a bad state can be fixed gradually. Warnings and Info never block.
- **Enforcing it is each repo's choice.** ClearHead ships the check and turns it on for no one: "this would be an opt-in
  feature that someone knowingly puts into their pipelines".
- **Platform and its submodules opt in,** "because this is literally the site of its invention".
- **No commit has to have an action.** Coherence asks only those who change `.clearhead/` not to break it. Participation
  (every change links to an action) asks everyone to know ClearHead, so it is a separate choice and no default.

**Alternatives rejected:** a database as the authority (it gives up plain-editor writes, and merged branches would still
need checking); refusing every commit while any Error exists (one old Error blocks unrelated work, and its own partial
fix); requiring an action per commit ("that may even force US to contort ourselves into making contrived actions just so
we can check them off in the same commit").

**Trade-off accepted:** debt can build up as warnings, and small changes leave no trace in ClearHead beyond Git's.

**Left open:** how a reference to an action in a workspace out of view is reported (Decision 79 scopes resolution), and
whether the gate also runs in CI or only in local hooks.

---

## Decision 79: A UUID Identifies Everywhere; the Workspaces in View Resolve It

Decided by Darrion on 2026-12-29, asking whether the focus stop hook should find an action's workspace from its UUID
alone: "is the separation again a feature not a bug? because in order for you to be able to search any uuid possible,
you need to SEE every uuid possible and be able to query it and this situation started so i didnt need to do some funky
search through the computer for workspace folders".

- **Identity is global.** An entity's IRI is `urn:uuid:<id>`, with no workspace in it (`ontology.md`, IRIs).
- **Resolution is scoped.** A reference resolves only among the workspaces in view: the current one and its
  `additional_workspaces` (`workspace.md`, Query Scope). Nothing searches the machine for workspaces, and the graph
  carries no storage facts (`ontology.md`).
- **A caller outside every workspace supplies the scope.** The focus hook carries the workspace with the session, from
  start (nvim knows the buffer's file) to stop. Darrion chose to carry it "for now"; the facilitator recommends the root
  path over `workspace_name`, since a name only resolves among the workspaces already in view.

**Consequence:** `workspace.md` Query Scope states the rule in one sentence. Before, it had to be read out of
`ontology.md` and `workspace.md` together.

**Alternative rejected:** a machine-wide list of workspaces (a global `additional_workspaces`), so any UUID resolves from
anywhere. It needs a registry kept up to date, or a crawl, and one key would then mean two things: what exists on this
machine, and what this project sees (platform sees its submodules; a submodule sees less, by design). How the two could
relate is left open as `=workspace-scope-layers`.

**Trade-off accepted:** an action moved to another workspace breaks a path carried for it; that is rare, and it fails
loudly.

---

## Decision 78: The Language Server Is the Shared Editor Layer; Hints Signal and Hover Reads

Decided by Darrion on 2026-12-29 with the facilitator, while starting LSP hover for notes (`=notes-render`): "this is a
great usecase for inlay hints to be used and then yes the tooltip can be an overlay with headers for dates and a
message, allowing it to be a system layer on top of our api while ALSO taking away the need from the editor", and "i
like the idea of having the lsp be relatively powerful so we can leverage this over several tools".

- **Hover shows the entity the token under the cursor names.** A predecessor reference, or `*` when present, names
  another entity; anything else on an action line names that action. No sigil is added for structure: in the file the
  parent sits above and the children below, and where an action is off-screen (a referenced one) its card carries it.
- **An inlay hint signals notes**, only on an action that has some. Its tooltip holds the notes as Markdown: VS Code
  shows it, and nvim, which draws no hint tooltips, reads the same Markdown through hover.
- **Writing a note stays a client command** (`jot`), since a server cannot prompt for text.
- **Notes are rendered as Markdown once, in Core,** for hover and the tooltip; editors stop rendering notes themselves.
- **No code lens for notes.** A lens is for a verb with an effect outside the text, like running a test: reading notes
  would duplicate hover, and VS Code gives each lens a line above the action. A change of state is an edit at the
  cursor, so it is a code action, which can also list each target state and a follow-up.
- **The language server is a frontend over `clearhead_core`, like the CLI** (Decision 67): its features call Core and
  hold no logic of their own, so every editor gets them.

**Consequence:** the nvim notes renderer (`notes.lua`) goes once hover shows notes, and the plugin enables inlay hints
for actions buffers.

**Alternatives rejected:** a code lens with the note count (duplicates hover, costs a line per action in VS Code); an
nvim extmark that counts notes (nvim only).

**Trade-off accepted:** a user who turns inlay hints off loses the signal, and nvim users get no tooltip preview.

---

## Decision 77: The Sync Host Owns the Time Zone

Decided by Darrion on 2026-12-18, after a live test of Habit sync: the phone moved two occurrences of the floating
Weekly review and named each by a Los Angeles time, so neither matched its floating slot. "server owns this i think, so
changes in tz from the server are taken as the definition while the phone, which might be travelling and emitting
different tzs will be normalized into a single schedule which is set for a specific tz rather than doing something
funky where we have mixed structures. if the tz needs to change we change the server tz not the phone thats the
standard". And on writing it out: "its the servers zone as the server owns the timezone designation ... if we ARE
travelling and it needs to be converted someone can put the tz in there".

- **A time written without a zone means the sync host's zone.** The host is the machine that runs `clearhead sync
  calendar`, and its zone is the system's (tiny-server: America/Los_Angeles). It applies to one-off Actions and Habits alike.
- **Sync writes that zone to the calendar.** Such a time goes out with the host's TZID, never as a floating time, so
  every device shows the same moment wherever it is.
- **A zoned time from the calendar is converted into the host's zone.** That includes a `RECURRENCE-ID` naming the
  occurrence an override moves: it picks out the slot at that moment in the host's zone. An override that matches no
  slot is held and reported, never kept silently.
- **Another zone is written explicitly.** A time that must stay in a different zone (travel) carries its zone in the
  text, which waits on `=zone-suffix` (RFC 9557). To move the whole schedule, change the host's zone.

**Consequence:** `ics_schedule_spec.md` changes where it preserves a floating frame and keys a floating slot: a
workspace time without a zone is no longer floating on the calendar. A Habit written without a zone keeps its floating
slot keys whether the calendar holds it floating or in the host's zone, so its occurrence ids never change (corrected
2026-12-18 while building it: no re-keying is needed). A host whose zone has no IANA name writes such a time floating.
All-day (DATE) times are unchanged.

**Alternative rejected:** matching an override by its clock time in the zone the phone wrote (the facilitator's
proposal): it keeps the calendar floating, so a travelling phone and the server would hold the schedule in different
zones.

**Trade-off accepted:** hosts that sync one workspace must share a zone; a phone abroad shows the schedule in the
host's zone, not local time.

**When the host's zone changes** (decided by Darrion on 2026-12-19, "b i think keeps the system in sync best"): a time
sync wrote in the previous host zone keeps its wall time. Sync recorded the zone it wrote, so a calendar time still in
that zone is its own write, not a phone edit: it reads as a time without a zone, and is written again in the new host
zone. The text never changes, 12:00 stays 12:00 in the new zone, and moves waiting for their occurrence keep matching.
This covers renaming the zone (tiny-server's `US/Pacific` to `America/Los_Angeles`) and moving the server alike.
Found rehearsing that rename on a copy of the tiny-server hub: the series read as a phone edit in another zone, so it
conflicted on every run, and a waiting move was dropped as naming no occurrence. Rejected: treating a zone and its
tzdata aliases as one (covers a rename only), and keeping the old zone name.

---

## Decision 76: Doctor Reports on Its Own Machine

Decided by Darrion on 2026-12-17, for `=sync-conflicts-in-doctor` (which machine should report a calendar conflict?).
"the doctor runs locally we arent going to do a network hop but instead we might just run doctor on the tiny server with
some mechanism to send the results out when necessary"

- **Doctor reads only the machine it runs on.** It neither asks another machine nor carries another machine's findings.
- **A calendar conflict is reported where the sync that found it runs.** Merge bases are local to that machine, and only
  they tell a conflict from an edit still waiting to sync. Each sync records the items it left undecided beside its
  bases, and doctor reports those that still disagree.
- **Passing a report on belongs to the host.** A scheduler runs `clearhead doctor --json` and sends the findings it cares
  about; the calendar ones have codes starting `calendar-`. How tiny-server does that is personal-os's to decide.

**Alternative rejected:** a tracked file of open conflicts that git carries to every machine: a new synced format that
is out of date between cycles.

**Trade-off accepted:** until a host sends reports on, the desktop says nothing about a conflict tiny-server found.

---

## Decision 75: ClearHead's Calendars Are Its Own

Decided by Darrion on 2026-12-17, answering personal-os `=calendar-new-collection` (should the sync cycle discover a new
charter's collection itself?). "clearhead calendars are their own thing and we want to avoid people just making a
charter because they made a calendar". And on discovery: "that i think can be a runbook because again we dont want to
bake in vdirsyncer work".

- **Only ClearHead's collections sync.** A transport syncs the collections ClearHead created under `plans/` and never
  pulls a calendar made only on the server down as a new collection; with vdirsyncer, `collections = ["from a"]`.
  Events added from a phone to a ClearHead calendar still sync. A calendar is not a way to make a charter.
- **Discovery is a runbook step.** Neither ClearHead nor a host's sync cycle runs `vdirsyncer discover`. When a charter
  gets its first Plan, an operator discovers its collection and names the new remote calendar once.

**Corrections to Decision 74**, found applying it on tiny-server (2026-12-16): ten alias-named collections existed
there, not only SRR's; they were moved by hand, as that decision expected. And the first `metasync` after discovery
creates a calendar stops on a `displayname` conflict, because Radicale reports its path (`user/<id>`) as the name;
the scratch measurement had not covered a calendar vdirsyncer itself created. Setting the name once on the server
resolves it, and later metasyncs keep it current.

**Consequence:** the CLI cookbook and personal-os's `vdirsyncer.conf` use `["from a"]`, and personal-os's
`docs/services-sync.md` carries the new-calendar runbook; `=calendar-new-collection` closes.

**Alternatives rejected:** `["from a", "from b"]` (a server-made calendar arrives as an unowned collection that
blocks sync); marking ClearHead calendars by a metadata property (vdirsyncer cannot filter on one, so it needs a
script of ours); discovering in the cycle (vdirsyncer work baked into the host's loop).

**Trade-off accepted:** a new charter's events reach the calendar only after someone runs the runbook.

---

## Decision 74: A Charter's Calendar Collection Is Named by Its Id

Decided by Darrion on 2026-12-16, changing the collection path in `workspace.md` (Plans). `clearhead rename charter`
(0.9.0) moves a charter's collection, because its path came from the charter's anchor. To a sync tool a moved collection
is a new calendar beside an emptied one, and ClearHead must not drive the transport to repair that (Decision 31). "its
an overall better format for exactly this reason better to have actual data and it makes the work more consistent and
simple"

- **The collection is `plans/<id>/`**, the charter's declared UUID in canonical lowercase form. A rename, a move or a
  new parent never moves it. The root is no exception: `next` stops being a collection name.
- **A charter without a declared `id` owns no collection.** A folder name persists identity, and an ephemeral identity
  is never persisted (`workspace.md` Concept Identity). Sync leaves that charter's Plans out with a warning; doctor
  already reports the missing `id`.
- **The name travels as metadata.** ClearHead writes each collection's `displayname` file, the vdir convention, with the
  charter's alias and keeps it current. A transport that syncs metadata (vdirsyncer `metasync` with
  `metadata = ["displayname"]`) shows the alias as the calendar's name; one that does not shows the id.
- **No migration code.** A collection at its old path is unowned, which doctor already reports as an error. As in
  Decision 31, existing files are fixed by hand before 1.0. On 2026-12-16 one collection existed across our workspaces
  (SRR's `plans/next`, one event, not synced).

**Measured** (2026-12-16, Radicale 3 and vdirsyncer 0.21, scratch): without metasync the server names the calendar
`test/<uuid>`; with metasync it reads the alias, and after the alias changes, the next metasync renames it in place, with
no new collection.

**Consequence:** rename stops moving collections and loses that code; the cookbook makes metasync part of the setup;
`=rename-collection-transport` closes.

**Alternatives rejected:** ClearHead running vdirsyncer or the server on rename (crosses Decision 31's boundary, and the
cookbook forbids automating `--force-delete`); keeping anchor paths and documenting the transport steps (a known gap on
every rename).

**Trade-off accepted:** `plans/` lists ids, not names, and a transport without metadata sync shows ids on the phone.

---

## Decision 73: A New UID Is a New Event

Decided by Darrion on 2026-12-15, amending Decision 57, on the questions in
[the UID replacement proposal](history/uid-replacement-proposal.md). Some phone clients give an event a new UID when it
is edited: DAVx5 on "does not repeat" and on a "this and following" split. Decision 57 held a suspected replacement
until the user linked it, but telling a suspect from a new event means modelling one client's habits, and the hold
puts a step in front of sync for an edge case. "sticking to the spec is important and we have to deal with the issues
outside of that core."

- **The UID is the event's identity, as RFC 5545 says.** An event whose UID ClearHead does not track is new and is
  taken in by the rule for its kind (Decision 64), whatever else was deleted or cut short in the same sync. Sync holds
  nothing and links nothing.
- **What the client did is what sync sees.** "Does not repeat" through DAVx5 is a series deleted and a one-off created;
  a split is a series given `UNTIL` and a new series. Each part syncs on its own.
- **Native identity does not cross a UID replacement.** Decision 57's confirmed link, the hold, and doctor's report of
  held relationships are withdrawn. A duplicate is visible and is cancelled by hand.
- **A series deleted on the calendar completes its Habit.** The user meant it, so sync marks the Habit `[x]` with that
  day's `%` and asks nothing; it is archived like any closed line, and its open occurrences stay open. A closed
  Habit's deleted event stays deleted. "lets assume the tools are working and if something is gone that was the
  intention of the user"; "we dont literally remove it from the file like a caveman we consider that a graceful
  closure."
- **A series that runs out leaves its Habit open.** When an open Habit's rule has no slot left (`UNTIL` passed or
  `COUNT` spent), lint W019 says so, and the user completes the Habit or extends the end.

**Consequence:** sync needs no replacement detection; `=core-habit-links` shrinks to tests that pin both DAVx5 cases
as new events. `process.md` (Kind changes and identity, Habits) and `linting.md` (W019) change to match; the
deletion rule and W019 are `=deleted-series-completes` and `=ended-series-lint`.

**Left open:** whether a check reports possible duplicates, and where: doctor's rules are integrity, and a possible duplicate is not
an integrity fault.

**Alternatives rejected:** holding a new event only when a tracked one was deleted or cut short in the same sync
(built around one client, and misses a replacement spread over two syncs); holding every new event until linked or
taken in (a step before every phone-made event reaches ClearHead, reversing Decision 64's adoption).

**Trade-off accepted:** after a UID replacement the work's history is split across two entities, the old one keeping
its occurrences, and a duplicate exists until it is cancelled. A series deleted by mistake completes its Habit, and
reopening it is a hand step.

---

## Decision 72: XDG Variables Apply on Every OS, Else the OS Default

Decided by Darrion on 2026-12-15, after archive-on-save failed on every save on Windows. `configuration.md` required
the Linux XDG defaults on every system and `workspace.md` said `%APPDATA%` on Windows; the CLI followed one page and
the Neovim plugin the other, so they looked for the user workspace in different folders. "my instinct is to respec the
xdg variables but without it yes we can default to the os default." A set, absolute `XDG_CONFIG_HOME`,
`XDG_DATA_HOME` or `XDG_STATE_HOME` is used on every system; unset, each system's own default applies (Linux
`~/.config` and `~/.local`, macOS `~/Library/Application Support`, Windows `%APPDATA%` and `%LOCALAPPDATA%`).

**Consequence:** every client resolves these the same way, so the CLI, the language server and editor plugins agree.
On macOS and Windows, config and data share one folder; their file names do not collide.

**Alternatives rejected:** the Linux defaults on every system (unexpected on Windows and macOS, and the CLI's `dirs`
crate already used the system folders); system folders that ignore a set XDG variable (a user who sets one means it).

---

## Decision 71: Process Lives at the Reporting Level

Decided by Darrion on 2026-12-08, in conversation with the facilitator, while specifying `doctor`. The ontology says
what entities exist, what state each is written in and how they relate. A process says what those facts mean for
attention: what is engaged, what needs a look. Process structures the specification describes are implemented as
reports, named queries over the application graph that ship as defaults and are changed through the standard query
configuration (a project's `.clearhead/queries/`, the user's `<config>/queries/`), not as rules inside Core. A
charter's `state` stays data; what `New` means for engagement is the default process's report. The ontology already
draws this line: `charters.schema.json` says engagement eligibility is derived and not serialized.

**Consequence:** `doctor`'s built-in checks are integrity checks, wrong under any process: syntax, identity,
references, sidecars and configuration. Process checks become reports. process.md's admission and contradiction rules
become the default process rather than rules of the data, and Core's engagement filter becomes a query.

**Alternatives rejected:** process rules in Core behind configuration switches (each new way of working needs a Core
change); process checks as fixed `doctor` rules (one way of working would define a healthy workspace).

**Left open:** how a report declares itself a check and its level, so `doctor` can run it; whether a project query
overrides a built-in of the same name.

---

## Decision 70: An Area of Focus Is an Objective That Is Maintained

Decided by Darrion on 2026-12-07, in conversation with the facilitator. An area of focus (car, health, a product) is
an objective file whose state is kept up rather than reached once, as ontology Decision 2 already allows ("achieved
once or maintained"). Areas get no document type, config list or tag of their own. A charter that serves an area
names it in `objectives:`, and narrower objectives sit under it as sub-objectives. This settles the question
Decision 43 left open. The structure exists today, so nothing in the specification or Core has to change for it.

**Consequence:** `doctor` reports a charter that names no objective as information, not a warning (the inbox and
someday-maybe have none by design), and does the same for a `New` charter holding open actions; an in-progress
action under a `New` charter stays a warning (process.md). That needs an information level in `doctor`
(platform =doctor-planning-warnings).

**Amended 2026-12-08:** a `New` charter's actions that are not in progress get no finding at all; that is
planning. Both remaining checks are process, so under Decision 71 they become reports rather than `doctor` rules.

**Alternatives rejected:** areas as a workspace config list that charters and objectives reference (a second list
beside `objectives/` saying the same thing); areas as contexts (Decision 43).

**Left open:** whether an objective may hold actions and habits directly, so an area's loose work lives under it
(the areas-and-inbox charter's step 2).

---

## Decision 69: An Emptied Calendar Is Refused, Not Synced, Unless Forced

Decided by Darrion on 2026-12-05 (assistant discussions/empty-collection.md): "a good conservative default with
the option to override". A deletion in one charter's calendar collection is a deletion: the Action is unscheduled,
as specifications process.md (Plans) says, even when it was the collection's last event. But when the whole plans
vdir is missing, or every collection with sync history is empty, `clearhead sync calendar` changes nothing and
exits nonzero, because that is what an unmounted drive or a failed pull looks like. `--force-delete` confirms a
deliberate wipe. This follows vdirsyncer (a completely emptied storage needs `--force-delete`), Unison
(`confirmbigdel`) and Syncthing (a folder without its marker is stopped).

**Consequence:** in the normal cycle vdirsyncer guards each collection on the server side and ClearHead guards the
whole vdir on the local side. calendar-e2e scenario 06 expects the refusal.

**Alternatives rejected:** deferring any emptied collection that has history (run 20261205-044224: it deferred a
charter an Action was moved into, duplicated that Action, and left charters stuck with no way out); treating a
missing directory as absent but an empty one as deletion (relies on failures removing directories, unverified).

**Trade-off:** a single charter's collection emptied by accident, then synced by hand, loses its Actions' `@`
times. The Actions stay.

---

## Decision 68: Calendar Sync Is Tested End to End Here, Through a Real CalDAV Server

Decided by Darrion on 2026-12-02 (assistant discussions/calendar-e2e.md). The end-to-end scenarios for calendar
sync, Decision 64's mirror run through vdirsyncer and a real Radicale, live in this repository, together with the
guidance for setting that chain up yourself. They test ClearHead's behaviour, so they fail where it gets fixed.
personal-os runs the same scenarios against its services image as a short deployment check.

**Consequence:** one setup guide, not two; it grows from the clearhead-cli cookbook
(`docs/cookbook/radicale-vdirsyncer.md`). Sandbox workers can run the scenarios only once the sandbox carries
Radicale and vdirsyncer.

**Trade-off:** these tests need two outside programs, Radicale and vdirsyncer, that the Core gate does not.

---

## Decision 67: A Consumer That Links Core Reads `.actions` Only Through Core

Decided by Darrion on 2026-11-29 (assistant discussions/parser-boundary.md), after the C4 drafts showed code outside
Core reading the tree-sitter grammar for meaning. A Rust consumer that links Core, today the language server, parses
and walks `.actions` only through Core's API; it does not depend on `tree-sitter-actions`, so the grammar's node names
are Core's concern alone; once the code has moved, the Structurizr arrow runs from the LSP to Core, not the parser. An editor plugin is
different: it installs the parser beside itself, may run without the CLI, and must not raise an error when the CLI is
missing, so it may use the grammar directly, for highlighting and for its own queries. Those queries ship with the
grammar in `tree-sitter-actions/queries/actions/`, installed the standard way nvim-treesitter installs a parser's queries,
and the plugin uses those where it can instead of writing its own in Lua. `clearhead read --query`, which embeds its
own tree-sitter queries, retires in favour of `clearhead query`: overlapping interfaces are confusing and bug prone.
The aim is a C4 structure where each arrow has one reason and each job one interface.
Builds on [Decision 63](#decision-63-the-structurizr-model-is-part-of-how-we-work).

**Trade-off:** Core must expose what the LSP now walks the tree for (the node at the cursor, buffer parsing), and how
much of `providers.rs` (548 lines) moves is not measured. A grammar change still ripples to editor plugins that
query it directly.

---

## Decision 66: One C4 Chain; a Container Is What Exists Separately

Decided by Darrion on 2026-11-29 (assistant discussions/c4-in-nvim.md), after seven views, three of them of one
scope, left no single answer to "what is the next level below this box". The Structurizr model is one chain: one
system context view, one container view, and one component view per container that has components, so each element
has at most one view below it. A **container** is what someone might have on their computer separately, running or
just existing: `clearhead`, `clearhead-lsp`, `clearhead.nvim`, `clearhead.vscode`, `clearhead-core`,
`tree-sitter-actions`, `specifications`, the workspace files and the plans vdir. A **component** is a module of a
container (Rust modules, Lua modules). Themes (Clean Architecture layer, data stores, authority, projection) stay
as tags and styles, not views. Core is no longer drawn inside the CLI and the LSP: they point to it. The RDF graph
stays a component of the CLI, since it runs as `clearhead query`, and becomes a container if it becomes separately
usable. Builds on [Decision 63](#decision-63-the-structurizr-model-is-part-of-how-we-work).

**Trade-off:** the Clean Architecture seam (decision versus delivery) is no longer a view of its own, so it is read
from colour on the Core and CLI views; and a component is a module, so finer boxes (Core's effect port, the Topiary
formatter) are text in a box's detail, not boxes.

---

## Decision 65: A UUID Reference Starts With `#`; a Bare Reference Is an Alias

Decided by Darrion on 2026-11-29 (assistant discussions/hex-alias-paths.md), after the grammar read `<a00000a00/a`
as a short UUID followed by an error. Everywhere a reference is written (the DSL, frontmatter, CLI arguments), a
UUID reference, full or a prefix of 4 or more hex characters, starts with `#`, as an id does in the DSL. A bare
reference is always an alias or alias path, even when all hex. Names are never references; a client may search by
name. Tools show each id's shortest unique prefix, never under 4. Specification cbed0c0.

**Consequence:** the syntax decides what a reference matches, so the precedence of UUID over alias goes and a new id
can no longer take over an alias reference that shares its prefix. Old bare UUID references stop resolving until
W018's fix writes the `#`, which is the migration.

**Trade-off:** `#` starts a comment in shells and YAML, so it is quoted there (`clearhead show '#01951111'`). No
fixed length guarantees uniqueness: UUIDv7 ids share a timestamp prefix, and 59% of 1,384 real ids need more than
8 characters, so an ambiguous prefix is an error, never a guess.

**Alternatives:** patching the grammar to read a hex head before `/` as a path, or forbidding all-hex aliases; both
keep the precedence rule, under which references drift as ids are added.

**Amended 2026-12-05 (Darrion):** a `urn:uuid:` IRI with a full UUID is also a UUID reference, the form for tools and
scripts (no shell quoting; the RDF publication's IRI); it takes no prefixes. `#` stays the form for people.

---

## Decision 64: Habits and Actions Mirror Calendar Events; "Plan" Goes

Decided by Darrion on 2026-11-28, cutting calendar sync down (assistant discussions/calendar-sync-shape.md).
ClearHead's nouns are Habits and Actions; iCalendar's noun is the event, and each term is used only on its own
side. Sync is a mirror: a recurring event converts to and from a Habit, a one-off event to and from an Action's
block. A recurring event created in a calendar app becomes a Habit. "Plan" leaves the codebase, CLI and
specification in favour of Habit (and Action), including `clearhead plan --rrule`.

**Consequence:** the legacy recurring-Plan sync path (about 2,050 non-test lines in Core, measured 2026-11-28)
retires once existing vdir series migrate, and the one-off and Habit paths share one conversion and merge.

**Trade-off:** a broad rename across specification, Core, CLI and editors before 1.0, where redesign is free.

---

## Decision 63: The Structurizr Model Is Part of How We Work

Decided by Darrion on 2026-11-27, after the model was found two months behind
the code (habits and the merge driver missing while every source link still
resolved): "this also means structurizr becomes a part of how we work".

- **The model is kept current, not drawn once.** `structurizr/unmodelled`
  lists the source files added, removed or renamed since the model last
  changed, and the platform `commit-msg` hook warns when a pin move brings
  any in without touching `structurizr/`.
- **Agents draft model changes; Darrion reviews them.** Which code is a new box
  is a judgment about how Darrion sees the structure, so a model change says
  in its commit body which boxes it added and which it chose not to.

**Trade-off:** pin moves that bring in new files cost a look at the model.
That is the price of a map that can be trusted when it is read.

## Decision 62: Core Conformance Follows the Core Version

Decided by Darrion on 2026-11-26 while releasing ClearHead v0.5.0: a grammar
update need not move Core forward. This replaces the cross-pin equality
checks in [Decision 54](#decision-54-implementations-rely-only-on-published-pinned-releases),
not the requirement to use published dependencies.

- **Core owns its inputs.** Test the pinned Core with its locked registry
  grammar and the exact specification tag it declares in Cargo metadata.
  Use that tag's schemas for the CLI's emitted data.
- **The platform pins independently.** The pinned tree-sitter parser and the
  platform's specification checkout supply the grammar and editor gates.
  Specification examples and graph shapes are checked against their own pin.
  None of these gitlinks must equal Core's dependencies.

**Trade-off:** the platform needs the declared specification tag available
locally in addition to its fixture checkout. That is preferable to forcing a
Core release every time a grammar or fixture pin moves.

## Decision 61: The CLI Prints the Specification's Shapes; Its Own Shapes Live With It

Decided by Darrion on 2026-11-09, in a facilitator session, while `=notes-render` was adding `show --json`. Amends Decision 60's "with a schema in `specifications/schemas`".

- **One shape per thing.** "thinking about if theres a unified structure". A CLI output that carries an entity prints it as the specification already defines it (`actions.schema.json`, `charters.schema.json`, the note in `charter_metadata.schema.json`), not a shape of its own; `show notes <id>` is a list of those notes. No new schema is made for a command that only prints existing data.
- **The specification is for what every implementation agrees on.** "these specs for the cli commands go just there, in the cli repo, rather than the specification repo that is meant for more stuff that is implementation agnostic". `specifications` holds the files on disk, the ontology, and the shapes every host exchanges (entities, transactions, query results). A shape only the CLI has, such as a command's wrapper or exit codes, is the CLI's interface and its schema lives in the CLI's repository, checked by the CLI's tests.

**Alternatives considered:** a schema per command in `specifications` (Decision 60 as written), which would bind other hosts to one tool's commands and give the same entity several shapes.

## Decision 60: Clients Reach Core Through the CLI's Schema'd JSON

Decided by Darrion on 2026-11-06, in a facilitator session, after asking whether clearhead.nvim should bind to Core in process (mlua). The work is `=cli-json-contract`.

- **Clients depend on data, not on CLI text.** "its more about making sure the json format is consistent with schemas so that the plugin can work through data rather than strings which is fine because nvim reads that natively as will any other tool". Every CLI output a client reads has a JSON form with a schema in `specifications/schemas`, checked by `spec_conformance`; human-facing text stays free to change.
- **The binary is the accepted cost.** "i think its a tradeoff we made and fighting against it would only result in more churn with little to no benefit". Clients run the released `clearhead` and `clearhead-lsp`; an in-process binding would still be a per-platform binary, and Neovim has no WASM runtime.

**Alternatives considered:** in-process bindings (mlua for Neovim, WASM elsewhere), each a binding layer to version per host; editor verbs as LSP commands, a second contract only editors could use. The CLI already serves agents and scripts, so one contract there serves every client. WASM stays the route for hosts without a terminal ([pure-core-split](../.clearhead/charters/pure-core-split.md)).

**Measured:** `clearhead query index for-human --format json` took 0.06 s and `clearhead doctor` 0.02 s, so starting a process costs a client nothing it would notice.

## Decision 59: Archive and Unarchive Move Whole Root Trees

Decided by Darrion on 2026-11-02, answering the questions on `=close-individually` (platform charter log, entries that day). Builds on [Decision 58](#decision-58-closure-is-a-state-transition-archive-is-storage) and delivers the unarchiving [Decision 14](#decision-14-archiving-actions) promised. The plan is [the proposal](close-individually-proposal.md).

- **Nothing archives on a close.** "archival is a bulk process usually done at the end of a charter, we CAN archive individual actions but the default is a state change."
- **Archive on save stays.** "yes the archive on save stays on its how we keep the active charters tidy". This changes neither the setting nor its default.
- **Single-action archive is built.** "yes i think having this archive granularity is important so that we are building from the ground up".
- **Only roots unarchive, with everything below them.** "i think we can only unarchive root actions and below? because otherwise we get into this sticky 'do you want the parents too?'"
- **Unarchive is a move; reopen is separate.** "the root unarchive is a move then we need to reopen as a separate thing with an optional flag." Reopen "defaults to just that actions".
- **Both flags exist.** "reopen cascade is for reopening a task and its children, while unarchive --reopen would BOTH move and reopen the actions."
- **The flags compose.** "--reopen and --cascade need to be two separate flags, one cascades down to the whole tree, while the other reopens the single action. combined, they will open AND move the whole tree. composobility". So `unarchive --reopen` reopens the root only.
- **W002 stays a warning by default.** "i think the default stays, it should be rare that you unarchive a parent only to reopen the root and i think that should still be a warning by default." The shape described there draws W003 (tested); it stays a warning too.
- **A cascade forces the target and every open member,** amending Core Decision 2 for `--cascade` only; the single verbs still refuse a closed target. "if we say cascade the implication is 'this and all children should be closed GO' the only piece that we skip is stuff that is already closed so it doesnt lose the closure date and cancelled is a different thing so if im closing it im CLOSING it do what i mean and stop trying to be smart" (charter log, 2026-11-02T02:38). So `complete --cascade` makes a `[_]` target `[x]` with a new date, and an `[x]` target keeps its date; members already closed, cancelled ones included, keep their state and date; `cancel --cascade` mirrors this. Nothing refuses when nothing is open: the outcome already holds, so it succeeds and changes nothing. `reopen --cascade` follows the same spirit.

**Reading, built as written while `=archive-child` waits for Darrion:** single-action archive takes a closed root with its whole tree closed, because a child in the completed file must detach and could return only as a new root. A child is refused and its root named; this can be relaxed later.

**Trade-offs accepted:** a line closed through the CLI stays in the active file until something sweeps it. With archive on save on, a plain `unarchive` holds only until the next save of that file, when the still-closed tree is swept back with nothing lost (tested).

## Decision 58: Closure Is a State Transition; Archive Is Storage

Decided by Darrion on 2026-11-01, answering `=complete-explicit-batch`: the plain verb is not the batch command the specification allows ([process.md](../specifications/process.md), On Child Actions), so a cascade must be asked for. Amends [Decision 14](#decision-14-archiving-actions), which had the LSP archive as part of its generation workflow. The design and its open questions are in [the proposal](close-individually-proposal.md).

- **The API is unopinionated.** "generally we want the api to be unopinionated with optional functinality extensions and so the process we define is just an opinionated configuration or workflow."
- **Close acts on one action; cascade is a flag.** "we can close things individually by default and casacde is a flag and we cant really disallow that condition in a file all we can really do is make it an optional lint." The condition is a closed parent with open children.
- **Reopen has a cascade option too.** "reopen should also have a cascade option but we might just be turning the parent open and adding new children."
- **The flag is a batch of the base command.** "the base close or reopen command can be batched in a transaction in order to make the flag."
- **Closure and archive are separate layers.** "closure is state transition whereas archive is a storage concern and they should be handled separately one happens at the data model layer while one happens at the storage layer."

**Left open:** reopen "might be more granual in another format".

## Decision 57: Habits Live in Their Own Actions File

Decided 2026-10-24 and 2026-10-25 by the human, amending Decision 56. Decision 56 kept a Habit as a recurring VEVENT in its charter's `plans/` vdir, so one folder held two kinds of data: Habits, which are the truth and generate Actions, and one-off events, which are projections of Actions. yapdm, after it, concluded that text stays the truth and standard formats are projections of it. This applies that to Habits, so the calendar becomes an integration point rather than the root.

- **A charter's Habits live in `<charter>.habits.actions`,** beside `<charter>.actions` and `<charter>.completed.actions`, in the actions syntax. A Habit is a top-level line with a recurrence. Its template is either its children or a `template: <name>` line in its description, the binding any event carries (`template-binding-home`, 2026-10-16), and it is stamped beneath each occurrence as a named template is today (`process.md`). A Habit with both draws a lint warning, and its children win. "Subactions do not recur" (Decision 55) stays true of the calendar, where only the Habit's own line appears.
- **Recurrence returns to the grammar as it was written before Decision 21:** `R:` followed by an RFC 5545 `RRULE` value, after the `@` block it repeats. The block's start is the `DTSTART` and the `RRULE` governs recurrence; the calendar shows the block, as for a one-off (Decision 51), and a `:` window stays unsynchronized, keeping its offset from the block in every occurrence. The specification's Recurrence section, removed in 9533904, comes back scoped to habits files. In `.actions`, recurrence stays a non-goal and `R:` is a lint.
- **Occurrences are Actions in `<charter>.actions`.** A Habit's id is its line's `#uuid`. An occurrence's id derives from (Habit, slot) and a step's from (Habit, slot, step), so every device computes the same ids.
- **A missed occurrence stays open.** When a slot arrives, its occurrence is added whether or not earlier ones are done, and each missed one is completed or cancelled by hand. In the human's words, "simpler and more honest." This replaces the one live occurrence of Decisions 55 and 56.
- **A Habit's own state is the whole Habit.** `[ ]` is active; `[x]` means it is completed in total, and no further occurrences are made.
- **The calendar is a projection, editable both ways.** The `plans/` vdir is generated: each Habit as a recurring `VEVENT`, each one-off `@` block as before (Decision 51). A calendar edit comes back through the same field-wise three-way merge as one-off blocks (Decision 55): a series edit (time or rule) to the Habit's line, and a single-occurrence edit (a `RECURRENCE-ID` override) to that occurrence's Action, as `ics_schedule_spec.md` already specifies for occurrences. Sharing a calendar with other people needs nothing new here: the vdir is the complete integration boundary, so who else edits a collection is the transport's configuration (vdirsyncer, CalDAV), not ClearHead's.
- **What the actions syntax cannot hold goes in a sidecar.** `RDATE`, `EXDATE`, a time value's frame (`TZID`, floating, all-day) and a single-occurrence override whose Action does not exist yet are kept in the Habit's sidecar, as an Action's sidecar keeps its Plan link, or in the charter's sidecar, so regenerating the projection loses nothing.
- **A calendar kind change still goes through Decision 56's proposal.** Darrion decided on 2026-10-25 that accepting one-off → recurring keeps the Action's native UUID as the Habit's id where the relationship can be established, just as a text move does; this amends Decision 56's deletion of the old Action in favor of retaining its identity as the Habit. The old Action does not remain alongside the Habit, and the first occurrence gets its own derived id, not the old Action's id. Native identity is not the transport's UID (`ics_schedule_spec.md`, One-off Plans): a server or client may replace that UID. The 2026-10-16 charter log records DAVx5 doing so on 'does not repeat' and a 'this and following' split. Darrion decided on 2026-10-25: 'confirm the link myself, ambiguous ones wait'. After a UID replacement, native identity is retained only through a link the user explicitly confirms, never through automatic matching. Sync presents the link for confirmation at arrival; an ambiguous relationship stays unresolved and is asked about again on the next sync, as with Decision 56's defer. Darrion further decided on 2026-10-25: 'sure lets hold because yea mistakes are expensive'. An event that looks like a UID replacement but has no plausible candidate is held until the user supplies a link by hand; sync does not create a new entity for it. Doctor reports relationships still held, and its `--fix` invokes the same explicit link operation as sync rather than merging native identities. [Decision 73](#decision-73-a-new-uid-is-a-new-event) withdrew this hold and link on 2026-12-15: a new UID is a new event. Accepting recurring → one-off ends the Habit, and the newest open occurrence keeps its id and becomes the one-off Action; any older open occurrences stay open, to be completed or cancelled by hand.
- **A kind change made in text is a move:** a one-off becomes a Habit by moving its line into the habits file and adding `R:`, and stops being one the same way. Darrion clarified on 2026-10-25 that the moved line keeps its UUID: the retained identity lets ClearHead recognize that the existing event became recurring. The old Action does not remain alongside the Habit, and occurrences still get their own derived ids; this is not adopting the old Action as an occurrence.
- **Order, per Decision 54:** the grammar (`R:` in tree-sitter-actions) and the specification (`action_file_format.md`, `ics_schedule_spec.md`, `workspace.md` for the new file and its readers, `ontology.md` for the Habit's state and id, `linting.md` for `R:` in each kind of file and a Habit with both a template line and children, `process.md`) release first; Core then moves Habits from the vdir to the file, and every reader that finds `*.actions` files (Core's assembly, the nvim plugin) learns the suffix in the same cycle. Habits, the calendar, sync and templates all meet here, so it lands in small reviewed steps. The migration is a clean break: the project has no users beyond its authors, so existing vdir Habits are rewritten into habits files once and their event-derived occurrence ids are not carried over. `spec-habits` and `core-habit` are re-scoped to this decision.

**Left open:** pausing a Habit; Decision 56's open question about clients that drop a series' recurrence (`unrecur-series-test`).

**Alternatives rejected:** keeping Decision 56 (two kinds of data in one vdir, and a Habit's truth in a format the rest of ClearHead only projects); `R:` on lines in `.actions` (habits and their instances mixed in one file, the problem being undone); a new habit DSL or JSCalendar (the actions syntax already carries trees, windows and states, and `RRULE` text is the standard's own).

**Trade-off accepted:** every reader of `*.actions` files must learn the `.habits.actions` suffix, as it knows `.completed.actions`. Recurrence syntax comes back into the grammar that Decision 21 took it out of. Decision 56's event-derived Habit id is retired.

## Decision 56: Recurring Plans Are Habits

Decided 2026-10-11 by the human. A recurring Plan already roots its occurrences: it is scoped to a charter, each occurrence's Action identity derives from its UID and slot, and it may name a template. What it lacked was a name and a place in the domain. The specification says "`RRULE` changes cardinality, not domain type", and the application graph leaves "the recurring plan itself and its rule" unspecified (Decision 53 retired the plan queries until it is). A Habit is that thing, named.

- **A Habit is anything done regularly:** whatever carries a recurrence rule. Intent does not enter into it; paying rent is as much a habit as a morning run. In the human's words: "a habit is anything we do regularly."
- **Storage does not change.** A Habit is a recurring VEVENT in its charter's `plans/<charter>/` vdir, the only place calendar clients look. There is no habit file beside `.actions` and no new DSL.
- **A Habit holds its rule, its template and its charter; occurrences point to it.** Each occurrence is an Action whose sidecar records the Habit's UID and slot, as today. The Habit does not hold its instances: the live one is in `.actions`, past ones are in the archive, and future ones are computed from the rule. "A Habit's instances" is a query over occurrences, so history and adherence come from one place with nothing to keep in sync.
- **A one-off Plan stops being a domain concept.** It is the calendar projection of an Action's `@` block (Decision 51), which is all it ever carried. "Plan" remains the ICS schedule specification's word for a calendar resource.
- **A Habit's id is derived from its event:** `UUIDv5(habit namespace, UID)`, as occurrence ids are. Nothing is stored, every device computes the same id, and it never collides with the Action whose UUID a ClearHead-authored one-off event uses as its UID.
- **A change of kind is proposed, never applied silently.** A calendar edit can add or remove an event's recurrence. Sync detects this from the merge base (one-off at the last sync, recurring now, or the reverse) and surfaces it as it surfaces a field conflict, the proposal Decision 55 anticipated. The user accepts it, reverts it (ClearHead restores the event as it was at the last sync), or defers it (nothing changes, and the next sync asks again). `--accept-all` accepts every proposal for scripted runs; a run that cannot ask defers.
  - **Accepting one-off → recurring** deletes the old Action, and the new Habit stamps its first occurrence like any other. The Action was converted, not cancelled, so it is not archived. The proposal lists what deletion loses (child actions, actions waiting on it, state, priority, contexts). The first occurrence's sidecar records `converted_from: <old Action id>`, and telemetry emits `converted_to_habit`.
  - **Accepting recurring → one-off** ends the Habit. The live occurrence keeps its id and becomes the event's one-off Action, its link dropping the slot. Past occurrences keep the Habit's id in the archive.
  - No conversion rewrites an id: the old Action is never adopted as an occurrence, because occurrence ids derive from (Habit, slot).
  - **Amended 2026-12-14 (Darrion): how the answer is given.** "an interactive prompt for humans is good but we also need to have a more structural way to handle these as well for scripts and agents". In a terminal, sync asks accept, revert or defer for each proposal, showing its effects. Scripts and agents name each answer: `--accept <ref>` and `--revert <ref>` (repeatable) and `--accept-all`; field conflicts keep their own `--conflict`. A run with no terminal and no answer for a proposal defers it, lists it with its id and exits 2, as an unresolved conflict does.
- **Order, per Decision 54:** the specification releases first: `ontology.md` (Habit in the application graph, closing its Recurrence gap), `ics_schedule_spec.md` and `process.md` (the cardinality rule, "Recurring Plans" as Habits, kind-change proposals), `workspace.md`, `observability.md` (its recurring events still describe `.recurring.actions` and `template_uuid`). Core then replaces `domain::Plan` with a Habit whose rule is required.

**Left open:** whether common clients, when a series loses its recurrence, leave the single event at the series start rather than the current slot. If they do, accepting recurring → one-off would pull the live occurrence's block back to that date; the proposal should show it. Untested.

**Alternatives rejected:** a habit file beside `.actions`, as `.ics` or as a new DSL (calendar clients cannot see it, so each Habit would need a generated `.ics` copy and a sync path back: the recurrence syntax Decision 21 removed, plus a projection); a Habit that holds its instances (a second copy of facts that `.actions` and the archive own); keeping "recurring Plan" (the concept stays unnamed and the graph keeps its gap); the event's UID as the Habit's id (collides with the old Action's id after one-off → recurring); cancelling or archiving the converted Action (records a decision nobody made); adopting the old Action as the first occurrence (rewrites its id or breaks occurrence identity); converting automatically when the Action carries nothing ClearHead-only (still silent; the user decides every kind change instead).

**Trade-off accepted:** "Habit" is broader than its everyday sense: rent sits beside exercise. "Plan" survives only as a word for the calendar layer. A recurrence edit made on the calendar does not take effect in ClearHead until it is accepted.

## Decision 55: The Calendar Shows Set-Aside Time; VTODO Sync Is Retired

Decided 2026-10-07 by the human, after running the VTODO profile against mobile task clients. It worked: a task edited on the phone came back to its Action. It also felt janky, and the jank came from the model rather than from any one client:

- **Recurring tasks arrive as a wave.** An `RRULE` says every occurrence exists, so a client shows every future instance at once; a daily task buries the list, and seeing what is due today takes filtering. ClearHead keeps one live occurrence per recurring Plan. The same expansion is what a calendar is for when the occurrences are blocks of time; for tasks it is noise.
- **Subactions do not recur.** `RELATED-TO` has expressed parent and child since RFC 2445, but few clients implement it, and an `RRULE` recurs one component, never a tree. A templated Plan's steps either become recurring components of their own or stop recurring.
- **The clients are lists, and worse ones.** What was wanted was a calendar to edit, not a list. In the human's words: "i just didnt like the clients i cant imagine people using it, let alone worth maintaining in one of the larger parts of the code."

VTODO is an interchange format for scheduled, assignable tasks, and it does that job. ClearHead models intent, which has structure: trees, dependencies, windows, and recurrence of the whole tree. The VTODO profile gave that format shared authority over the domain model, reconciling every task field both ways. This decision returns it to the projection layer, where the ICS schedule specification's contract boundaries already place it ("RFC 5545 and vdir behavior belong to the projection layer").

- **The calendar shows when time is set aside; ClearHead owns the work.** Plans are VEVENTs only. Sync carries the planned block (`DTSTART`/`DTEND`) and recurrence with its exceptions, as today. The block stays bidirectionally reconciled for now (see Left open).
- **Name and description merge both ways, as an experiment.** A linked Action's name and description reconcile with `SUMMARY` and `DESCRIPTION` through the same field-wise three-way merge as the block, replacing VEVENT's one-way display projection, since a rename made on the calendar was otherwise silently lost. A Plan's leading directive lines (`template: …`) are never part of the merged description. Renaming one occurrence renames only that occurrence's Action, not the Plan.
- **Everything else is Action-local.** State, completion, priority and contexts are not synchronized. In the field-authority table of `ics_schedule_spec.md`, the VTODO entries go and name and description become bidirectional.
- **`plan_component` is retired.** A workspace that still sets `vtodo` gets a warning, and sync converts its linked VTODO Plans to VEVENT through the existing codec conversion, keeping UID, overrides and time values as written. The conversion lives for one release. An unlinked VTODO in an owned collection is never adopted; `doctor` reports it.
- **One-way export stays.** `clearhead export plans` writes Actions as VTODOs to a file and reads nothing back, so it carries none of the reconciliation cost.
- **Non-goal: a date-based UI for editing tasks with subactions.** How a calendar should show a tree of work (one entry, or one per step) is an open design problem, and ClearHead does not take it on. A proposal to restore task sync must answer it first.
- **Order, per Decision 54:** the specification releases first (`ics_schedule_spec.md`, `process.md`, `configuration.md`, `workspace.md`, and the VTODO mapping in `ontology.md`); Core then bumps its pin and removes the VTODO codec and the full-profile reconciliation. This amends Decision 51's calendar bullet, which named both components.

**Left open:** after living with VEVENT only, decide whether the calendar keeps this much authority, by workflow (are names, descriptions and blocks actually edited from the calendar?) and by structure (do directive lines survive phone editors, and how often do the merges conflict?). If not, a calendar-side change can instead arrive as a proposal the human accepts in the DSL.

**Alternatives rejected:** keeping VTODO as an opt-in profile (every sync path, codec and test keeps the two-profile split, for a profile nobody uses); projecting only the live occurrence to task clients (fixes the wave, not the trees or the clients); recurring components for template steps (the tree would exist only by convention, and clients would show the wave once per step).

**Trade-off accepted:** work can no longer be completed or reprioritized from a phone; a phone can still move, rename and describe a planned block. A workspace on `vtodo` sees its Plans leave task apps and appear in calendars once converted.

## Decision 54: Implementations Rely Only on Published, Pinned Releases

Decided 2026-10-05 by the human, while making the CLI installable with `cargo binstall`. Inside the platform, Core had quietly built against whatever the grammar and specification submodules held: a `[patch]` redirected the grammar, and tests read the spec from a sibling directory. Neither was visible outside the platform, and both broke Core's own CI for at least its last 100 runs.

- **Dependencies are releases.** Core takes the grammar from crates.io at the version its `Cargo.toml` names, in every checkout, as any consumer would. An unpublished grammar is tried with a one-invocation `--config` override, never committed.
- **Conformance is declared.** `clearhead_core` names the specification release it implements in `[package.metadata.clearhead] specification`, which ships with the published crate. Its CI tests against that tag's published examples; the CLI's `--version` will report it.
- **The platform proves the pins.** Originally this required Core's grammar and specification to equal the platform pins. [Decision 62](#decision-62-core-conformance-follows-the-core-version) keeps the releases pinned but validates them independently.

In the human's words: the spec is required for conformance, and pinning it makes conformance a specific consideration rather than something that just happens and can break the build.

**Alternatives rejected:** the platform `[patch]` to the submodules (tests something no consumer builds, and the committed lockfile breaks `--locked` outside the platform); gating spec-reading tests behind a feature (standalone CI would never prove conformance).

**Trade-off accepted:** a change that spans repositories goes in order. The grammar or specification releases first, then Core bumps its pin.

## Decision 53: Queries Read the Application Graph

Decided 2026-10-04 by the human while `v5-queries` moved every saved query to the `app:` vocabulary. Each point was a choice the move forced.

- **Rows locate an entity from the data root.** Index and tree rows carry `source_file` exactly as `app:file` (`charters/next.actions`) and an absolute `data_root`, replacing `charter_root`. The graph names no root (rule 3), so the CLI attaches it per row by id. One path convention runs from the graph to the client; the index schema changes in the next release and clearhead.nvim joins `data_root` and `source_file` as it joined `charter_root`.
- **`@` gets a derived instant, `app:plannedFrom`:** the planned start's first instant in the viewer's zone, as `app:notBefore` and `app:lateFrom` are the window's. Views compare instants, never written values, and before this there was no instant for "planned for today".
- **Row dates are as written.** `scheduled_at` is `app:plannedStart` and `due_date` is `app:due`: a date stays a date, so a client shows the deadline the file states. Views filter and sort on `app:plannedFrom` and `app:lateFrom`, the effective deadline, so an action can appear for an inherited deadline and carry no `due_date` of its own.
- **Days end at the viewer's midnight.** `?END_OF_TODAY` and `?END_OF_WEEK` were computed in UTC, so for a viewer west of Greenwich "today" rolled over in the afternoon. They are now the viewer's next midnights, the zone the derived instants use.
- **The plan queries wait for recurrence.** `all-plans`, `all-plans-simple`, `plans-with-contexts` and `read plans --format json-ld` read v4's Plan nodes, and the application graph does not define recurrence yet. They are retired, and the JSON-LD read fails with that reason, until `v5-fixture-gaps` brings recurrence into the graph; `read plans` lists plans natively meanwhile.

What the move changed besides these, by following the specification: `overdue-tasks` means late (past `app:lateFrom`), not past the deadline's first instant; the agenda counts an inherited deadline, so the children of a parent due today appear; dependency views read `app:waitsOn`, which is the predecessors, the `~` sibling and the ancestors' waits. Three actions v4 reported as orphaned in the user workspace were a v4 projection gap; the app graph attaches them to their charters.

**Alternatives rejected:** keeping `charter_root` and translating `app:file` back to it in the CLI (two path conventions joined by a translation); comparing written values in SPARQL (`xsd:date`, floating and offset `xsd:dateTime` do not compare reliably); rows carrying instants (a date deadline of the 3rd would display as due the 4th); specifying recurrence before moving the queries (it would block the move on a design not yet made).

**Trade-off accepted:** saved queries written against v4 stop matching and must be rewritten; plan listings in SPARQL are unavailable until recurrence is specified.

## Decision 52: A Time Is Kept as Written

Decided 2026-10-04 by the human ("we always follow spec to keep behavior consistent"), from a property test that failed in the hour clocks go back. Core read every bound into an instant in the machine's zone and wrote back its wall-clock time, so `01:00` on that night could come back an hour off, and a written offset (`T09:00+02:00`) was rewritten as the formatting machine's local time. Both break the specification's rule that written values never depend on the machine (`ontology.md`), and `v5-projection` must emit times as written.

- **A bound is its written form:** a local date and time, the offset if the file wrote one, and the precision. It resolves to an instant only when asked, in the viewer's zone; the text is written back as read, so parsing and formatting round-trip exactly.
- **A local time resolves as RFC 5545 §3.3.5 resolves one:** a time that occurs twice is its first occurrence; a time that does not occur is read with the offset before the gap (`02:30` becomes `03:30`). Calendar sync already follows RFC 5545, so the same text means the same instant on both sides.
- **A zero offset is written `Z`.** `+00:00` and `Z` name the same offset; RFC 3339 prefers `Z`.

**Alternatives rejected:** keeping the instant and writing an offset only when the local time is ambiguous (formatting would add an offset the user never wrote, and a written offset would still be lost); always writing an offset (every file would change with the machine that formats it).

**Trade-off accepted:** a floating time in the hour that occurs twice can only name its first occurrence; to mean the second, write the offset.

## Decision 51: Intent Is a Range; Duration Is Derived

Decided 2026-10-03 by the human, before Decision 46 was implemented. Decision 46 made duration a field of its own (`|30`) so undated work could answer "what fits in thirty minutes?"; the human does not work that way, and a range on `@` says when and how long in one value.

- **`@` takes a time or an ISO 8601 interval**, as `:` does (Decision 48): `@2026-10-03T09:00/2026-10-03T09:30` plans a block, `@2026-10-03/2026-10-05` three whole days. A single value is the start: a date is an all-day event (Decision 47), a date and time is a point. Only the full `start/end` form, as for `:`.
- **A date covers its day; a time is an instant** (amended the same day), for `@` and `:` alike. The range is half-open: `@2026-10-03/2026-10-05` ends at the start of the 6th, and `@…T09:00/…T09:30` ends at 09:30, thirty minutes, as RFC 5545 reads `DTEND`. For `:`, `…T17:00` is late from 17:00. This revises Decision 48's written precision for times: the same text must mean the same interval in both fields.
- **Duration is derived**, never written: the length of the `@` range in whole minutes, rounded down. `app:durationMinutes` becomes a derived term, and its CCO measurement is unchanged, fed from the range. In the application graph the range is written as `app:plannedStart` and `app:plannedEnd` (`app:start` is renamed).
- **No duration sigil.** `|` (Decision 46) is never introduced, `D` is retired, and E001 (a duration without a do-date) goes with it. The parser keeps reading `@… D60` for a while and the formatter writes it as a range (`@…T09:00 D15` becomes `@…T09:00/…T09:15`), so files migrate by formatting. A `D` on a date-only `@` cannot become a range and is dropped, leaving the whole day planned; no real file has one, and keeping it would leave a duration field in the model for that case alone.
- **Calendar sync carries the block and nothing else**: VEVENT `DTSTART`/`DTEND`, VTODO `DTSTART`/`DURATION` (RFC 5545 forbids `DURATION` beside `DUE`). (Amended by Decision 55: VEVENT only.) RFC 5545 makes an all-day event's `DTEND` exclusive, which is this range's half-open end. The window (`:`) is not synchronized, and a VTODO's `DUE` is neither written nor read.
- **W015 compares two ranges:** the `@` range must lie within the `:` window.
- **Core has one interval type** with one reading of a bound and two of a single value: an end for `:`, a start for `@`.

**Supersedes** Decision 46 (duration as its own field, the `|` sigil). **Revises** Decision 48's written precision for times (a minute covered its minute, so `:…T17:00` was late from 17:01) and its wording of W015 ("`@` plus its duration").

**Alternatives rejected:** a duration field beside the range (two ways to write one block); keeping `|` for undated estimates (no use the human has); ISO 8601 durations such as `@…/PT30M` (Decision 48 admits only `start/end`); keeping Decision 48's written precision for times, in both fields (a half-hour meeting would last thirty-one minutes, and a calendar would show it) or only in `:` (the same text would mean intervals a minute apart, depending on the field).

**Trade-off accepted:** an estimate without a date cannot be written; a planned block always says when. A deadline written as a time has no grace: `:…T17:00` is late at 17:00:00. Deadlines are not on the calendar: a component holds one interval, and showing the window too (a second event per Action, a VTODO carrying the window, or a generated read-only deadlines calendar) cost more integration than seeing deadlines in ClearHead.

## Decision 50: The Ontology Folds Into the Specification

Decided 2026-10-03 by the human. Grounding the domain needed no terms of our own: `ontology/v5/clearhead.ttl` imports CCO v2.2 and IAO and declares nothing, which is the sign the modelling was right, not a gap. With v4 retired, the ontology repository would hold only that import manifest, the imports, examples, competency queries, verify rules, `docs/domain.md` and, from `app-to-cco`, the mapping: no published name, and nothing that changes without a specification change beside it.

- **The ontology moves into `specifications/ontology/`**, merged with its history (`git subtree`), and the `ontology` submodule is removed. Its `docs/DECISIONS.md` moves with it.
- **The mapping is written there from the start:** `app-to-cco` puts its CONSTRUCT in the specification, so a change to an application term and to its meaning is one commit in one repository.
- **The specification stays inert data.** The mapping is a query and the imports are data; ROBOT, HermiT and the verify rules keep running from the platform gate (`scripts/check-graph-shapes.py`), as they already do.
- **Sequence:** after `retire-v4`, which deletes most of the repository, so little is left to move.

**Revises** Decision 42 (shapes in the specification, meaning in the ontology): both now live in the specification. **Revises** Decision 45's "kept in the ontology repository" for the mapping; its trade-off, every term change landing in two repositories, goes away.

**Alternatives rejected:** keeping the repository for the mapping alone (a submodule whose every change follows a specification change); keeping it as a standalone ontology to share (it contains no terms to share).

**Trade-off accepted:** the specification repository carries 2 MB of imported ontologies and a Java-based check in the gate that verifies it.

## Decision 49: Identifiers Live at clearhead.dev; Helper Nodes Are Blank

Decided 2026-10-02 by the human, after `clearhead.us` lapsed (expired 2026-07-23; pending delete as of 2026-10-02). Every IRI we had minted named a domain we no longer held, and anyone could register it. Amended 2026-10-03: the first draft put identifiers at w3id.org; once the only published names were one application vocabulary, the human chose a domain of our own.

- **Identifiers live at `https://clearhead.dev/`**, registered 2026-10-03 through Cloudflare Registrar, keeping their paths: `app:` becomes `https://clearhead.dev/vocab/app/v1#`, the shapes `https://clearhead.dev/specifications/app-shapes`. Data never holds a hosting URL; the site resolves names to wherever their documentation lives. Renewal is the single point of failure, so the domain auto-renews on a card that will not lapse quietly, with the registrar lock on, and is registered for longer when renewal allows.
- **Only the specification publishes.** It defines everything with a public name: the application vocabulary, the shapes and the JSON schemas, whose `$id`s move from raw GitHub URLs to `https://clearhead.dev/schemas/<tag>/<name>.schema.json` at the next release. The ontology declares no terms and publishes nothing (Decision 50). The CLI publishes nothing: publishing is a release concern of the repository that defines the names.
- **The site is the specification.** `clearhead.dev` is an mdbook build of the specification's Markdown, deployed by Cloudflare Pages from the specification's `release` branch, with a `_redirects` file resolving vocabulary, version and schema paths. Releasing is publishing: tag `vX.Y.Z` on `main`, fast-forward `release` to it, and the site, vocabulary and schemas update together.
- **A version path is a release.** `…/v1` resolves to the latest release of v1; `…/v1/<x.y.z>` to release `x.y.z` exactly; `main` (unreleased work) never. A breaking change to a vocabulary is a new major path (`v2`), not an edit under `v1`.
- **Helper nodes are blank nodes.** A condition, measurement, bearer or act exists only as part of its owner, and nothing outside the graph refers to it, so it gets no name. This revises convention 6 of the CCO graph (helper IRIs from UUIDv5), whose reason, exports that diff cleanly, is now met by W3C RDF Dataset Canonicalization (RDFC-1.0): canonical exports are byte-stable, and fixtures compare by graph isomorphism. The mapping's CONSTRUCT mints blank nodes natively, so no IRI needs computing in SPARQL.
- **Migration:** `app:`, the shapes and the examples move now, before anything is published under them. The v4 IRIs do not move: `retire-v4` removes them. The platform's dead `deploy-vocab.yml` (v4 era, never succeeded) and the untracked `book/` build go.

> **Amended (deployment, 2026-10-05):** the site deploys as a Cloudflare Worker with static assets named `specifications`, the dashboard's default, not a Pages project; `_redirects` works the same. Cloudflare's build image has no mdbook, so the build runs the specification's `build-site` (a pinned, checksummed mdbook) rather than `mdbook build`. `clearhead.us` came back when the human moved the domains to a current card and also points at the site; no identifier uses it.

**Alternatives rejected:** w3id.org permanent identifiers (built for this, but the human judged one application vocabulary too small for a shared community service, and it only redirects, so a host is needed anyway); Skolem IRIs under `…/genid/` (public names for implementation details nothing references); hashes SPARQL can compute dressed as UUIDs (breaks what `urn:uuid:` promises); an unregistered `urn:clearhead:` scheme (RFC 8141 requires registration); a deploy pipeline in the CLI (couples every user's binary to our hosting).

**Trade-off accepted:** the names are only as durable as the domain's renewal; helper nodes cannot be referenced across graphs.

## Decision 48: Due Dates Can Contain Ranges

Decided 2026-10-02 by the human, from the open-enrollment case: preparing for enrollment (classes, comparing plans) can happen any time, but submitting cannot happen before enrollment opens.

we are going to expand the structure of the due date and the meaning, like the start date it can be a range of time/days and this range will represent the valid range of time when an action can be done.

if someone puts the date like now it will still be open so the assumption is it can be done any time before the due date.

if a start date or range is before or after a due date range, then that will become a lint to capture when a start date is in an invalid range

the assumption is that if you have other things that can be done before or after an action with a due range that those should be sibling actions with their own due dates or can simply be dependencies to the action with a range so we can communicate when we have actions to do before or after a specific action in a range

the practical update is that `@` no longer bounds anything: it is intention, when the person or agent plans to do something. `:` is the window the world sets: an optional lower bound ("can't do this before") and the deadline ("must be done by").

this separates "can't do this before" (the lower end of `:`) from "start doing at" (`@`), two facts `@` used to carry at once.

**A bound covers its written precision**, as ISO 8601 reads a reduced-precision value: a date covers its day, a minute its minute, a second its second. So `:…T17:00` is still on time at 17:00:59 and late from 17:01. This generalizes Decision 47 and needs no epsilon. The cost: `T17:00` and `T17:00:00` are different deadlines, and the spec must say so. (Revised by Decision 51: a time is an instant, in `:` and `@` alike; only a date covers a unit, its day.)

**The window is half-open**, `[lower, lateFrom)`: the lower bound's first instant is the first allowed one, and `lateFrom` is the start of the unit after the upper bound. The lint compares the intended block, `@` plus `|`, against it: `@` before the window opens, or the block ending after it closes, is a warning.

**Alternatives considered:**

- *A parent action carrying `@` and `:` as the window.* Rejected: `@` would mean "can't before" on the parent and "intend to" on the child, the same conflation moved by position, and the parent is a world event posing as a task.
- *Waiting on a calendar event (`event-triggers`).* Deferred, not rejected: it is the right tool when someone else owns the date and it moves. A written range must be edited by hand when that happens.

**Revises:** Decision 47's `@` reading ("not before the start of the 5th") and its "a datetime bound is that instant"; `specifications/action_file_format.md` Do/Due sections, where `@` is the lower bound and the range is inclusive; `specifications/ontology.md`, where `notBefore` derives from `@` and `@` maps to a not-before condition. `notBefore` becomes the latest lower bound of `:` over the action and its ancestors.

**Syntax** (standards first): an ISO 8601 interval, `:2026-11-01/2026-12-15`; a single `:` value is still the deadline alone. Only the full `start/end` form: no `start/P2W` (Decision 46 chose minutes over ISO durations) and no abbreviated end. A lower bound with no deadline waits for a real case; ISO 8601-2's open interval, `:2026-11-01/..`, is the standard answer when one comes.

**Open:** whether anything today hides actions until their `@`; if so, that behavior changes.

## Decision 47: A Date Means Any Time That Day

Decided 2026-10-02 by the human. A bound written as a date, without a time, covers the whole day, as a calendar's all-day event does: `@2026-10-05` is "not before the start of the 5th", `:2026-10-05` is "by the end of the 5th". A datetime bound is that instant. The DSL needs no new syntax; a date and a datetime are already told apart as written. (Revised by Decision 48: `@` no longer bounds; a date-only `@` still means the whole day for placing it. A datetime bound is that instant only at full precision; otherwise it covers its written unit.)

**Consequence for calendar sync:** a date-only `@` places an all-day event; a duration on it stays on the action, since RFC 5545 sizes a date-valued start only in whole days.

**In the application graph** (accepted by the human after the [time-model spike](history/time-model-spike/README.md)): a bound keeps its written value and gains the instant it means, which the projection resolves in the viewer's zone with the time-zone database. `notBefore` is the first allowed instant; `lateFrom` is the first late one, a date's next midnight. Queries compare instants only; SPARQL has no time-zone database, and the spike's as-written queries already disagreed between Oxigraph and rdflib. This is the application vocabulary doing its job: it may carry derived terms that represent the application precisely, provided each is computed from the files plus the viewer's context, never written back, and mapped to CCO like any other term. An export resolves floating times in the exporter's zone and should say which.

**Alternatives rejected:** a date as midnight (makes `:2026-10-05` due at the day's first instant, which no one means); times as written only (every query branches on datatype and zone, and engines diverge).

## Decision 46: Duration Is How Long the Work Takes, Not When

Decided 2026-10-02 by the human, while settling the time model for the application vocabulary. Until now the grammar bound `D` to a date (`@… D60`, also `:… D60`), lint E001 refused a duration without a do-date, and the spec's field order omitted `D`.

- **Duration is an action field of its own**: the expected length of the work in minutes, meaningful with or without a date ("what fits in thirty minutes?"). Minutes, as the grammar, schema and Core already have it; not ISO 8601 durations. Its sigil is `|` (`|30`), chosen by the human: `D` could stand only inside a date token, because a sigil character cannot appear unescaped in a title and the letter D must; `|` appeared in none of 303 real titles outside a link.
- **Calendar sync places it at the do-time.** With both `@` and `D`, the calendar block starts at `@` and lasts `D`. Without `@`, nothing is placed; the duration stays in the action.
- **`@` keeps its meaning, not before.** The calendar is where a sized action is placed, not a change in what `@` says. Whether a plan is an appointment (VEVENT) or a task (VTODO) stays with the plan's codec until a query needs it.

**Alternatives rejected:** duration as the length of the do-time's slot (no way to size undated work); ISO 8601 durations in the DSL (a second syntax for what every implementation already reads as minutes).

**Trade-off accepted:** E001 retires, and a line that wrote `:… D60` meaning a block ending at the deadline now means only "takes an hour".

## Decision 45: The Application Vocabulary Is the Graph; CCO Is Its Meaning

Decided 2026-10-02 by the human, after a spike rewrote three real queries (for-human, agenda, unscheduled) three ways with identical answers: today's v4, raw CCO, and a CCO-derived convenience view. Lines without comments, v4 / CCO / view: 12/27/6, 48/55/17, 50/53/17. Supersedes Decision 43's "Core emits the grounded ontology directly" and, for the application graph only, Decision 44's "no storage facts".

- **Core publishes a ClearHead application vocabulary**, `app:` (`https://clearhead.us/vocab/app/v1#`, named by the human the same day; it absorbs the retired `ws:` terms), owned by the specification beside the JSON schemas and SHACL shapes. It is what people, agents and saved queries query, and what `export` writes by default. It is coupled to our specifications and decisions on purpose, file and line included; if another backend arrives, those properties become optional.
- **The ontology is the mapping.** Each application term is defined by a SPARQL CONSTRUCT from it to CCO v2.2 and IAO terms, kept in the ontology repository; the mapping is the term's meaning, and an application term asserts nothing its mapping does not. The mapping stays whatever else changes: it is the vocabulary's meaning and, through the fixture, its test. A CCO export, by contrast, is only a feature: the application graph is the default, and nothing exports CCO until someone needs it (the mapping run over an export is one SPARQL call). Such an export carries no storage facts.
- **The specification's fixture is the contract between the two.** A workspace projects to an expected application graph; mapping that graph yields exactly the CCO `expected.ttl`, which passes the CCO shapes, reasons consistent under HermiT and passes the ontology's verify rules. Every application term must appear in the mapping, so none exists without a meaning.

**Alternatives rejected:** CCO as the queried graph (correct but unreadable: opaque IRIs, two kinds of state record per action, every closed-check repeated); a CCO-derived view (the spike's shape, but generated from the meaning rather than the other way round, so Core would emit 178 triples to publish 53).

**Trade-off accepted:** ClearHead owns a vocabulary again, bounded by the rule that it means only what its mapping says; the ontology repository now names the specification's term IRIs, so a change to an application term lands in the specification first and its mapping second.

## Decision 44: The Graph Holds the Work, Not Where It Is Kept

Decided 2026-10-01 by the human, while drafting the mapping in `specifications/ontology.md`.

- **No storage facts in the graph.** File paths, line numbers, workspace roots and calendar identifiers (`UID`, `RECURRENCE-ID`) describe a copy, not the work, and another backend (a future SQLite one) would have none. Queries return identities; a client that needs a location asks the CLI, which reads storage, for many identities in one call. The workspace's identity stays, as its named graph.
- **Record metadata is Dublin Core annotations.** A description and a created time are `dcterms:description` and `dcterms:created` as annotation properties, the way CCO annotates its own terms: no nodes, nothing for a reasoner to act on, nothing minted.
- **Recurrence is a repeating time condition.** A recurring action's rule is RFC 5545 `RRULE` text on its time condition, owned by the specification. No BFO-family ontology structures recurrence rules; schema.org `Schedule` and the W3C RDF Calendar vocabulary do, outside it.

**Alternatives rejected:** a ClearHead `ws:` vocabulary for locators (implementation detail in the meaning layer); CCO patterns for descriptions and created times (several nodes per action for facts no question reasons over); the structured `ical:rrule` form (a second vocabulary and an RRULE parser in every projection).

**Trade-off accepted:** clients make a second call for locations; a query cannot tell a recurring condition from a one-off one except by its text (revisit if a question must reason inside a rule).

## Decision 43: Core Emits the Grounded Ontology

Decided 2026-10-01 by the human. The specification represents the domain exactly as the ontology grounds it (`ontology/docs/domain.md`): CCO v2.2 and IAO terms, nothing of ClearHead's own. Core is the adherent that matters: it projects every workspace straight to that graph, and that projection is the core code change. The specification states the mapping from each DSL, charter and objective field to its pattern, with SHACL shapes for the output (Decision 42); the CLI's saved queries move to the new graph with their row shapes unchanged; the v4 namespace is retired.

- A plus-tag is a context: a condition on where, with what or by whom an action can be done. The set is open; any tag the user writes is a context. Areas of focus are not contexts (Decision 70: an area is a maintained objective).
- A plan's objective is an objective file. A charter names its objectives in frontmatter, and `init` seeds the root charter an objective file. A charter with none is a gap `doctor` reports, never a refusal to load.

**Alternatives rejected:** a compact ClearHead graph plus a published mapping to the standard terms (mints a vocabulary, against ontology Decision 1, and leaves two graphs to keep in sync); RDF only as an export, with queries answered from the domain model (gives up meaning in data); a charter's "Done when" counting as its objective (the human: the objective is a file); topic tags beside contexts.

**Trade-off accepted:** the graph is wordy (an action with a priority, a context and an energy is about a dozen triples) and saved queries grow to match. The JSON-LD context stops being a contract, since it cannot create the extra nodes; JSON-LD is serialized from the graph instead.

## Decision 42: Shapes Belong to the Specification, Meaning to the Ontology

Decided 2026-09-30. SHACL shapes and the JSON-LD context are a data contract, so they live in `specifications/schemas` beside the JSON schemas. The ontology repository holds only meaning (its own decisions are in `ontology/docs/DECISIONS.md`). Core implements the projection and tests its output against the specification's shapes, as it already does for the JSON schemas.

**Alternatives rejected:** shapes in the ontology (other users of the ontology may want different shapes, and the ontology would own a data contract); shapes in the CLI (the implementation would become the authority, leaving a second implementation nothing to conform to).

**Trade-off accepted:** a change of meaning can need edits in two repositories, the ontology and the specification's shapes, landed in that order.

## Decision 41: Agents Navigate Code Through One Shared, Read-Only Language Server

Structural questions about code ("who reads this field", "outline of this
file", "where is this defined") are answered by a language server, not by
`sed` and `grep`. An analysis of the 2026-09-18 overnight run found about 45% of
the bytes the agent read were code viewed by range or pattern.

Agents use one **headless neovim per worktree**, separate from the human's
editor and shared by every agent working in that worktree. It runs rust-analyzer
against the files on disk, which is what agents edit. Sharing is the right
scope because rust-analyzer holds roughly 2GB for this workspace, so one
instance per agent multiplies that for no gain. The human's editor is excluded
because driving it would move their buffers and cursor, and its unsaved buffers
show a world that is not on disk. The instance is **read-only**: agents query
(`references`, `definition`, symbols) and edit files with their ordinary tools,
never `lsp_apply_edit` or `rename` on the shared instance.

Raw language-server output is too verbose to use directly: one file outline was
about 20KB of JSON, larger than the file. Agents therefore read through compact
views run with `exec_lua` (grouped by file, 1-based lines), which cut that
outline to about 1.9KB.

**Alternatives rejected:** a semantic vector index such as LEANN (answers fuzzy
questions, not structural ones, and Rust is not among its AST-chunked
languages); a static SCIP index (goes stale on every edit); loading code symbols
into the RDF dataset (over-building). Semantic search of prose is a separate
question, to be reopened only if `okf search` and `rg` measurably fail.

**Not built yet:** the launcher script and the compact views are actions in the
`support` charter.

---

## Decision 40: Document Identity Is Optional, Domain Identity Is Required

A charter file may simply not have had its id written yet, which is normal for a
hand-written file. So the file-level document type carries an *optional* id,
and the domain `Charter` carries a *required* one; strictness increases at the
single conversion between them. That conversion receives the id as an
argument, supplied by the delivery shell, so `clearhead_core` never reads a
clock or RNG. Resolution order is frontmatter `id`, then the sidecar's
`charter.id`, then the shell-supplied ephemeral id.

Reads never write. Only `normalize`, the deliberate "you may add stuff" pass,
and the creation of a whole new document stamp an id, exactly as actions
behave. The write verbs (`update`, `close`, `jot`) edit document text and hold
no id, which also lets their new text and their revision check come from one
read.

**Alternatives rejected:** deriving the id from the title (a retitle silently
changes identity, forbidden by the spec's Concept Identity rules); minting
inside `parse_charter` with `Uuid::now_v7` (impure, and it made a read
non-deterministic); stamping implicitly on every write (every verb gains a
hidden second effect and the stamp shares a revision check with an unrelated
edit).

**Trade-off:** until `normalize` runs, an id-less charter has a different
identity each load. That only affects identity consumers such as query IRIs;
the `charter-document-without-id` finding keeps it visible, and the user chooses
when to stamp. Implementation plan: [crate-merge-and-charter-identity](history/crate-merge-and-charter-identity.md).

---

## Decision 39: One Binary, Two Crates

`clearhead_core` stays a separate crate because purity for native and
WebAssembly hosts is the one boundary that does real work. Everything effectful
(`clearhead-workspace-fs`, the CLI's commands, sparql and dataset, and the LSP
and MCP frontends) becomes one crate shipping one `clearhead` binary, with
`mcp` and later `lsp` as subcommands. `workspace-fs` had been split only to
serve multiple binaries, and the split left the CLI's `commands` bin-private and
unreachable by the other frontends.

Orthogonality is kept as one-directional dependencies between modules and
`pub(crate)` visibility, checked by a test, not as crate count. A solo
maintainer and users both pay for every extra crate. Splitting a module back out
is mechanical if the dependencies already point one way, so starting merged is
the reversible direction.

**Supersedes** the earlier "LSP stays its own binary" line of the pure-core
split. **Costs to plan for:** the nvim plugin's LSP `cmd`, and sparql reading the
on-disk dataset while an LSP answers from unsaved buffers.
Implementation plan: [crate-merge-and-charter-identity](history/crate-merge-and-charter-identity.md).

---

## Decision 38: Core Decides; Adapters Observe and Deliver

The pure-Core split established one host-neutral semantic implementation for
native and future WebAssembly clients. `clearhead_core` owns the domain model,
representation codecs, reference and reconciliation policy, RDF publication,
and prepared mutation decisions. It receives explicit inventories, snapshots,
revisions, workspace scope, and typed requests; it never discovers files,
checks path existence, reads configuration sources, acquires locks, recovers
journals, or writes effects.

Host adapters own observation and delivery. The native
`clearhead-workspace-fs` adapter resolves project/user layouts, maps logical
resources to OS paths, reads bytes, resolves configuration sources, validates
preconditions, and performs locking, journaling, recovery, fsync, and atomic
writes. CLI and LSP are drivers that compose Core with that adapter; Core does
not depend on either host. A path value may cross Core as inert source-location
or representation data, but probing that path is a host capability.

This supersedes Decision 17's proposed `WorkspaceStore` trait and optional
filesystem implementation inside Core, and the storage/query ownership portions
of Decision 12. It preserves their underlying intent—one shared semantic
implementation without coupling consumers to CLI presentation—through a
snapshot/effect protocol rather than a persistence abstraction. Decision 34's
recovery amendment and Decision 36's database-free RDF publication boundary
remain complementary.

The boundary is enforced rather than documented as an aspiration:

- `scripts/pure-core-source-gate.sh` rejects filesystem observation or delivery
  APIs in Core production source;
- `scripts/wasm-dependency-gate.sh` rejects native-only dependencies;
- Core's minimal feature profile builds independently of native delivery;
- `scripts/validate-pinned` delegates to the Core workspace gate, so the exact
  platform composition proves the same boundary.

---

## Decision 37: Bundle Tree-sitter for WASM, Don't Replace the Parser

The pure-core-split charter requires Core to compile for a WebAssembly host. Extracting durability cleared the native-only *crates* from Core's portable graph (a green `wasm32` dependency gate), but a real `cargo build --target wasm32-*` still fails: the `tree-sitter-actions` grammar is C, and `wasm32-unknown-unknown` ships no libc sysroot, so `parser.c`'s `#include <stdlib.h>` cannot resolve. This decides how Core's parser reaches WASM.

### One grammar is a capability multiplier, not a parser dependency

A single `grammar.js` currently yields, across the whole platform: parsing, incremental reparsing (the LSP's in-RAM model), **formatting** (topiary is tree-sitter-native — `topiary-tree-sitter-facade`, formatting from the grammar plus a query file), the relaxed error-recovery/quarantine model ([Decision 6](#decision-6-relaxed-parser-strict-linter), [Decision 34](#decision-34-relaxed-reader-strict-doctor)), and syntax highlighting for nvim and any tree-sitter editor. The WASM C-build problem is a narrow tax on *one* consumer of that shared asset, not a reason to give the asset up.

### Decision: keep the single generated grammar and bundle it into the WASM artifact

Core's WASM build compiles the tree-sitter C parser against a WASM libc so the parser ships *inside* the artifact — the module is the codec, ready on load, needing nothing assembled by the host. This honors the reason Core is a compiled library at all: capabilities come pre-linked, not wired together at runtime. The specific toolchain — `wasm32-wasip1` plus a browser WASI shim, or a wasi-sdk sysroot on `wasm32-unknown-unknown` — is build configuration that touches **zero** Core source and is chosen when the browser host is actually built (the deferred WASM-host milestone). Current lean: `wasip1` as the path of least resistance. tree-sitter needs only headers and an allocator, and its allocator is overridable via `ts_set_allocator`, so the sysroot supplies the small surface cleanly.

### Alternatives rejected — each pays in drift

- **Host provides the parser** (e.g. Obsidian's web-tree-sitter): splits the codec across the language boundary — CST-walking logic runs in JS per host, or trees are serialized across — reintroducing exactly the format drift this charter exists to kill.
- **A second, pure-Rust parser in Core** (tree-sitter kept only for editors): two implementations of an evolving grammar that tree-sitter *cannot* co-generate in Rust. The divergence that bites is error/recovery behavior — the least conformance-testable surface and the most user-visible (editor recovers-and-quarantines a file the CLI hard-rejects).
- **Replace tree-sitter with a PEG/parser-combinator grammar**: makes WASM trivial but is strictly worse than the above — the same two-parser drift *plus* re-eating topiary formatting, and, taken to its only drift-free end (rip tree-sitter out everywhere), throwing away incremental parsing and editor highlighting too.

### Trade-offs

The cost is a bounded, one-time build-infra tax on the WASM host, versus an unbounded, ongoing correctness/maintenance cost concentrated in the least-testable place. That asymmetry is the whole decision. Nothing here blocks today: Core is already dependency-portable, and the tax comes due only when a browser host is built.

---

## Decision 36: RDF Is Publication, Not a Backend

The extraction of `clearhead-graphd` left one query runtime looking like the platform's graph backend, entangling several distinct concerns behind a single subprocess: the canonical DomainModel-to-RDF mapping, a *second* hand-built JSON-LD serializer, an ephemeral Oxigraph store, saved-query families, shape validation, and terminal/DOT rendering. This decision draws the boundary the RDF publication charter needed before any code moved — closed and archived at [`.clearhead/archive/01a01833-3f9d-7b03-b0c7-8701aa1517df.md`](../.clearhead/archive/01a01833-3f9d-7b03-b0c7-8701aa1517df.md).

### The dataset is the contract; the engine is optional

The plaintext workspace remains the only canonical write model. RDF is a **deterministic, replaceable snapshot** of the validated domain model along a one-way read path (`plaintext -> DomainModel -> RDF dataset`). Missing triples are not deletions, external graph mutations do not sync back, and there is no generic RDF import, endpoint proxy, or round-trip that recovers workspace *source* from RDF.

The canonical dataset is defined **engine-neutral**: named-graph identity (`urn:clearhead:workspace:<uuid>`), entity IRIs, the term cross-reference, datatypes, and determinism hold whether or not a SPARQL engine is installed. A single projection owns every ClearHead RDF statement, and **JSON-LD is a serialization of that one dataset**, not a parallel export path — this kills the drifting second serializer, the same anti-pattern Decision 32 rejected for CLI output. Local SPARQL is an *optional evaluator* over exactly that dataset: an in-memory, one-shot store, never a persistence, federation, or backend layer. A minimal build compiles no query engine.

### Scope migrates faithfully; it does not expand

The projection covers Charter, Plan, Action, Context, and Workspace. `Objective` is declared in the ontology-out seam (`ontology/v4/ONTOLOGY_OUT_CONTRACT.md`) but currently emits no triples; rather than silently omit it or grow new mapping mid-migration, it is recorded as **reserved-but-not-projected** — a tracked gap. The migration proves the existing surface moves faithfully before anything new is added.

### One authority for terms

`ontology/v4/*` is the canonical source for vocabulary, schema, context, and shapes. Any `*.v4.*` files vendored inside an implementation (e.g. a graph module's `resources/`) are copies for offline stability, to be verified against the ontology repo and never forked from it. This keeps Decision 1's "loosely couple the ontology" posture: implementations *consume* the contract, they do not become a second one.

### Consequences

- `specifications/ontology.md` now separates the normative **Canonical RDF Dataset** from the non-normative **Optional Local SPARQL Evaluation**; the old "RDF Graph Layer" framing (which described the Oxigraph runtime as the reference) is retired.
- Client presentation (index/tree families, terminal tables, DOT, custom NDJSON) is not part of canonical publication and survives only where a demonstrated client still needs it.
- graphd's retirement is a *consequence* of these replacements landing and being proven, not the first step.

## Decision 35: Source Trust Is a Capability

Decision 6 permits Tree-sitter to recover a useful syntax tree from a live, partially-written buffer. That recovery is for diagnostics and editing support; it is not proof that fields, hierarchy, or UUIDs remain attached to the action the author intended. A real incomplete `[[link` demonstrated the distinction: generic recovery crossed into the next action and attached its UUID to the preceding action. Formatting the recovered `ActionList` then destroyed history.

Core therefore exposes two capabilities. `ParsedDocument` is recoverable input: the linter and LSP may inspect it, report every parser issue, and offer surgical code actions. `TrustedDocument` is obtainable only when no `ERROR`, `MISSING`, or named recovery issue exists. Any operation that rewrites existing source or lowers it into semantic workspace state must require the trusted capability. Recovered action files are quarantined from the domain model rather than risking false identity or relationships; their diagnostics remain visible.

The formatter does not depend on lint policy. Parser integrity issues are shared facts: the linter explains them, while the formatter only accepts/refuses the capability. Semantic lints that cannot cause source loss do not block formatting. Formatting stdout is still a rewrite boundary because users can pipe it over a file. LSP formatting returns no edit for untrusted source. Serialization of new, already-typed domain values remains valid without a source capability.

The governing rule is: **parse broadly, interpret cautiously, rewrite only with proof**. Grammar-specific recovery and code actions can improve over time without weakening this boundary.

For wiki links, keep valid `link` nodes in the grammar because Tree-sitter highlight queries use their label/URL children for concealment. Recovery is made structural rather than line-based: link content may span whitespace and newlines, but an unescaped `[` is a synchronization point. A missing `]]` then produces a bounded Tree-sitter `MISSING` token before the next `[state]` action, so the next action and UUID remain independently attached. The LSP offers a surgical “Close incomplete link” insertion at that exact missing-token range; it still returns no formatting edit until the repair lands.

## Adding Optional Charter UUID to Actions file

After wrestling with the issue for a long time ive decided the best thing to do about dangling references is allow for an optional frontmatter field of some kind that will allow action files to represent a parent thing at the start or end of the file.

while i dont love the idea, this ensures that we can have referential integrity even when we are in situations where someone moved or renamed the file, thus breaking the implicit link we use in the workspace specification

This also opens the possibility of using things like virtual text to overlay the details of the parent charter rather than trying to make it a visual change

with this also we will be able to use doctor to automatically fix workspace-level issues as well rather than paper over them

new syntax will need to be introduced, tested, and parsed but this will ultimately improves the resiliency of the format while maintaining the commitment to backwards compatibility

### Implications

We already keep the link between the charter and actions in the sidecar but this also allows us to have a second source to actually check or change the structure by checking that the uuid in the sidecar matches the uuid of the action file itself

this also means we will likely have highlight rules to hide the uuid at a filter level.

Still this all should make tracking down changes in the structure of the data model much easier since we can do this automatically using cli commands or even during the lsp creation so that we ensure the workspace is up to a good standard without allot of hand-cleaning

## Decision 34: Relaxed Reader, Strict Doctor

Designing `clearhead doctor` (the trust charter's workspace fsck) surfaced that `load_workspace` currently entangles three roles: it **reads**, it **heals** (`recover_pending` replays interrupted write journals before reading anything), and it **judges** — but badly, hard-failing the entire workspace on one corrupt sidecar (`read_sidecar(...)?`) while burying real problems in `eprintln` warnings that `--json` consumers never see. A read-only doctor cannot be built on that function: calling it mutates the workspace before checking it, and it aborts on exactly the workspaces that need diagnosing.

### The split

Extract **`read_workspace`**: a pure, non-mutating, fault-tolerant reader that never refuses the workspace. Per-file failures — unparseable `.actions`, corrupt sidecar JSON, syntax errors dropping actions — become **findings** (plain data: code, severity, path, message, mirroring `LintDiagnostic`) returned alongside whatever loaded with clean parser integrity. Decision 35 later tightened this boundary: a file requiring parser recovery remains available for diagnostics but is quarantined from semantic workspace state. Then:

- `load_workspace` = `recover_pending` + `read_workspace` + surface the findings as warnings. Behavior for existing callers is unchanged.
- `doctor` = `read_workspace` + the cross-file checks, rendered human-readable or `--json`, exit codes distinguishing clean / warnings / violations.

This is Decision 6 (relaxed parser, strict linter) lifted from the file level to the workspace level: the reader is liberal and reports what it saw; the doctor is the strict judge. Same shape, one level up.

### The line between recovery and cleanup

Journal replay stays a `load_workspace` side effect deliberately: replaying a `.pending` journal *completes an already-committed write* — without it, reads see torn multi-file state. That is crash recovery, and recovery-to-consistency is a legitimate obligation of loading.

> **Amended (pure-core-split charter, 2026-08-21):** recovery-to-consistency is still a real obligation, but it is the *host's*, not Core's. When durability moved to `clearhead-workspace-fs`, `recover_pending` left Core with it, so Core's `load_workspace`/`read_workspace` became equally pure readers that never mutate — both now observe pre-crash bytes as-is. The native adapter runs `recover_pending` under the workspace lock *before* handing bytes to Core, preserving the recover → snapshot → prepare → commit ordering this decision relied on; the obligation simply lives on the correct side of the WASM line. A weaker host that cannot recover forward reports partial state honestly instead.

Everything else — orphaned `.tmp.*` staging files, sidecar entries whose action is gone — is **tidying**, and tidying is never a side effect of reading or diagnosing. Cleanup belongs to explicit, idempotent commands owned by each file surface. A future `doctor --fix` is sugar that *invokes those commands*; it does not grow fixing logic of its own. Doctor itself reads, always.

### The check inventory (initial)

Grounded in the 2026-07-04 survey of the workspace layer; the linter keeps intra-file validity, doctor owns cross-file coherence:

- **Load integrity** — files that fail to parse or lose actions to syntax errors (today: stderr warning only; the query-system charter file dropped out silently until 2026-07-02)
- **UUIDs** — duplicates within and across files (copy-pasted lines; the load path currently masks cross-file duplicates)
- **References** — dangling predecessors (explicit UUID refs, unlike parents which cannot dangle by construction, Decision 33); unresolvable charter `parent:` aliases
- **Aliases** — collisions (`name_to_alias` is last-writer-wins today)
- **Sidecar ↔ actions** — orphaned sidecar entries; unparseable sidecar JSON; `external_schedule_id` pointing at a recurring Plan UID absent from `plans/`
- **Calendar** — `plans/<slug>/` directories matching no charter (load currently invents an implicit charter instead of reporting)
- **Durability residue** — a `.pending` journal present (report, do not replay); orphaned `.tmp.*` staging files

---

## Decision 33: Round-Trip Fidelity Lives at the Text Boundary

Decision 9 committed us to a *lossless* round-trip between the `.actions` text and the domain structs. This decision records *where* that contract is actually at risk and how we enforce it — because a design conversation about "add round-trip property tests" surfaced that most of the surface is better protected by more static tools, and only a narrow residue is a genuine test target.

### The type system owns the model; the test owns the crossing

The type system already guarantees an `Action` is well-formed *in memory*. It guarantees nothing about `parse(format(x)) == x`, because `format` and `parse` are hand-written string manipulation over three independently-maintained artifacts — the formatter (`fmt_content`), the tree-sitter grammar, and the Topiary query — that must agree on one wire protocol. No type relates three programs. So the round-trip contract's real job is *not* "is the model valid" (types and tree structure cover that); it is "do those three artifacts agree," and that is the only thing that needs a round-trip check.

Consequently, most candidate invariants get pushed to a more static layer:

- **Referential coherence** (parent exists, no cycles) — free by construction: the parser builds `parent_id` from `>` nesting, so it *cannot* emit a dangling parent. A generator would produce trees, not flat lists, for the same reason.
- **Datetime precision** — a *type* concern, not a test concern. Make the type's expressiveness match the format's (or vice versa) so there is nothing to lose.
- **Horizontal spacing** — already fixed and guarded by a regression test.
- **Ambiguity of human intent** (`#42` — id, or literal, or half-typed?) — a *lint* concern, never a test. The file is a live buffer that passes through many not-yet-valid states while editing; hard validation fights that. This is Decision 6 (relaxed parser, strict linter) applied to the text boundary.

Net: a full property-test *generator* over arbitrary `ActionList`s is over-scoped. The right-sized tool is targeted round-trip tests aimed squarely at the artifact-agreement residue, plus pinned regressions for real bugs.

### Two concrete rulings

**1. Context tags: comma is canonical; the parser recovers space form losslessly.** The formatter and grammar use the comma form (`+work,meeting,client`); the spec documented the space form (`+work +meeting +client`). Space form parses as separate context nodes, and the parser was *assigning* per node — silently keeping only the last tag (the multi-tag data-loss bug found by dogfooding 2026-07-02). Resolution: the formatter continues to emit the comma form as canonical, and the parser *collects* every context node rather than overwriting, so a spec-following hand-authored file is recovered without loss rather than corrupted. Be liberal in what you accept. (Implemented: parser append + regression test; spec aligned.)

**2. Reserved characters in freeform fields require explicit escaping.** `$ # + < *` etc. carry syntactic meaning. If a title genuinely needs one (`save $500`, `PR #42`), the human escapes it, and the *formatter* is obligated to escape on write so its own output always round-trips — escaping is a write-side discipline, never a read-side heuristic that guesses intent. An *unescaped* reserved char in hand-authored text is a **lint warning**, not a parse error and not a test failure (again: live buffer, Decision 6). Status: **decided, not yet implemented** — escaping is currently absent from all three layers (formatter writes names raw, parser does not unescape, grammar has no escape rule). This spawns a coordinated grammar + parser + formatter action; the targeted round-trip tests land with it, since escape/unescape survival through Topiary is precisely the artifact-agreement residue worth testing.

---

## Decision 32: Single Semantic Output Contract

Refines Decision 29 (TTY-aware output). `read actions` and its siblings emit exactly **one** JSON shape: the JSON-LD document (`@context` + `@graph`). The `json` flag value is kept as an alias for `json-ld` purely for `jq` muscle-memory — it resolves to the same one format.

The question that prompted this: should we also expose a "raw" flat JSON array? The answer is no, and the reasoning generalises past this one command.

### Why one contract

A JSON-LD document is already valid JSON, so `jq` and every JSON parser handle it today — the "JSON vs JSON-LD" framing is a false choice. What "raw JSON" would actually mean here is `serde_json` over the in-memory `ActionList` struct, and that has three problems:

- **A second serializer drifts.** Two output paths means every new Action field has to be reflected in both, and they diverge the first time someone forgets. This is exactly the parallel-implementation anti-pattern the core-seam charter exists to kill.
- **It discards the thesis.** Local-first *plus* RDF/ontology semantics is the platform's differentiator. Stripping `@context` throws away the tie to SPARQL/SHACL and the ontology repo for a convenience.

### Alternate shapes are views, not copies

The legitimate need behind "raw JSON":  the `@context` block is verbose and `.["@graph"][]` is clunkier than `.[]`. When that friction actually shows up, the answer is a **config view on the one pipeline** — e.g. a `--flatten` / `--no-context` flag that drops the envelope and emits the bare `@graph` node array. Same serializer, same vocab names, less envelope. This is deferred (YAGNI)

### Trade-off

Consumers pay a slightly heavier default payload and a longer `jq` path in exchange for a stable, semantic, single-sourced contract.

---

## Decision 31: Plans-vdir synchronization boundary

ClearHead integrates with one iCalendar vdir per workspace, at `<data_root>/plans/`; its location is not configurable (the `plan_path` setting was removed 2026-09-24 because a vdir shared across workspaces quarantines the other workspaces' collections). The filesystem is the complete boundary. A CalDAV server, vdirsyncer, Syncthing, Git, mounted storage, or no transport may sit behind it; core and the CLI have no account, server, href, ETag, or vendor-property concepts.

ClearHead authors VTODO only: RRULE-bearing VTODOs are recurring Plan masters and standalone VTODOs project Actions. Other iCalendar component types are outside the ClearHead projection. There is no legacy Plan compatibility, alternate import, or migration command; during pre-release development, existing files are fixed directly.

Standalone fields synchronize independently with a three-way merge:

- **A** — current Action value
- **B** — last agreed value in `.clearhead/sync/plans.json`
- **C** — current standalone VTODO value

Comparing A and C independently against B respects edits from either side without relying on timestamps. Identical edits converge; divergent edits conflict. One field conflict does not block safe changes in another. The merge bases are local projection history, never Action fields or charter sidecars.

Calendar-created standalone VTODOs become root Actions in the charter selected by their vdir directory. Missing resources are recreated and have no lifecycle meaning; only VTODO STATUS changes Action state. PRIORITY and CATEGORIES use their standard RFC 5545 properties directly. Existing resources retain unknown properties, alarms, original UID, and transport-selected path.

## Decision 30: Workspaces as first-class entities in new application ontology

after pondering the work for awhile we have be working through many workspace-specific problems that have made two needs clear:

- there needs to be separate application level ontology that extends the existing ontology of the domain to include workspace specific properties
- workspaces should be a first class entity within the system so they can be understood
- like all the other entities we will have a sidecar json to capture the work that we dont want to capture in the prose we may introduce

this makes the workspace itself more coherent and makes it so that we can define types around them rather than needing to have them be only in application code

## Decision 29: TTY-Aware Output and CLI Composability

The CLI detects whether stdout is a TTY (`isatty`) and adjusts output accordingly. No flag is needed for the common cases — context decides.

| Context | Output |
| --------- | -------- |
| Terminal (TTY) | Human-readable table/tree |
| Pipe or redirect | Native file format |
| `--jsonld` | JSON-LD (always, regardless of context) |
| `--ids` | One UUID per line (always, regardless of context) |

**Native format** means the format the entity actually lives in on disk:

- Actions → `.actions` DSL
- Charters → Markdown + YAML frontmatter
- Plans → vdir/iCal

This makes `>` redirection trivially correct — piping to a file produces a valid, parseable workspace file. It also enables clearhead-to-clearhead pipelines where mutations accept native format on stdin.

**IDs** (`--ids`) output one UUID per line for xargs-style reference piping:

```
clearhead read actions --charter lsp --ids | xargs -I{} clearhead update action {} --state in-progress
```

Explicit flag overrides always take priority over TTY detection.

## Decisions 28: Separate Graphs for separate workspaces

this repo itself has brought up the difficult question of how different workspaces relate to one another and i think i know how we want to do this.

RDF has an existing concept of named graphs so we are going to leverage that to ensure the domain models remain portable while still having the ability to query acrossed workspaces if people do so choose. by doing this, we are going to allow as much sophistication as we want in terms of bringing graphs from different places (or even people?) together while still maintaining the ability to keep them separate when we want to.

from a filesystem perspective this allows us to pull multiple workspaces and have the ability to query across them or query a single workspace without worrying about how the structure are going to coalesce.

but basically there will be a 1-1 relationship between workspaces and their graphs with the ability to move between the workspaces as needed and with the ability to actually do this work using sparql queries entirely

## Decisions 27: Upcoming Actions

In orde to make structure of time easier to see in the files we want to support the introduction of `<charter>.upcoming.actions` files that can be used to denote actions that are upcoming but not yet active.

this is primarily intended for long-running, recurring actions that are going to be active in the future. Now, we already have limits for generation but we will be adding some more complexity here

### Configuration

we will add a new option to be able to configure how many *instances* of a recurring action will live in the *primary* action file with the assumption that ALL remaining actions generated will actually go to the upcoming actions file, this way we can have a clear distinction between what is active and what is upcoming without needing to rely on the dates themselves for that distinction.

now its important to note that we have two config options now:

- number of intances generated TOTAL
- number of instances kept in the primary file

the first number MUST be greater than the second, otherwise, we run into bugs around generation

if the number of upcoming instances is not designated, then they will default to 1 instance in the primary file

while the default TOTAL instances is 10

#### per-schedule configuration

individual events will be able to override this global configuration with a per-schedule configuration that can be used to designate how many instances of that schedule should be generated in the primary action file, this way we can have some schedules that are more active and have more instances generated in the primary file while other schedules that are less active or less important can have fewer instances generated in the primary file and more instances generated in the upcoming file

this will be done in the same manner as templates with the `upcoming:` key in the config file follow by the integers we want to remain in the primary file

now they can also update the total with the `total:` key so here we have something like this.

#### handling upcoming actions

users are able to still update these upcoming actions and be affected

- if an action is completed/cancelled that is upcoming it will not be brought to the main file and will be archived like any other action

#### workflow

the main thing that i want to distinguish here is the workflow around the structure of the 3 stages:

- expansion
- archival
- movement

we first EXPAND the instances so that all upcoming instances and primary instances are there.

Next, we finish either primary or upcoming actions and then ARCHIVE them like we are normally doing but archive should also now handle upcoming actions so that we can allow people to move stuff specifically, this mean completed/cancelled actions in upcoming get swept to .completed.actions the same way primary ones do

Finally, people can easily MOVE actions from the upcoming to the primary file based on if there are existing actions (open or closed) that are part of the recursion

so the assumption is that if you want to remove actions you will archive them and then when youre ready you will run the move command or some such to get that working

if people want to automate that they can but these commands are our primary method of editing

so the worflow is:

1. user creates schedule
2. expand is run to generate the instances
3. user completes some actions
4. actions are archived
5. user runs move command to move upcoming actions to primary file

do note, the move command can break and warn the use that expand must be run

## Decisions 26: Plans as their own folder

After a deeper study of how various vdir applications work i figured out that things will likely work better if all the calendars are in one single folder rather than having them as a sidecar to the charters themselves

in addition, they need to be only a single level as many applications assume all calendars are within a single folder so we are going to need to handle the depth as well.

to do this, we will extend the reference syntax to allow an alternative for the `/` delimiter which may be something like `-` so that we can have the syntax represented within the structure itself rather than needing to make an explicit sidecar since we want to just conform to convention

### Breaking Changes

This means we will be going back on the placement decision from earlier and we are going to start working that into the various layers so that we are doing what is necessary to get this all working

## Decision 25: Replacing Planned Act with Action

We have been struggling with this distinction for awhile and ontologically the problem is that planned acts MUST have a plan as they are instance of that plan. by contrast our actions may have a single due date, or no due date at all, meaning they have no plan associated with them.

to handle this ontologicaly confusion we are going to replace planned act with the action which will serve as a SIBLING to the other objects under the ontology rather than being an occurant as planned act it.

the distinction is that actions CAN have plans, but they dont HAVE to have plans, making them more indpenedent and more aligned with how we think about this low layer

this continues to process of making the onotlogy an extension of CCO rather than using it wholesale but i feel that we have struggled with this distinction long enough that i dont want to break the commitments of the object and make it hard to integrate with the work

### Details

- Plans exist only for recurrence — not for single dates.
- Single dates are adorned on Action directly, not expressed via a Plan object
- Standalone VTODOs project single-date or unscheduled Actions; only RRULE-bearing VTODOs instantiate Plans
- we are keeping the per charter distinction as we cant use categories within google calender to denote charters and we want to be able to have multiple charters in the same calendar if we want to, so this is a good way to keep that distinction without needing to rely on the calendar semantics for it
- cco:PlannedAct is retired as a standing type — Actions fulfill that role relationally when prescribed by a recurring Plan
  - CCO has no natural class for committed-but-not-yet-executed tasks; Action fills a genuine domain gap rather than inheriting from Plan or PlannedAct

## Decision 24: json sidecar

while i was pondering the linkage between actions and ics files i realized the best way to handle this problem of linkage is the introduction of a json sidecare for each charter (optional) that can be used for various purposes of adding data that we dont want to bother the humans with we might even make these hidden files to make that even more explicit

it will be something like `.<charter>.json` within the same folder of the core action file so that we can retain machine-managed metadata such as the recurring Plan UID and occurrence key without cluttering the Action DSL

this will all be captured into the domain model as just normal properties and in the graph as links but for our day to day this will allow us to keep working without cluttering the workspace or the files with the data we dont want to bother with

## Decision 23: Moving charters to a subfolder

in order to make the process of making parsing trivial for implementors, i have decided the best structure to adopt is putting the actions, charters, and plans in a dedicated "charters" subfolder within the workspace

this means our "inbox.actions" file will now be "charters/inbox.actions" and our "work.md" charter file will now be "charters/work.md"

this also makes it easier to do things like "clearhead_cli read --charters" to read all the charters in the workspace without needing to worry about other files that might be in the workspace and it also makes it easier to do things like "clearhead_cli read --charters work.md" to read a specific charter file without needing to worry about other files in the workspace

this refers to BOTH the structure of the project-local and user-scoped workspaces and will alter how we search for things

## Decision 22: Keep ontology source-agnostic; map ICS through neutral external identity fields

As we move plans/schedules into `.ics` and keep `.actions` focused on actions, we need schedule linkage for deterministic generation without hard-coding calendar semantics into the core ontology.

### Decision

1. The core ontology/domain model remains source-agnostic.
2. Calendar-specific semantics stay in an integration profile (ICS mapping contract).
3. Generated planned acts carry optional neutral linkage fields:
   - `externalScheduleId` (series identity)
   - `externalOccurrenceKey` (instance identity)
4. ICS profile maps:
   - `externalScheduleId <- recurring VTODO.UID`
   - `externalOccurrenceKey <- RECURRENCE-ID` or canonicalized occurrence datetime
5. Deterministic generation uses these keys for idempotent expansion (recommended UUIDv5 derivation).

### Rationale

- Keeps the ontology portable beyond calendar-backed implementations.
- Preserves deterministic regeneration and traceability.
- Avoids coupling core semantics to RFC 5545 object terminology.

### Consequences

- Specifications must distinguish core ontology language from ICS integration language.
- Calendar-component-specific naming in the ontology remains generalized.
- VTODO fields stay in the projection layer while core uses neutral identity fields.

## Decision 21: `ics` as the plan format

ive been working through the idea of decoupling the various aspects of planning and i realized that we should try to pawn off the when to the tool that does this the best, the calendar and to make the role of the actions format more distinction without needing to encapsute a bunch of rrule logic

this means plans will now be represented as `ics` files which can easily be created within any standard calendar application and which other applications can easily read and edit as well.

this means that the actions format will be losing support for rrule syntax as they will now take the place of the planned act domain object and will be the thing that gets automatically generated when reading these ics files.

this makes both systems simpler while also being more able to differentiate the role of each piece and also makes it so that we can leverage existing tools for working with calendar data rather than needing to build our own syntax for it.

planned acts will still utilize the uuid v5 but will now use the calendar id as the namespace rather than the way we had it before where the ttl had the link which makes this much easier to control

this means that the ttl will now be used for nothing but the central archive which is where it excels as a data format

### Template support

while normally we will support the calendar event itself becoming an action, in order to make this easier we will also support the idea of having template files in the `templates` directory of the workspace that can be leveraged to create complex process chains in a recurring manner based on the calendar events

In addition, the templates can then be used for other usecases like starting a charter off with a known set of planned acts and customizing them from there to make things easier to understand

### Small wrinkle: vdir, not just ics

so from doing more research ive determined that the protocol for storing the ics files *on disk* is this [vdir format](https://vdirsyncer.pimutils.org/en/stable/vdir.html)

this is the stable way that we keep things syncable to external calendars so we are going to follow this standard so that calendar apps like khal can just be pointed at the plans folder of that given charter.

then, when more sync is required we can then properly leverage calDAV to actually sync this to external calendars since vdir was designed to be easily translated to calDAV and other calendar protocols

## Decision 20: Provisional project local scope

After much considerations, im undoing decision 5, the user-level storage only decision, and instead going with a provisional project local scope.

now, the problems were still there i dont think i plan to do a recursive search of the filesystem, but instead, we can have a simple mechanism for designating a project local scope where we look for a `.clearhead` or `next.actions` file in the project root directory (we will have to do a check if we are in a project directory)

we will also have a config option to designate whether people want to have the cli and other pieces be dynamic or if we want to look at a single workspace every time

### What changed?

Decision 19 opened the design space allot more to allow for project-scoped work now that we are going to be able to designate everything through git.

allot of work has gone into making this process git-friendly so we want to make sure that we can leverage that where necessary

besides, it could be argued that people would want their plans related to a project to be deeply coupled to the project itself and not just floating around in a user-level workspace, so this allows for that use case while still allowing for the individual use case as well

Another thing people will be able to do is designate a config option for adding additional workspaces in the CLI so that if people DO want to navigate and add everything to a single query, they can but we will default to one workspace at a time

#### Considerations

Now, this also means we are going to have different RDF graphs for each workspace without extra work and maybe we consider a format where we can look at different graphs but that isnt the end of the world honestly and again it might be helpful for people to have many smaller graphs with the ability to aggregate them later with a strong query engine rather than forcing people to put everything in one place

still, this allows git to be a first-class citizen and opens the possibility of managing a project entirely within the repo which i honestly think is table stakes for what we are building here since this is meant to be something developer friendly is tremendously important that we meet people where they are rather than building for a customer im not sure exists

## Decision 19: CRDT Sync as Feature not Root

After reflecting, we are going to add an update to decision 2.

In the older format, we were using the CRDT as the main root because i wanted this to be the core way we had several devices speak. However, I really want to support the use case of someone just editing the files by hand and using the CLI locally before the structure of the CRDT is fully added.

This does a few things:

- Simplifies the CLI and LSP server implementation so they are unconcerned with the CRDT layer.
- The CRDT will operate on the on-disk files as a secondary source of truth when enabled, but the files should be able to live on their own
- the CRDT server will need to be able to read the workspace files but that seems fine overall and it makes things easier to structure our work

So we are going to take some work of simplifying the CLI and LSP to make that experience really tight, with plans for the sync server to be something that we do in JS later

2026-11-14 (Darrion, in talk with the facilitator): the same holds for a database. A SQLite-centric core was considered as a way to drop the workspace, filesystem, doctor and archive machinery, and declined: the files would become projections with little reason to exist. SQLite as a query index beside the files (in place of oxigraph, Decision 18) is a separate question and still open.

## Decision 18: RDF Store

In line with the work outlined below on the CRDT layer, we will also be decoupling the RDF store from the core hotpath.

Before, we were kinda keeping this all in sync, but now, instead we will do something where CLI commands using queries will just load the current state into oxigraph from the files themselves, assuming that if there are changes from the CRDT, they have already been projected to the workspace, so that we can answer questions.

We will largely avoid RDF queries in the LSP since it must be really used carefully to avoid perfomance issues and if we do have something running then we want to be careful

## Decision 17: WorkspaceStore Trait

> **Superseded by Decision 38.** The persistence-shaped trait and optional
> filesystem implementation inside Core were not adopted. Shared semantics now
> consume host-supplied snapshots and emit effects; native storage lives in
> `clearhead-workspace-fs`.

### Context

The LSP/sync server decoupling decision (below) raises a question: where does workspace management live? Currently, loading/saving domain objects (plans, charters) and discovering workspace contents is spread across both clearhead-core (crdt.rs has `Workspace`, `CrdtStorage`, `ActionRepository` with `std::fs` calls) and clearhead-cli (workspace.rs for file/charter discovery, its own crdt.rs for XDG resolution and schema migration).

Both the CLI and the future sync server need these operations. A database or mobile app would need them too — but shouldn't be forced into filesystem assumptions.

### Decision

Define a `WorkspaceStore` trait in clearhead-core that abstracts "load/save domain objects by key." The trait covers:

- Listing objectives in the workspace
- Loading/saving `DomainModel` for an objective
- Loading/saving `Charter` for an objective
- Discovering all charters in the workspace

Storage backends implement this trait:

- **Filesystem** (`.actions` + `.md` files) — behind an optional feature flag in core
- **Database** (SQLite, etc.) — consumers implement as needed
- **In-memory** — always available, ships with core for testing

The CRDT sync layer sits *above* this trait. A sync server uses a `WorkspaceStore` to project CRDT state outward, but the store has no knowledge of CRDTs or synchronization. When the LSP is connected, it controls projection timing (gating). When no editor is running, the sync server projects through the store directly.

### Rationale

- **Multiple consumers:** CLI, LSP, sync server all need workspace operations
- **Multiple backends:** Filesystem is one option, not the only one
- **Testability:** `InMemoryStore` eliminates temp directory gymnastics in tests
- **Clean CRDT boundary:** Store doesn't know about sync, CRDT doesn't know about storage format

### Alternatives Considered

1. **Pure path mapping in core:** Core returns paths, consumers do I/O
   - Rejected: Dishonest about the abstraction — it's not "give me paths," it's "load/save domain objects"
2. **Separate `clearhead-workspace` crate:** Shared crate for filesystem operations
   - Rejected: Extra crate when a feature flag in core achieves the same thing
3. **Keep workspace logic in CLI only:** Sync server imports CLI as library
   - Rejected: CLI has interactive/display concerns that don't belong in a sync daemon

### Implementation

- `clearhead-core/src/store.rs` — trait definition, `ObjectiveRef`, `DiscoveredCharter`, `InMemoryStore`
- Phase 2 (future): `FsWorkspaceStore` behind `fs` feature flag
- Phase 3 (future): CLI refactored to use trait instead of direct filesystem calls

## Decision 16: Decoupling LSP from CRDT Sync

Ive been building up the work and i realize now that having the LSP server directly manipulate the CRDT document is causing some issues around the fact that we want to be able to have the LSP server be a more general tool for working with the DSL files rather than being tightly coupled to the CRDT syncing and merging.

Instead, the future sync server that will be handling automerge will also be the primary tool responsible for manipulating the CRDT documents based on requests for changes it recieves

Instead, the LSP will just check a UNIX domain socket to see if the sync server is running, if so, it pushes changes to the sync server after its modifiications, and recieves edits over that same socket.

If not, if moves on as it normally would, just modifying the file and letting the formatter and linter do their thing without worrying about the CRDT document at all. this way those who dont want to leverage the CRDT syncing can still use the LSP server for the other features without needing to worry about the syncing piece at all.

## Decision 15: Semantic Patch + Projection Gating for Multi-Device Sync

**Date:** February 2026  

### Context

ClearHead is local-first and editor-centric. Multi-device sync introduces a failure mode where remote updates can cause confusing or "funky" merges if we treat the DSL file as the merge surface or if we rewrite projections while a user is actively editing.

The sync architecture already establishes the CRDT as the source of truth and the DSL as a projection. This decision clarifies *how* we bridge editor saves, CRDT updates, and multi-device synchronization without relying on text merge semantics.

### Decision

1. **Semantic changes are represented as patches over stable domain identifiers.**
   - The fundamental unit of change is a domain-level patch (e.g., "set priority", "rename", "add context tag"), addressed by stable UUIDs.
   - These patches are applied to the CRDT, not to DSL text.

2. **Sync merges occur at the CRDT layer; DSL merges are avoided.**
   - Devices synchronize CRDT state (plans + processes) using CRDT merge semantics.
   - The DSL remains a deterministic, regenerable projection.

3. **Projection writes are gated by user intent ("safe moments").**
   - Remote CRDT updates may be received at any time.
   - Rewriting projected DSL files is treated as an intentional operation (e.g., on-save, manual apply, or when the editor is known to be clean), to avoid altering a user's active editing context.

4. **Observability records semantic history; it is not a sync mechanism.**
   - Telemetry captures the semantic meaning of changes (patch summaries, sync sessions, conflict classifications) to explain behavior.
   - Cross-device state sharing remains solely a CRDT concern.

### Rationale

- **Editor respect:** Avoids rewriting files "under the user's feet".
- **Merge stability:** UUID-addressed patches reduce dependence on fragile text diffs and ordering.
- **Local-first consistency:** Each device can remain fully functional offline; sync is incremental.
- **Debuggability:** Observability bridges the gap between CRDT operational history and human-meaningful change history.

### Alternatives Considered

1. **Sync the DSL files directly (file-level replication):**
   - Rejected: turns sync into text-merge conflict management and defeats projection architecture.

2. **Always project on every CRDT change (continuous projection):**
   - Rejected: causes unsolicited file rewrites and increases editor friction.

3. **Use observability events as the replication mechanism (semantic event sourcing):**
   - Rejected: duplicates CRDT coordination with another ordering/deduplication system.

### Trade-offs

**Pros:**

- Stable merges (domain patches over UUIDs)
- Predictable editor experience (projection gating)
- Easier sync debugging (semantic telemetry)
- Keeps sync concerns in CRDT layer

**Cons:**

- Requires defining a patch vocabulary (domain operations)
- Requires tracking a "base" view for clean patch derivation from saved text
- Some remote updates will not be visible until the next intentional apply

### Specification Implications (High Level)

- Sync spec should explicitly describe *semantic patching* and *projection gating* as core strategies for multi-device stability.
- Observability spec should include events that explain patch derivation/application and sync sessions, while remaining non-authoritative.

## Decision 14: Archiving Actions

In order to support the archival of plans (actions) and their planned acts, we are going to implement a simple mechanism for archiving actions.

The core mechanism is described in [the process specification](../specifications/process.md) but the key points are:

- we have <charter>.archive.actions files that live alongside the main action plan files
- when an action is archived, it is moved from the main action plan file to the archive
- archived actions are read-only and cannot be modified
- archived actions can be unarchived back to the main action plan file
- the CLI will support commands for archiving and unarchiving actions
- the LSP server will support commands for archiving and unarchiving actions automatically as a part of the generation workflow

this is separate from the logging mechanism which simply logs what happened, instead, we are focused here on what the final state of the action and its planned acts are for the sake of continued analysis

open questions are whether or not we should allow the export of data to other formats or even supporting a retention period mechanism where stuff gets automatically removed from the archive after a certain period of time to ensure the archive doesnt grow indefinitely but these are things we can explore later

For now, this is another piece of functionality that will be something a user can turn on or off depending on preference but i think this will be important for making it so people dont need to manage the movement of closed actions manually

## Decision 13: Splitting the CLI from Core

The core functionality of the platform has been growing for awhile and with the latest additions to the LSP we are going to split the clearhead cli from the core platform functionality.

This will enable the two to grow independently and is already yielding benefits around readability and proper boundary definition.

Implementors are free to either integrate with the cli or to build their own tools on top of the core platform functionality as a core library, or even at a data level if the intergration needs to be really loose.

## Decision 12: Reworking the Ontology and CLI

> **Partially superseded by Decisions 36 and 38.** Core still owns the domain
> model and pure representation mappings, but SPARQL evaluation is an optional
> CLI capability, filesystem/configuration delivery lives in
> `clearhead-workspace-fs`, and the LSP is a standalone host.

After allot of pondering, im very happy to say the v4 of the ontology is prepared and ready to go.

I realized that CCO offers the mass majority of what we need for the entire thing to work and I really like the idea of our core entities:

- Objectives (akin to projects in other frameworks)
- Plans (the templates for what we call actions)
- Planned Act (the execution of a plan, what we call action processes)
  - Every plan has atleast one planned act, but recurring plans can have many planned acts

we have everything we need to represent the domain, now to make it cleaner, we are going to make some changes to the CLI and the way we represent things in the data structures to better align with the ontology.

In this way, we arent using the ontology generatively we are just going to make it so that the ontology is driving the design of the CLI

The parser will still be the same as those are about the syntax that we use to represent the data

Core will cover:

- Core structures that represent the domain objects
- Conversions to and from the various formats
  - DSL
  - TTL
  - Table
  - JSON
- CRDT syncing and merging
- Formatting and Linting Logic
- SPARQL querying

Leaving the CLI to cover:

- Command Line Parsing
- Layered Configuration Management
- File System Interactions
- Network Calls
- LSP Server implementation (this is the part with the runtime)

## Decision 11: Oxigraph as Query Layer

After doing allot of research on the various options for a query engine, I have decided to give [Oxigraph](https://github.com/oxigraph/oxigraph?tab=readme-ov-file) a try as the core query engine for the platform.

This is for a few reasons:

- As we can see from the [Ontology](../ontology/README.md) we have put in allot of work to make sure we have strong ontological underpinnings from the BFO/CCO alignment so having a strong RDF query engine is important to make sure we can leverage SPARQL queries to do reasoning over the data.
- Oxigraph is written in Rust which makes it a great fit for our existing Rust codebase especially since it tries to be a fully compliant SPARQL 1.1 engine.
- It has support for persistent storage which means we can use it as a cache layer for the data we have.

Although, its important to note what this is NOT:

The oxigraph will NOT be the persistence layer, this and syncing will still be handled by the automerge CRDT document with the intermediate representation still serving as the hub for moving data between the various formats.

The DSL is still going to be the primary human interface we are NOT replacing the actions file format with RDF.

What this DOES do however is supercharge our ability to do complex queries over the data and to do reasoning over the data in a way that is performant and scalable.

This is amazing for:

- Linting: Through SHACL shapes and ontology reasoning we can do much more complex linting of the data
- Reporting: we can now do complex queries over the data and even over time
- Integration: with the ontology entities being first-class citizens rather than just being implicit in the data structures we can now more easily integrate with other systems that also use RDF and ontologies.

### Changes

We want to go over what breaking changes this will entail:

- Removing the sql queries. we dont want to maintain multiple query engines so we will be removing the existing sql queries and replacing them with SPARQL queries and oxigraph as the query engine.
- Alignment between Structs and Ontology Domain Objects. Now, this is where we are ALIGNING the structs more closely with the ontology domain objects so that we can have a lossless mapping between the two. This means that we will need to make sure that the structs are designed in a way that they can be easily converted to and from data that conforms to our ontology and this will be REPRESENTED in the structs themselves, which makes the introduction to oxigraph much more seamless.

### Sync Implications

By keeping all data (plans AND processes) in the CRDT, we mainain a single sync mechanism.  Oxigraph is rebuilt locally from the CRDT/IR, so we don't need to solve RDF sync. This eliminates events.db as a separate store

- ActionProcesses now live in the CRDT alongisde ActionPlans. Flow:
- CRDT → IR → Oxigraph (query cache)
- CRDT → IR → DSL (human interface)

  Sync happens at CRDT layer only

## Decision 10: Expanding Reference Styles

In order to make the reference styles more flexible we are going to expand the existing reference styles to include some new ones:

- Short UUID: The first 8 characters of the UUID can be used as a short "good enough" reference for actions, good for when we want to be sure but ALSO keep the id short enough to be human friendly.
- Alias: We want to add syntax to define shorthands for actions so that we can have things like "get project documentation done" to "documentation" this way, the alias will still be the same and easier to read *even if we change the name or description*
- Defining sequential action plans: to make it easier to have multiple actions that are inherently sequential, we will support a syntax for designating a set of actions as being sequentially dependent on one another. this will make it easier to have things like "step 1", "step 2", "step 3" without needing to have complex dependencies defined.

By default, we want to still assume that actions are independent unless otherwise specified but this will make it easier to have more complex workflows defined in the action plan DSL and where we want to simply use the order to denote dependencies rather than needing to have complex dependency graphs defined.

## Decision 9: Action Plan Hierarchies

Another hierarchy we have specced out in the file format but have yet to represent in the data is the idea that one action plan can have child action plans.

we will need some sort of syntax to represent this so that we can have two subprojects with the name "cli" that are different things.

this will make some things easier like having a project for "work" and a project for "personal" and being able to have actions that are scoped to those projects.

This means we need a way to denote child projects within the file format as well as the data structures because as we have noted its important that we actually have a *lossless* representation of the file format in the data structures so that we can roundtrip without losing information.

## Decision 8 Tag Hierarchies

One feature i want to support is the idea of tag subtypes. the idea being that some contexts are of a precise type of another context.

These can be defined within a single config option in the core config file and will only be a list of values, with the ability to put certain tags under others.

This allows one to make one tag implicitly include other tags. for example: Grocery store is a subtype of driving so if I tag something as grocery store it will also be tagged as driving.

neovim is a subset of terminal so if I tag something as neovim it will also be tagged as terminal which itself will be a subset of computer so tagging something as neovim will also tag it as computer

## Decision 7: Decreasing Formatter Responsibility

After reflecting on the role of the formatter in the overall architecture, I have decided to reduce its responsibilities significantly.

In particular, a core design philosphy is that we dont really care about whitespace in the action plan dsl.

To this end, we are removing much of the responsibility of formatting, moving to topiary within the tree sitter parser, and making it so that the cli just runs topiary through the formatter rather than trying to do its own thing.

this will primarily be used on "on save" actions in the LSP server to ensure that the document is in a normalized state but we wont be worrying about things like indentation levels or other whitespace issues.

the "indent" queries in the treesitter parser will be used to ensure that children are indented properly but beyond that we wont be worrying about it.

this makes it so that formatting is primarily handled by the parser, while the cli owns linting which happens AFTER parsing .

## Decision 6: Relaxed Parser, Strict Linter

In tree-sitter, it is less reliable and more brittle to do error reporting from the tree itself.

Instead, we want to have a relatively relaxed parser that can parse most things into a tree structure, and then have the linter be the place where we do the strict checking of the document to ensure that it is valid.

this was brought to my attention when i realized that we were getting invalid trees from small issues like tags with no content and instead of making people figure out why the tree isnt valid i would rather say thats a valid tree but you have a linter error that says "tags must have content" or something like that.

This goes along with modern tools like typescript where the parser is very relaxed and the typechecker is where the strictness comes in.

## Decision 5: User-Level Storage Only (Superceded by 20)

After working through the architecture problems for a few weeks ive decided that the best path forward is to focus on keeping actions in the user-stored directories and to forget about doing the file-search for other projects that just so happen to have action plans in them.

This is because the complexity of doing this is high including:

- Recursively searching directories can be really bad for performance
- It becomes strange to know when we want "everything" and when we want just the user-level stuff
- Syncing and conflicts become a nightmare when you have multiple projects with different action plans
- we dont want to lock projects into having to have action plans if they dont want them

This, along with our core usecase of individual intentions keeps our vision clean, and more able to actually implement the core features that we want to implement to make the *individual* experience great rather than trying to be everything to everyone.

## Decision 4: Recurrence Instances

To avoid the problem of needing to check the instances for an action we are only going to track the most upcoming few instances of a recurring action maybe like 3 months but we can configure this but i dont want this to be something where we are constantly scanning the list whenever an action is changed to ensure that the structure is still there right for the rrule so if someone changes shit we just work through that rather than doing some stupid bullshit

## Decision 3: Discipline Around the Linter

After reviewing the existing implementation, i realized that we need to be really carefuly and disciplined about what the linter checks and what it cant check and how to works in the larger system.

while the linter is wonderful for helping with immediate diagnostics, there is a fine line between helpful and annoying.

In particular, we want it to be configurable and especially where we are providing diagnostics rather than error reporting we want to make that clear so here we have:

- Errors: Literally invalid syntax that prevents parsing
  - this is where the actual parser errors and tips around them go
- Warnings: Valid trees, but there is something wrong with the document that will block lots of functionality
  - best exampled is the UUID missing from an action. Technically valid, but will block syncing and other features
- Info: Process improvements
  - We cover the process in the process specification but its important to remember things like making sure an action has a completed date when its closed or that an open action has a due date before today that is a process issue rather than a syntax issue

  The fact this matches the LSP diagnostic levels is intentional so that we can leverage the LSP features fully and so that we can have a consistent experience across editors.

By contrast, the formatter tries to go with a more gofmt approach of just fixing everything it can including:

- adding whitespace for children
- putting properties in a specific order
- normalizing line endings

Again, the lsp leverages this to provide "on save" formatting that makes sure everything is in the right place but is mediated through the server rather than asking each editor to do its own thing.

These tools make the processing and working with the DSL, even with the below CRDT changes possible as the tooling will ensure synced documents are of valid state

## Decision 2: CRDT is New Source of Truth (superceeded by 19)

As i have grappled with several architectures i realize that the primary way that we move forward is by leveraging the CRDT data structures as the shared source of truth for the application state.

This changes things significantly because the filetype is now a projected view FROM the CRDT and is not the primary source of truth anymore.

However, the DSL remains a core view and i want to make sure the work is put in to make the act of updating the state of the automerge document from a text editor is as seamless as possible.

We will do this by leveraging the LSP as the intermediary that has things like "on save" actions that will actually be able to do the heavy lifting of getting the CRDT document, comparing current state to the text editor state, and then applying the necessary changes to the CRDT document.

This is going to leverage the linter and formatter so nothing is going to really change but the order is going to be done a bit differently.

Now, we are still going to leverage events for our historical analysis but the database will also likely be more of something that is used to track what has been done rather than actually used to persist present state and work through the issues around that.

This will still require the sqlite for local state on the recurrance level, and the CRDT document will be the source of truth for the action plan as a whole.

With this, automerge repo, and the LSP server we will have the vision of having something that can be edited from a normal text editor as redily as it is handled in the webapp or mobile app.

This also makes the cli more impactful as now our CRUD operations will be directly manipulating the CRDT document rather than trying to parse and reserialize the text file.

but what DOESNT change is that the struct is the hub that moves data from one format to another. For example, both the events.db AND the reader DB will still go from the cmdb doc -> struct -> sqlite rather than trying to pull the data from the text file directly.

In this way, we arent changing the overall architecture but rather changing the source of truth and how we interact with it.

### Semantic Event Logging

One of the other approaches that i was working on was a small event sourcing piece that created semantic events for the domain language that made it easier to make the current state.

However, with the CRDT as the source of truth, this becomes less necessary as the CRDT document itself is the source of truth and we can always derive events from it if needed.

By contrast, the events db is more for analytics, aggregating data on the same computer, while also being used to aggregate the data acrossed multiple devices via duckdb in any one of the nodes so that we are able to also ask questions about these actions acrossed multiple dimmensions

what this DB DOES own however is the recurrence problem and tracking atleast the most upcoming recurring action instance so that when we edit the template file in the DSL we will keep it closed while still noting that in our events db we have the upcoming instance that is open and have closed/cancelled an instance

## ... When the sync server is running

to simplify the architecture, this is true for the sync server, which will only watch the structure of the work, and update the files as needed, but for users that dont want to use the sync server, they should be able to edit the structure such that they can work through the introductions

so while CRDT WILL own the sync story, it will not own the local edit story, or more precisely, will not be NECESSARY for functioning of the core workspace model so that users can still edit the files

## Decision 1: Loosly couple the ontology and move forward

Instead of relying on generation as before, we are instead using the ontology like any other piece where the cli will leverage it by translating the work into data and then running the validation shapes.

We will NOT be generating code from the ontology directly, but rather using it as a source of truth for semantic validation and reasoning.

In addition, we have been doing a deeper focus on aligning around the CLI and making the editor extensions a first-class citizen

**Version:** 1.0 **Authors:** Clearhead Platform Team
