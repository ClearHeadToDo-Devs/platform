workspace "ClearHead Platform" "Structural architecture and dependency awareness in the local-first ClearHead platform." {

    model {
        person = person "Person" "Captures, plans, queries, and completes intentions."
        agent = person "Software or LLM agent" "Uses plaintext and command contracts to participate in work." "Agent"

        neovim = softwareSystem "Neovim" "Hosts the first-party ClearHead plugin and supplies editor APIs." "External"
        lspClients = softwareSystem "Other LSP clients" "Editors that use the language server without Neovim." "External" {
            properties {
                "Detail" "Editors and tools that consume the standard ClearHead language server independently of Neovim."
            }
        }
        calendarSync = softwareSystem "Calendar sync tooling" "A filesystem-vdir sync adapter such as vdirsyncer." "External"
        caldav = softwareSystem "CalDAV ecosystem" "CalDAV servers and calendar/task clients." "External"
        rdfConsumers = softwareSystem "RDF consumers" "Independent SPARQL engines, graph stores, and data pipelines that consume ClearHead exports." "External"
        git = softwareSystem "Git" "Version control for a workspace; configured to merge .actions files through ClearHead's merge driver." "External"

        // A container is something someone might have on their computer separately, running or just existing.
        clearhead = softwareSystem "ClearHead" "Local-first intention management over an authoritative plaintext workspace." {
            nvimPlugin = container "clearhead.nvim" "Commands, views and save orchestration inside Neovim." "Lua, Neovim plugin" "Driver" {
                nvimCommands = component "Command tree" "The :Clearhead command tree, <Plug> mappings, and save/mutate/reload orchestration." "Lua" "Driver"
                nvimLsp = component "LSP setup" "Starts and configures the language server client." "Lua" "Driver"
                nvimQuery = component "Query runner" "Runs saved and ad hoc queries through the CLI." "Lua" "Driver"
                nvimViews = component "Result views" "Renders text, tree and graph views of command and query output." "Lua" "Driver"
                nvimNotes = component "Notes" "Captures and shows notes on the entity under the cursor." "Lua" "Driver"
            }

            cli = container "clearhead" "Synchronous command binary from the clearhead-cli crate." "Rust, clearhead-cli crate" "Driver" {
                cliCommands = component "Command interface" "Adapts terminal commands and machine-readable requests to application operations." "Rust, clap" "Driver"
                cliArgparser = component "Argument parser" "Defines the command grammar and its typed requests." "Rust, clap" "Driver"
                cliQuery = component "Query host" "Composes workspace loading, RDF publication, and optional one-shot SPARQL. Could become its own container if it becomes separately usable." "Rust, optional Oxigraph" "Driver,Optional"
                cliDisplay = component "Display" "Renders detail and tree output for people." "Rust" "Driver"
                cliFilesystem = component "Filesystem adapter" "Maps mounts, snapshots, effects and VTODO files to Core's host-neutral contracts, with revision checks, additive delivery, fsync and atomic writes." "Rust" "Interface Adapter,IO"
            }

            lsp = container "clearhead-lsp" "Separate stdio binary from the clearhead-cli crate; shares the crate's filesystem module but does not call the CLI frontend or depend on an editor." "Rust, clearhead-cli crate, Tokio, Tower LSP" "Driver" {
                lspProtocol = component "LSP protocol adapter" "Turns LSP requests into editor operations." "Rust, Tokio, Tower LSP" "Driver" {
                    properties {
                        "Detail" "Adapts standard JSON-RPC requests to editor analysis providers."
                    }
                }
                lspProviders = component "Editor use-case adapter" "Holds open documents; computes diagnostics and edits." "Rust" "Interface Adapter" {
                    properties {
                        "Detail" "Owns open-document state and composes diagnostics, formatting, navigation, completion, and semantic-token behavior."
                    }
                }
                lspFs = component "Shared filesystem adapter" "Finds and loads the workspace; stamps sidecars." "Rust, clearhead-cli/filesystem" "Interface Adapter,IO" {
                    properties {
                        "Detail" "Loads native workspace context, and stamps sidecars on save, through the clearhead-cli crate's filesystem module, shared with the command binary."
                    }
                }
            }

            vscode = container "clearhead.vscode" "Visual Studio Code extension; a repository stub so far, with no code to depend on." "TypeScript, VS Code extension" "Driver"

            core = container "clearhead-core" "The library both binaries link: Core decides, adapters deliver. Performs no filesystem or network I/O." "Rust library, clearhead-core crate" {
                coreWorkspace = component "Workspace" "Assembles workspace files into the domain model, decides mutations, and defines the resource/effect port." "Pure Rust" "Application" {
                    properties {
                        "Detail" "Assembles actions, habits files, charters, objectives, sidecars, manifests, templates, and archived facts into the domain model; decides action, charter, archive, and transaction changes; defines logical locations, snapshots, revisions, prepared mutations, and effect batches; projects charters to charters.schema.json."
                    }
                }
                coreActions = component "Actions language adapter" "Parses, lints, diffs, merges and formats .actions." "Rust" "Representation Adapter" {
                    properties {
                        "Detail" "Parses, lints, diffs, merges by UUID, and formats the .actions representation; reads action notes through the CommonMark parser and formats through the optional Topiary engine."
                    }
                }
                coreCalendar = component "Calendar adapter" "Parses and renders VTODO resources; decides recurrence projection and reconciliation." "Pure Rust, RFC 5545" "Representation Adapter"
                coreDomain = component "Domain model" "Objectives, charters, habits, actions and their states." "Pure Rust" "Domain" {
                    properties {
                        "Detail" "Owns Objective, Charter, Habit, Action, lifecycle state, written time bounds, Habit slot identity, diff, filter, and update semantics. Plans are projections of Habits and Action blocks."
                    }
                }
                coreReference = component "Reference resolution" "Resolves UUIDs, prefixes, aliases and paths." "Pure Rust" "Application" {
                    properties {
                        "Detail" "Resolves UUID, prefix, alias, path and predecessor references across the domain model and workspace."
                    }
                }
                coreRdf = component "RDF publication adapter" "Projects the domain model to the application graph (app: vocabulary) as deterministic database-free quads and serializations; publishes no undeclared charter id." "Pure Rust, RDF" "Representation Adapter"
                coreContracts = component "Contracts and configuration" "Defines shared configuration semantics, typed verb outcomes, schema export and telemetry." "Pure Rust" "Port"
            }

            tsActions = container "tree-sitter-actions" "The .actions grammar and its queries: the parser Core builds on." "tree-sitter" "Framework"
            specs = container "specifications" "The published specification: schemas, ontology and prose that implementations conform to." "Markdown, JSON Schema, RDF" "Data Store"

            workspaceFiles = container "Workspace files" "The plaintext workspace: the source of truth." "Markdown, .actions, JSON, SPARQL" "Data Store,Authority" {
                properties {
                    "Detail" "Authoritative human-readable charters, objectives, actions, habits files, sidecars with notes, configuration, saved SPARQL, and UUID-addressed archived facts."
                }
            }
            plansVdir = container "Plans vdir" "Server-agnostic interoperability boundary for VTODO projections: a recurring Plan projects a Habit, a one-off Plan an Action's @ block." "iCalendar VTODO files" "Data Store,Projection"
        }

        person -> nvimPlugin "Uses the editor experience"
        person -> cliCommands "Uses terminal workflows"
        agent -> cliCommands "Depends on command and machine-readable output contracts"
        agent -> workspaceFiles "Depends on the plaintext contract"

        nvimCommands -> neovim "Depends on editor APIs"
        nvimCommands -> nvimLsp "Starts the language client with"
        nvimCommands -> nvimQuery "Runs queries with"
        nvimCommands -> nvimNotes "Captures notes with"
        nvimCommands -> cliCommands "Depends on the public command interface" "subprocess"
        nvimCommands -> workspaceFiles "Depends on the editable plaintext representation"
        nvimLsp -> lspProtocol "Depends on the standard LSP port" "LSP JSON-RPC over stdio"
        nvimQuery -> cliCommands "Depends on the public command interface" "subprocess"
        nvimViews -> nvimQuery "Renders results of"
        nvimViews -> cliCommands "Depends on the public command interface" "subprocess"
        nvimNotes -> cliCommands "Depends on the public command interface" "subprocess"
        lspClients -> lspProtocol "Depend on the standard LSP port" "LSP JSON-RPC over stdio"

        calendarSync -> plansVdir "Depends on the standard filesystem vdir" "iCalendar VTODO"
        calendarSync -> caldav "Depends on the CalDAV protocol"
        rdfConsumers -> cliQuery "Depend on the RDF publication interface" "TriG, N-Quads, JSON-LD"
        git -> cliCommands "Invokes the .actions merge driver" "clearhead merge-actions %O %A %B"

        cliCommands -> cliArgparser "Parses commands with"
        cliCommands -> cliFilesystem "Uses native workspace operations"
        cliCommands -> cliQuery "Uses query and publication capabilities"
        cliCommands -> cliDisplay "Renders output with"
        cliCommands -> coreWorkspace "Invokes application use cases"
        cliCommands -> coreContracts "Depends on typed requests and outcomes"
        cliCommands -> coreActions "Invokes the semantic .actions merge"
        cliQuery -> cliArgparser "Depends on typed query requests"
        cliQuery -> cliFilesystem "Uses workspace snapshots"
        cliQuery -> coreRdf "Uses canonical RDF publication"
        cliFilesystem -> workspaceFiles "Reads and delivers physical workspace resources"
        cliFilesystem -> plansVdir "Reads and writes physical calendar resources"
        cliFilesystem -> coreWorkspace "Implements the resource/effect port and uses pure workspace assembly"
        cliFilesystem -> coreCalendar "Uses VTODO representation and reconciliation policy"

        lspProtocol -> lspProviders "Delegates analysis to"
        lspProtocol -> coreActions "Diffs and formats with"
        lspProtocol -> coreReference "Resolves definitions with"
        lspProtocol -> lspFs "Loads the workspace and stamps sidecars with"
        lspProviders -> coreActions "Parses and lints with"
        lspProviders -> coreWorkspace "Checks workspace rules with"
        lspProviders -> lspFs "Finds the workspace with"
        lspProviders -> tsActions "Parses unsaved buffers with"
        lspFs -> workspaceFiles "Reads; writes sidecars"
        lspFs -> coreWorkspace "Assembles the model with"

        coreWorkspace -> coreDomain "Produces the canonical in-memory model"
        coreWorkspace -> coreActions "Depends on the actions representation adapter"
        coreWorkspace -> coreCalendar "Depends on the calendar representation adapter"
        coreWorkspace -> coreReference "Uses reference resolution"
        coreWorkspace -> coreContracts "Depends on host-neutral configuration and outcomes"
        coreActions -> coreDomain "Maps plaintext to and from domain entities"
        coreActions -> tsActions "Depends on the concrete grammar"
        coreCalendar -> coreDomain "Maps VTODO resources and policy to and from domain entities"
        coreReference -> coreDomain "Depends on domain identities and relationships"
        coreReference -> coreWorkspace "Resolves across the assembled workspace"
        coreRdf -> coreDomain "Depends on the domain model"
        coreRdf -> coreWorkspace "Reads the assembled workspace"
        coreWorkspace -> specs "Conforms to the published schemas" "opt-in conformance tests"

        !include source-entries.dsl
    }

    views {
        systemContext clearhead "01-SystemContext" "Who is aware of ClearHead, and which external capabilities ClearHead depends on." {
            include person agent clearhead neovim lspClients calendarSync caldav rdfConsumers git
            autoLayout lr 450 300
        }

        container clearhead "02-Containers" "What exists separately: the binaries, editor plugins, library, parser, specification and stores. Every arrow means the source knows about or depends on the target." {
            include *
            autoLayout lr 450 300
        }

        component cli "03-Cli" "Inside the clearhead command binary." {
            include *
            autoLayout lr 450 300
        }

        component lsp "04-LanguageServer" "Inside clearhead-lsp; clients depend on the server, never the reverse." {
            include *
            autoLayout lr 450 300
        }

        component core "05-Core" "Inside clearhead-core, by responsibility; colour shows Clean Architecture layer." {
            include *
            autoLayout lr 450 300
        }

        component nvimPlugin "06-Neovim" "Inside clearhead.nvim." {
            include *
            autoLayout lr 450 300
        }

        styles {
            element "Person" {
                shape Person
                background #08427b
                color #ffffff
            }
            element "Agent" {
                shape Robot
            }
            element "Software System" {
                background #1168bd
                color #ffffff
            }
            element "External" {
                background #6b7280
                color #ffffff
                shape Ellipse
            }
            element "Container" {
                background #438dd5
                color #ffffff
            }
            element "Component" {
                background #85bbf0
                color #111827
            }
            element "Driver" {
                background #2563a6
                color #ffffff
            }
            element "Framework" {
                background #8b8f97
                color #ffffff
            }
            element "Interface Adapter" {
                background #e6a04b
                color #2f1b05
            }
            element "Representation Adapter" {
                background #d7b65d
                color #2f2608
            }
            element "Application" {
                background #67b279
                color #102a17
            }
            element "Domain" {
                background #2f855a
                color #ffffff
                shape Hexagon
            }
            element "Port" {
                background #8b5cf6
                color #ffffff
                shape Hexagon
            }
            element "IO" {
                border dashed
            }
            element "Optional" {
                stroke #7c3aed
                strokeWidth 3
            }
            element "Data Store" {
                shape Cylinder
                background #f2ca72
                color #2f2608
            }
            element "Authority" {
                stroke #166534
                strokeWidth 5
            }
            element "Projection" {
                border dashed
            }
            relationship "Relationship" {
                color #4b5563
                routing Direct
            }
        }
    }

    !docs documentation

    configuration {
        scope softwaresystem
    }
}
