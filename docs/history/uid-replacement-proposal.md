---
title: Calendar UID replacements and splits
description: What sync should treat as a replaced or split event, and what linking one does. Decided 2026-12-15 as Decision 73.
---

# Calendar UID replacements and splits

**Outcome (2026-12-15).** Neither A nor B: sync follows RFC 5545, so a new UID is a new event, and the hold and link are withdrawn ([Decision 73](../DECISIONS.md#decision-73-a-new-uid-is-a-new-event)). Question 2 falls away with the link.

**What it is.** Some phone clients give an event a new UID when you edit it. On 2026-10-16, Google Calendar through DAVx5 did it twice:

- **"Does not repeat"** deleted the series and wrote a single event with a new UID at the current occurrence.
- **"This and following"** added `UNTIL` to the original series and wrote the rest as a new recurring event with a new UID, no `RELATED-TO`.

**Where it stands.** You decided on 2026-10-25 (platform Decision 57 amendments, `process.md` Kind changes and identity):

- a link that keeps native identity is only ever confirmed by you, never matched automatically;
- ambiguous cases wait and are asked about again;
- a suspected replacement with no candidate is held, not taken in as new;
- doctor lists what is held, and `--fix` runs the same link.

**What sync does today** (scratch run, 2026-12-15, clearhead-core 45c84bb):

| Phone action | Result |
| --- | --- |
| "Does not repeat" | Sync re-creates the deleted series on the calendar (undoing the phone) **and** takes the single event in as a new one-off "Weekly review". One duplicate, and the intent is lost. |
| "This and following" | The continuation becomes a second, unrelated Habit. The original's `UNTIL` is pulled, except right after the series is first pushed, when it conflicts (a separate bug, =first-push-bases in clearhead-core). |

**What is left.** Two choices the decisions don't make:

1. **When is a new event a suspected replacement** rather than a new event to take in (Decision 64)?
2. **What does confirming a link do** in each case? For "does not repeat" it could be the recurring → one-off kind change you already have (the Habit ends and its newest open occurrence becomes the one-off, now under the new UID). For a split it is open: one Habit that moves to the new UID, or a new Habit that continues the old one.

## Question 1: what makes an event a suspected replacement?

| Option | What it means | Cost |
| --- | --- | --- |
| **A. Same-sync coincidence** | Hold a new event only when, in the same sync and the same calendar, an event ClearHead already tracks was deleted or cut short (gained `UNTIL`/`COUNT`). The deleted or cut series are its candidates. Otherwise take it in as today. | Structural, not similarity. Misses a replacement that lands across two syncs, and holds a genuinely new event made in the same sync window as an unrelated deletion. |
| **B. Hold every new event** | Every untracked event waits for you to link it or take it in as new. | Nothing is ever duplicated, but every event made on the phone needs a step before it reaches ClearHead. Reverses Decision 64's automatic adoption. |
| **C. Never suspect; repair after** | Take every event in as today; doctor flags likely pairs (same name, same calendar) and offers the link. | Simplest sync. Duplicates exist until you act, and "likely pairs" is the similarity matching Decision 57 ruled out as proof, here used only as a hint. |
