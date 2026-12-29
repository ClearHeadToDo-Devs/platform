---
id: 01a26dc7-a78f-767a-9c95-f86a38256f47
alias: algebra-of-intention
parent: someday
state: New
description: Semantic motions for intention management, a small set of composable operations over the ontology with laws checked by property tests
---
# Algebra of intention

> How can we develop a computational instrument that supports the emergence,
> articulation, transformation and realization of intentions, while preserving
> the human capacity to develop understanding through those activities?

This came out of a design conversation with the philosopher persona.

i think it was fruitful, we discussed the very nature of clearhead and what we are trying to achieve here and there is something there.

"vim for intention" or, put more precisely, developing semantic motions for intention management using the ontological entities we developed.

this is how we go from accumulating features to actually working up a coherent system of thought and practice.

and while the question of how will likely come in the form of SPARQL queries, there is something there, an ontology for operations on the entities we have defined.

this is "an algebra of intention" in the same way that we can define semantic motions for text, we want to define sematic motions for intention management.

## implications

the result will be twofold:

- a set of composable operations that will allow separate tools to work with a relatively small amount of shared semantics, and allows them to be combined in a coherent way.
- property tests that will allow these operations to grow while ensuring the system conforms to the constraints outlined by the motions themselves.

## why?

this is the real part that got us to this point, we realized that the act of planning is just as much about the subgective experience of working through a problem, composing it into bigger and smaller parts while being able to view and structure these intentions as necessary

the real goal of this tool is to find, research, and help people/agents to identify these operations and work in these composable ways that help them build, update, and view their intentions while minimizing the amount of thought that needs to go into the MECHANICS of the system itself.

## active projections

so in the spirit of moving towards the work we will try to go over an example of what this might look like in a hypthetical future.

### the opening of the graph

at a fundamental level a workspace is a graph, a graph of objectives that compose a workspace(s) users would be able to see a constelation of charters, and their objectives as well as their underlying actions.

maybe we realize that a new objective is needed so we write quick summary and its added to the constelation, relate it to a few charters to link them.

it would be trivially easy to then focus on say all the charters attached to specific objective(s) and then view all those pieces together.

maybe we start by looking at a charter and its actions, and realize that we need to decompose a charter into multiple subcharters so we can add a few nodes and even some initial actions.

finally once we get into the actions, we are able to review and start relating them to one another so that we can see which needs to happen first. maybe an action is too vague so we break it into subactions or even convert it to an action so that we are able to speak about it first before breaking it into subactions

going forward, we are able to view the dependency graph of actions we want to complete to make sure there is nothinmg blocking our first steps, once we have established that link, we focus a specific action using a pomodoro timer to keep on the specific action to be done, completing them and moving forward to the next action where necessary, or where its still too vague, we break it into subactions or a new charter again.

this process continues until we feel comfortable on next steps and can focus on one action at a time once the core workflow is established

#### Consolidation

as the work continues, many charters, actions, and objectives have been created to track progress.

however, this leads to an increased complexity and it becomes difficult to manage the overall plan due to the sprawling nature of the graph.

so instead a review is conducted to identify duplicates, and overly complicated dependency chains.

we consolidate duplicate actions and charters, and decouple overly complex dependency chains into simpler, more manageable components.

in a way, this is similar to refactoring code, changing the structure of the graph without changing the semantic intent of the work.

perhaps we even remove some charters and actions that we have determined are no longer needed for completion so that we can eventually arrive at a much more coherent path towards completion, especially within the context of limited time, resources, and skills.

## Worked examples

Operations done by hand while stabilizing, with their friction. Recording them costs nothing now and becomes the inventory on promotion.

### Giving calendar sync a charter (2026-12-13)

| Operation | How it was done | Tool support |
| --- | --- | --- |
| Select everything about calendar sync, across workspaces | `rg` with an ad hoc regex, in two repos | none; went around ClearHead |
| Notice the work had no done-gate | reading | nothing detects it (a `doctor` rule or a review view could) |
| Group loose actions under a new charter | `add charter`, then lines and sidecar entries moved by hand across workspaces | no move verb: clearhead-core `=move-action-between-charters`, open since 2026-09 |
| Make one charter wait on another | `predecessors:` in [[caldav]]'s frontmatter | exists |
| Make this charter's promotion wait on [[caldav]] | prose, below | no relation a query can check |

## Operators sketched

### Elevate and lower: action ↔ charter (Darrion, 2026-12-13)

Elevate makes an action a charter: its title becomes the header, its description the body, its children the charter's root actions. It keeps the id, since it is the same intention changing kind; predecessors and notes already name an action or a charter by UUID, so **nothing that pointed at it breaks**. Lower is the inverse, and the law is `lower(elevate(a)) = a`.

| Action | Charter | Status |
| --- | --- | --- |
| title, description | header, body | fits |
| alias, state | frontmatter `alias`, `state` (not-started → New, in-progress → Active, blocked → Blocked) | fits |
| `:` due window | `base.dueDateTime` | exists in charters.md |
| `<` predecessors | `predecessors` orders the charter; `base.predecessors` makes its actions wait. Which, or both? | open |
| `~` sequential children | none | add a charter property |
| `+` contexts | `base` key reserved, not specified | open |
| `!` priority, `@` do-date | none | open |

Each "open" row is where the round trip fails today: the property test decides which losses are acceptable and which need a charter property.

### Unfold and fold: single-file charter ↔ directory

Unfold moves `<c>.md`, `<c>.actions`, `<c>.completed.actions`, `<c>.habits.actions` and `.<c>.json` to `<c>/README.md`, `<c>/next.actions` and so on; fold is the inverse when nothing needs the directory. Needed whenever a charter gains plans or a child charter (workspace.md), including as a step of elevate. Same family as clearhead-core's open "rename a charter's files when its alias changes": both move a charter's files together, keeping ids.

## Promotion trigger

Promote when [[caldav]] closes. It waits on `implement-habits`, so both are done by then: the everyday loop is stable and there is less open to compete with. Darrion, 2026-12-13: reduce complexity first.

## First actions on promotion

1. inventory every CLI verb and query, classify each as operator, target or neither, and fold in the worked examples above
2. write the operator × target split: targets are chosen by queries over the RDF snapshot, operators run in Core over plaintext (RDF is read-only, see ontology.md Publication Boundary)
3. state what "intent unchanged" means for a consolidation, the invariant every refactoring of the graph must keep
4. write the first laws as property tests (split then merge is identity up to ids; a merge redirects every `<` to either side)
