---
name: clearhead
description: Clearhead workspace navigation and task management. Use when working with `.actions` files, `.clearhead/` directories, `next.actions` files, charter or objective files, the `clearhead` CLI, or when asked about project status, next steps, todos, or any work items. Clearhead is a plaintext-first project management system built around actions (.actions DSL), charters (.md), plans (.ics vdir), and objectives (.md).
---
# ClearHead Skill

One of the exciting parts of the clearhead platform is that we try to make things easy to capture and update, whether through CLI commands, the LSP, or raw edits to the files.

However, some ways are better than others, so the order of preference is:

1. CLI commands
2. LSP hooks
3. Hand edits to files

That is to say, while we prefer things higher on the list, lower items are valid too.

The platform lives at `~/Products/platform` (chezmoi clones it there); paths below assume that.

## CLI commands

The `clearhead` CLI should be on PATH. If it isn't (some sandboxes), say so, and fall back to a hand edit followed by a check (see below).

Start with `clearhead orient`: one bounded snapshot of active charters, the unscheduled queue, blockers and recent completions. `clearhead read charters` and `clearhead read actions` list the full structure, and `clearhead --help` lists every command.

The verbs you'll use most, all of which escape, stamp ids and keep the sidecars right for you:

- `clearhead add action "<name>" --alias <alias> --description "<why and what done means>" -p <1-9>`
- `clearhead update action <alias> --state in-progress` (or `--description`, `--priority`, ...)
- `clearhead complete action <alias>`, `clearhead cancel action <alias>`
  close one action in place and leave its children open (the command reports them). `--cascade` closes the target and every open descendant; members already closed keep their state and date.
- `clearhead reopen action <alias>` reopens one closed action; `--cascade` reopens its closed members too.
- Closing never moves a line. Archiving is storage, done in bulk at the end of a charter's work: `clearhead archive actions` moves every fully closed root tree to `.completed.actions`, and `archive action <alias>` moves one. `unarchive action <alias>` moves a whole root tree back with states and dates kept; add `--reopen` to reopen its root, and `--reopen --cascade` for the whole tree.
- `clearhead jot <id|alias> "<finding>"` for a note on any charter, action or Habit; `clearhead jot charter <name> "…"` also matches a charter's title; `clearhead show notes <id>` reads them back
- `clearhead query named <query>` for saved queries, such as `for-human`

### Keep actions readable

A description says what to do, in a sentence or two of why and what done means. When that changes, rewrite it; never add to
the end of it.

**The date test: if you are writing a date into a description, it is a note.** So is a commit, a run id, or "found",
"done" or "Darrion said". Jot it instead: `clearhead jot <alias> "…"` stamps the time and the writer for you. This holds
when you create an action too: describe the work, then jot where it came from.

| You have | It goes in |
| --- | --- |
| what to do, why, what done means | the description, rewritten to stay true |
| what happened, what you found or tried, who said it | a note on that action, one distilled line each |
| something about the whole charter | a note on the charter |
| a choice that outlives the work | `DECISIONS.md`, linked from the action |
| a brief, or many steps | a subcharter (see Right-size the work) |

If a description you pick up already holds history, move it to notes (`jot --at <date>` keeps its time) and leave the
next step. A start or deadline is not history: use the action's own date fields. Sign agent notes with `--by agent:<role>`
or `CLEARHEAD_NAME`.

(2026-11-11, Darrion: "these actions are unreadable ... you're basically using this as a full export". 2026-12-23: the
principle alone hadn't worked, with a date in 170 of the 268 descriptions created since. The date test is Darrion's.)

### Right-size the work

Whether something is an action or a charter depends, but long prose is the smell. The rule is in [Where knowledge lives](../../../docs/CONTRIBUTING.md#where-knowledge-lives); what it asks of an agent:

- **Check the size before you start, and say so.** When you pick up an action that needs a brief, or you find yourself noting a lot of context and substeps on it, tell the human "this action is really a subcharter; promote it?" before doing the work. The other way round too: "this charter is really a few actions under its parent." The human decides.
- **Promote by hand for now:** `clearhead add charter "<title>" --alias <alias> --parent <charter>`, put the brief in the new charter's document, `clearhead add action` each step into it, then cancel the original action with a note naming the new charter.
- **A note is a snippet.** If a note runs past a paragraph, it is a brief or a decision in the wrong place: a brief goes to a subcharter's document, a decision to `DECISIONS.md`.

(2026-11-25, Darrion: "if it requires some long prose like a brief, or you are finding yourself needing to note allot of context and substeps, thats a strong smell that we are in need of a new subcharter".)

### Write an action for someone who sees only its repository

An assigned agent gets one repository and the action's brief: the action, what is open under it, their notes, and the
charter's document. It can't read the other repositories, and may not have the specification. So whoever writes the
action, with everything in view:

- **makes the cross-repository choice**, and writes the action to match it;
- **quotes what the agent needs** (the spec's rule, the other side's interface) in the description or a note, with where
  it comes from. A link alone is no use to it;
- **asks only for what that repository can do.** "A fixture shared with the plugin", asked of Core alone, got a private
  file format in Core.

(2027-01-02, Darrion: "they should get the information that need as context rather than just having the whole spec repo
pushed in on every sandbox".)

### Work that takes several commits, across repositories

Write it as one sequential action (`--sequential`, `~`) in the workspace that holds them, with a child for each commit,
in order. Each child names its repository as a context (`-c clearhead-core`), or `-c human` for what only a person does:
a decision, a release. `assign next <urn>` then says which step is next and where, `<leader>d` on the parent starts it,
and keeping its commit starts the one after. Each step's brief carries the notes and the `Intent:` commits of those before
it, so put what you decided in a note on that step, and name the step in the commit.

## LSP

We also have an LSP server. It's primarily intended for humans, but where the neovim MCP server is available you can use it too, and it does the plumbing for you when you edit the various item types.

## Hand-Edits

We don't disallow editing the files by hand; that's a core benefit. But it means more fiddling, because you become responsible for the data model: the sidecar data, and things like the UUID that the CLI and LSP add automatically. Work smarter, not harder.

### Risks of Hand Edits

We have a strong process for what should happen when actions are created, updated or closed, and it's built into the other tools. When you hand edit, the data model can drift.

Two traps in the `.actions` format:

- **One syntax error quarantines the whole file.** Every action in it disappears from reads and queries until it's fixed, not just the broken line. Common causes: a description missing its closing `$`, or an unescaped `:` in a name (write `\:`).
- **So after any hand edit, run `clearhead doctor`** and read its report. It exits non-zero on warnings as well as violations, so check for `0 violation(s)` rather than its exit code.

## Specifications

For questions on the workspace, file formats and the data model, review the specs in `~/Products/platform/specifications` (published at clearhead.dev).

## The views

We use views to surface our work through both the CLI and the nvim plugin. `unscheduled` and `weekly` are the ones to start from:

`clearhead query index unscheduled`

This gives you your NEXT ACTIONS: if nothing else, you can look and start running the work in order of priority.

### The workflow

Unless told otherwise, use the views to answer "what should I be doing next?"

Then the workflow:

1. check the view
2. pick an action to focus on
3. implement changes
4. update the actions/charters (using the CLI!)
5. commit changes (if in a git repo)
6. push changes, when you have credentials (a sandboxed run has none: it commits and never pushes; see `~/Products/platform/docs/overnight-runbook.md`)
7. go back to the beginning!

This is our tight loop, where we stay self-sufficient without needing to review the list all day. In an ideal world, the entire workflow happens through the CLI.

Note how the loop continues: as you complete actions, the view may reveal NEW actions or shifts in priority, so re-run it every time you complete an action or charter rather than working through the whole list at once.
