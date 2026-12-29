---
id: 01a0daa5-62ad-7222-9bf4-96305a327fd8
alias: someday
state: New
description: Parked bets — future-facing charters with real vision behind them but no near-term commitment; each names the trigger that would promote it
---

# Someday

This folder holds charters that are **bets, not commitments**. Each one came out of a real design conversation and deserves to be remembered precisely — but starting it now would compete with work that is tangible today. Parking them here keeps the vision written down without letting it masquerade as a backlog.

## Semantics

- A someday charter is a **plain charter file** in this folder, `someday/<alias>.md`, with `parent: someday` in its frontmatter. It needs no folder of its own.
- It **may hold actions**, in `someday/<alias>.actions`, when there is something concrete to keep. The charter stays `New`, so they are not up for engagement until it is promoted. Otherwise a "first actions on promotion" section in the charter is enough.
- Each charter names its **promotion trigger** — the observable condition under which the bet should convert to active work. Triggers make the review cheap: scan the folder, check the triggers, promote or leave.
- Promotion = move the charter's files up to `.clearhead/charters/` and write its first actions. History stays in git.

## Current bets

- [[graph-federation]] — the load-bearing bet: cross-application queries through the shared graph, proven by an importer over real data before any second app exists.
- [[review-analytics]] — a review surface over the data the platform already accumulates and nothing reads.
- [[mobile-capture]] — inbound capture from the phone without abandoning local-first.
- [[explainable-reasoning]] — a real reasoner, gated on evidence, with derivation transparency as a hard requirement.
- [[semantic-token-augmentation]] — LSP semantic tokens that augment tree-sitter with computed meaning (overdue, dangling, blocked), projecting the linter's analysis into ambient colour instead of re-emitting syntax.
- [[algebra-of-intention]] — semantic motions for intention: composable operations over the ontology, with laws as property tests; promoted when [[caldav]] closes.
- [[application-ontology]] — a semantic layer for workspace-scoped operational facts and interface-facing projections, kept out of the core ontology until repetition proves the abstraction.
- [[base]] — what we promise people will not break, with the file format reaching 1.0 before the tools.
