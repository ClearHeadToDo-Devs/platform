---
id: 01a2c415-ccdd-7bc3-9e11-f4020b511c62
alias: base
parent: someday
state: New
description: Define what ClearHead promises people will not break, starting with the file format, and how we will know it is ready to promise
---

# Base

What we will call "base" and promise to people. In Darrion's words, that is "a strong core, a core workflow, core set of tools, configuration, and the functionality that we will call 'base'", and it "is not close for now".

A promise here is permanent: after 1.0 there is no 2.0, and a break is a new project (Accrete, don't break). Until then we redesign freely.

## The file format goes first

Base makes promises that carry different risks, so they need not arrive together:

- **Files:** if the format breaks, someone's own data stops working. This is the promise people need first, and the data should outlive the tools.
- **Tools, configuration and workflow:** if a command or setting changes, people adjust and their data is unharmed.

So the file format reaches 1.0 on its own, while the rest of base keeps moving. The specification already has its own version.

**The risk:** a format is proven only by the tools and workflow that use it, so freezing it early could make a mistake permanent. It has to pass a test first.

## Open questions

- What shows the format is ready? One candidate: a few months of real use with no breaking format change.
- Which files does the promise cover: `.actions`, charters, objectives, sidecars, the workspace layout, configuration?
- What is in base beyond the files, and what stays an extension?

## Promotion trigger

Promote when someone other than us wants to keep their work in ClearHead, or when the format has gone a few months of real use without a breaking change.

## First actions on promotion

1. list every breaking format change so far, from the specification's changelog, to see whether the format has settled
2. decide which files the first promise covers and record it in `DECISIONS.md`
3. write the compatibility promise into the specification
