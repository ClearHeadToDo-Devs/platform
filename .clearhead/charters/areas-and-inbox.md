---
id: 01a24a31-bafd-7b10-a057-e43e912241ac
alias: areas-and-inbox
parent: platform
objectives: [capture-workflow]
state: New
---
# Areas Are Objectives; the Inbox Belongs to the Workspace

A draft from a conversation between Darrion and the philosopher on 2026-12-06,
for review. Nothing here is decided.

## Problem

Sitting down, it is hard to know what deserves the next hour, and the weekly
review keeps lapsing. Four things in the model feed that:

- **Charters do two jobs.** Some are projects with an end (`Beta readiness`,
  `Merge .actions files`); others are areas that never end (`neovim`,
  `Desktop`, and every workspace's root charter). On devbox on 2026-12-06, 38
  charters were `Active` and about half work as areas (sorted by title, not by
  reading each). So `Active` means "alive", not "in play", and cannot answer
  "what now?".
- **Areas have no home.** DECISIONS.md: areas of focus "may become their own
  document type; that is undecided."
- **Capture and commitment look the same.** 216 of about 290 open actions on
  devbox sit in root `charters/next.actions` files: most of the work, with no
  home, each looking like a commitment.
- **Two roots say the same thing.** The root charter and the root objective both
  say what the workspace is for.

## Proposal

1. **Charters are projects**: a beginning, a middle and an end.
2. **Objectives can hold actions and habits directly.** An area (health, a
   product) is an objective, and its loose work lives under it. Charters still
   name the objectives they serve in `objectives:`. A charter never contains an
   objective, so no cycle can cross the two kinds.
3. **The inbox is a third kind, owned by the workspace**: `inbox.md` and
   `inbox.actions` at the workspace root. `inbox.md` has an id like any
   document and a default `# Inbox` header; each thought below it is one `##`
   section (a large one uses `###` inside). `inbox.actions` holds actions
   without a home yet. Both are captured, not committed. Three kinds, each with
   its own meaning: charters end, objectives last, the inbox empties.
4. **One placement rule:** a README is the parent of the other files in its
   folder; a folder without a README has no parent node. The tops of
   `charters/` and `objectives/` have none, so their files are siblings, and
   the root charter and root objective go away. Two trees stay, so the folder
   still tells the kind without reading frontmatter, and plans and the archive
   are untouched.
5. Then **`Active` means in play**, and a small limit (about three) can be read
   off the workspace.

## The inbox in the process

- Capture lands there when you don't know what a thing belongs to; when you
  do, `clearhead jot` it onto that home instead.
- Clarify and Organize move each action to an objective or a charter, or delete
  it. Each thought leaves too: it becomes whatever it turns out to be (a jot,
  actions, a charter, an objective), or is deleted. The inbox empties. Agents
  may file (a wrong placement is cheap and visible); making a charter `Active`
  stays the human's call.
- It is absent from the agenda; `orient` shows its action and thought counts,
  so a filling inbox is visible.
- It holds no Habits: a Habit is a commitment.
- It never breaks up; it empties. A cluster forming in it is a charter or an
  objective waiting to be named.

## This reverses root-next-default

[root-next-default](./root-next-default.md) (2026-09-26) rejected a distinct
inbox: "in real use the inbox was simply the top-level list, so the extra file
was ceremony." The observation still holds (216 of 290 above). This charter
reads it the other way: a top-level list holding most of the work, without
homes, is the bramble a review cannot get through. Review has to choose.

## The practice it serves (not platform work)

- Planning and doing are different modes: one central planning session, and a
  doing session per action in play.
- Stopping is the hinge: before leaving, `clearhead jot` the next move;
  resuming starts by reading it.
- The weekly review asks of the few in play: done, stuck, still right, swap?
  And it places some inbox items.

## In the graph

Today every action is `app:partOf` exactly one thing, a charter or its parent
action (`ontology.md` rule 5; `sh:minCount 1`, `sh:class app:Charter` in
`schemas/app.shapes.ttl`). That invariant stays: the inbox is a node, not an
absence.

- `inbox.md` is an `app:Inbox`, `urn:uuid:<id>` from its frontmatter.
- A top-level action is `app:partOf` its charter, objective or inbox; the
  shape's class widens to those three. Query the inbox by what it is
  (`?a app:partOf ?i . ?i a app:Inbox`), never by a missing triple.
- `app:Inbox` needs a CCO mapping like every `app:` term.

## One home, three kinds

Charters are the only home in code today. Plans are a charter-scoped vdir
(`plans/<charter-scope>/`), Habits live in `<charter>.habits.actions`, notes
in the charter's sidecar, and archiving moves a charter's files. Letting
objectives and the inbox hold work touches each of these. The calendar is the
largest: on 2026-12-06 "charter" appears 160 times in
`workspace/calendar/reconcile.rs`, 46 in `plans.rs` and 87 in the CLI's
`filesystem/calendar.rs` (mentions, not a size of change).

So name the shared mechanism once: a **home**, anything that holds actions
(charter, objective, inbox). Plans, Habits, sidecars and notes key on the home;
the kinds differ in meaning, not in mechanics. Where a kind differs (the inbox
holds no Habits, only charters archive), that is a rule on the kind, not a
second code path.

## Cost and sequence

- "root charter" appears 152 times in 33 code and test files in clearhead-core
  (2026-12-06), and five agent instruction files name `next.actions`. Agents can
  file the existing root actions.
- First, with no change in behaviour: generalize charter scope to home scope.
- Step 2 then stands alone: let objectives hold actions and habits, then live
  with one real area for a few weeks.
- Steps 3 and 4 come after, if the root charter has started to feel empty.

## Open

- The inbox files' place (the data root, beside `charters/`?).
- Whether an inbox action may carry an `@` block, so the inbox needs a plans
  collection, or scheduling counts as filing.
- `app:Inbox`'s CCO mapping.
- Where "what the workspace is for" goes once the root objective does: the
  repository README, or nowhere?
- How alias scoping and plan slugs route without a root charter.
- What `orient` shows: the inbox count, the list in play.
