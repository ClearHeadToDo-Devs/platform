# ClearHead Structurizr workspace

[`workspace.dsl`](workspace.dsl) is the authoritative model of **structural
dependency and architectural awareness** in the current ClearHead platform.
Every relationship arrow means that the source knows about, invokes, implements,
or otherwise depends on the target. Response messages and bidirectional data
flow do not reverse those arrows.

There is one chain of views, one level below each, and each element has at most
one view at the next level:

1. `01-SystemContext`: ClearHead and who depends on it
2. `02-Containers`: what exists separately
3. one component view per container that has components: `03-Cli`,
   `04-LanguageServer`, `05-Core`, `06-Neovim`

A **container** is what someone might have on their computer separately,
running or just existing: the `clearhead` CLI, `clearhead-lsp`, `clearhead.nvim`,
`clearhead.vscode`, `clearhead-core` (the library), `tree-sitter-actions` (the
parser), `specifications`, the workspace files and the plans vdir. A
**component** is a module of a container: Rust modules for Rust containers, Lua
modules for the plugin. A theme (data boundaries, the decision/delivery seam)
is a tag and a style on this one structure, not a view of its own. See
[Decision 66](../docs/DECISIONS.md).

Runtime order is deliberately separate. See the
[Mermaid workflow diagrams](../docs/workflows.md) for editing, durable mutation,
calendar synchronization, and RDF publication sequences.

Color identifies Clean Architecture responsibility: blue elements are drivers,
grey elements are framework details, gold elements adapt representations,
orange elements adapt native interfaces, green elements contain application
policy, dark green is the domain, and purple elements are host-neutral ports.
Dashed borders indicate I/O or projected data, while a thick green store border
marks authoritative data (the Data Store, Authority and Projection tags).

A software or LLM agent is drawn as a person, with a robot shape. C4 defines a
person as a human user, but an agent uses ClearHead the way a person does,
through the same commands and plaintext, rather than being a system ClearHead
integrates with. This is the model's one deliberate departure from C4.

Core is a container of its own, not drawn inside the binaries that link it:
the CLI and the language server have arrows to it. Both binaries come from the
`clearhead-cli` crate, which is why `filesystem` is a box in the CLI and again
in the language server; the RDF graph is a component of the CLI because it runs
as `clearhead query`, and could become a container if it becomes separately
usable.

Every component carries a
clickable URL to one **primary source entry**, the path of its module. The links live together in
[`source-entries.dsl`](source-entries.dsl), leaving the structural definitions
legible. Each answers “where should I start reading?”; it is deliberately
neither an exhaustive file inventory nor a claim that every implementation
detail lives under that path. Entries target stable module roots where possible
and a representative file where the responsibility has no narrower source root.
They use GitHub because the diagram is served remotely: a browser `file://` URL
would address the viewing desktop's filesystem, not the server checkout.

[`unmodelled`](unmodelled) lists the source files added, removed or renamed in
the pinned submodules since the model last changed: code the model may not show
yet. Read it before updating the model. From the platform root,
`nvim -q <(structurizr/unmodelled)` opens the list as a quickfix list.

## Serve on a headless Tailscale node

The Compose service binds only to loopback; it is not exposed to the LAN or the
public internet. First authorize the deployment user to manage this node's
Tailscale Serve configuration (one-time host setup):

```sh
sudo tailscale set --operator="$USER"
```

Then run the launch script. It starts the container, waits for Structurizr, and
configures Tailscale Serve as the private HTTPS frontend:

```sh
structurizr/serve-tailscale
```

The command prints the tailnet URL, normally
`https://<machine>.<tailnet>.ts.net/`. Only clients permitted by the tailnet ACL
can reach it. This uses **Tailscale Serve**, not Funnel.

The node currently dedicates its root Tailscale Serve route to Structurizr. If
other applications later share this node, manage the Serve configuration
explicitly instead of resetting it globally.

To stop only the container:

```sh
docker compose -f structurizr/compose.yaml down
```

Tailscale retains its proxy configuration, so requests will fail closed while
the backend is stopped. Use `tailscale serve reset` only when you intend to
remove every Serve route configured on this node.

Set a different loopback port when necessary:

```sh
STRUCTURIZR_PORT=9090 structurizr/serve-tailscale
```

The image is pinned rather than using `latest`; update the image and validate
the workspace together when upgrading Structurizr.

## Run locally on a desktop

Use the local launcher when the browser and Structurizr are on the same machine:

```sh
structurizr/serve-local
```

It starts the container in the background, waits until it is ready, and prints
the browser URL (normally <http://localhost:8080/>). It does not require or
configure Tailscale. The loopback binding keeps Structurizr unavailable from
other machines on the LAN.

To use another local port:

```sh
STRUCTURIZR_PORT=9090 structurizr/serve-local
```

If Docker reports a socket permission error, add the desktop user to the Docker
group and then sign out and back in so the new group membership takes effect:

```sh
sudo usermod -aG docker "$USER"
```

## Validate the model

Use the same pinned container image:

```sh
docker compose -f structurizr/compose.yaml run --rm --no-deps \
  structurizr validate -workspace /usr/local/structurizr/workspace.dsl
```

Structurizr local may create `workspace.json` to hold UI state and manually
saved layout. It is intentionally ignored because the checked-in views use
`autoLayout`; `workspace.dsl` remains canonical.

## Updating the architecture

1. Change the model before changing individual views.
2. Read every Structurizr arrow as “source is aware of or depends on target.”
3. Put event order, responses, retries, and branching in Mermaid workflows.
4. Keep runtime architecture separate from repository or product-roadmap
   diagrams.
5. Model future components only after they exist; document planned seams as
   text instead.
6. Run validation and inspect the affected focused views before committing.
