---
id: 01a26ece-ee45-7240-9482-ed5e7fbc584f
alias: caldav
state: Active
description: Workspace actions and Habit occurrences on the phone's calendar, editable on either side, synced unattended
predecessors:
  - urn:uuid:01a2111f-fdb3-7daf-bce4-c27585430e4c
---
# CalDAV sync

Calendar sync is its own feature, related to Habits and waiting on them (its predecessor is `implement-habits`): the calendar has to carry Habit occurrences before sync can feel finished. Darrion, 2026-12-13.

## Done when

1. The home workspace's planned actions and Habit occurrences appear on the phone's calendar. Darrion, 2026-12-19: only the home workspace for now, since no project has dated work yet; syncing other workspaces is `=workspace-calendars`, needed once ClearHead is used at work.
2. An edit on either side (moving or retitling an event on the phone, editing the action) lands on the other at the next sync, with no hand steps.
3. Sync runs unattended, and when it cannot decide (a conflict), `doctor` says so with the command that resolves it.

"First-class" is clause 3: sync stops needing thought, and speaks up when it needs you.

Clause 3 also needs clearhead-core `=cookbook-unattended-sync`. It stays there because it waits on personal-os `=services-up`, and doctor cannot resolve a predecessor across workspaces, so platform's pre-commit hook would refuse it here.
