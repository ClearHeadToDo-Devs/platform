# Current architecture

ClearHead is a local-first intention-management platform. Human-readable
workspace files are the durable source of truth. Calendar VTODO resources and
RDF datasets are standards-based projections rather than private authoritative
databases.

Structurizr relationships encode dependency awareness rather than event or data
flow: the source knows about or depends on the target. Runtime request/response
order is documented separately with Mermaid sequence diagrams.

The central implementation rule is **Core decides; adapters deliver**.
`clearhead_core` owns the domain model, pure algorithms, RDF projection, and the
host-neutral resource/effect protocol, but performs no filesystem or network
I/O. The native filesystem adapter — the `filesystem` module of the
`clearhead-cli` crate — inventories files and executes prepared effects with
per-resource revision compare-and-swap, additive effect ordering, fsync, and
atomic rename; there is no lock or journal. Both native binaries are built
from that one crate, and Core is a container of its own that they link:

- `clearhead` owns synchronous terminal workflows, durable mutations, calendar
  reconciliation, RDF export, and optional ephemeral SPARQL.
- `clearhead-lsp` owns open-document state and standard editor protocol
  providers, as a second binary target sharing no command-surface dependency
  on `clearhead`.
- `clearhead.nvim` owns Neovim orchestration and invokes the CLI when an editor
  workflow requires a durable mutation.

## Current constraints

- There is no graph daemon, persistent graph database, or ClearHead network
  service. RDF publication lives in Core, and SPARQL is optional and in-process.
- Objectives load into the domain model when the host attaches them; the
  filesystem adapter does.
- Habits are native recurring work in habits files. Their slot identity is in
  Core; generating every arrived occurrence is still in progress.
- The native filesystem adapter is currently the only delivery adapter.
- Calendar networking remains external; tools such as vdirsyncer synchronize
  the plans vdir with CalDAV servers and clients.

The model describes implemented runtime boundaries, not the complete product
vision.
