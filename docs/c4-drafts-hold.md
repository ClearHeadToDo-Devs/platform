# c4-one-structure: two drafts await Darrion's review

Action `=c4-one-structure` (Decision 63: agents draft, Darrion reviews). Nothing is landed; both drafts are on
`origin` branches off `main` and both pass the checks below.

| | `c4-one-structure-steward` (4a14e56) | `c4-one-structure` (d9b1fc6) |
| --- | --- | --- |
| Elements / components | 36 / 20 | 43 / 27 |
| Views | 01 context, 02 containers, 03 Cli, 04 LanguageServer, 05 Core, 06 Neovim | same shape, 03 to 06 named `...Components` |
| Core components | workspace, domain, reference, rdf, actions adapter, calendar, contracts (the brief's list) | grouped by Clean Architecture layer; `core.dsl` kept |
| CLI filesystem | one box | four boxes |
| Commit body | boxes added, merged and not drawn; arrows dropped and added | boxes added and not drawn; arrows dropped |

Checks, both drafts: Structurizr export succeeds (`c4-export`); each container has at most one component view;
every component has a source link, and every path resolves at `main` of its repo. The c4.nvim smoke test
indexes the model (counts above are from the export; I did not confirm the smoke test read the branch).
`structurizr/unmodelled` lists only `habit_fields.rs` and `habit_occurrences.rs`, which the first draft's commit says sit inside the
calendar boxes; I did not check the steward draft against them.

## The choice

⏸ Decision: land the steward draft (fewer, module-level boxes; the brief's Core list), the other (finer boxes), or
the steward draft plus the CLI filesystem split?

Steward draft is my lean, but you decide first. Its cost: one box hides the CLI's mount, durability and calendar
adapters, which are text in its detail.
