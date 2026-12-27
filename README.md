# treexx

<p align="center">
  <a href="https://github.com/AlgorithmAlchemy/treexx">
    <img src="https://raw.githubusercontent.com/AlgorithmAlchemy/treexx/main/assets/logo.png" width="225" alt="treexx logo">
  </a>
</p>

<p align="center">
  <strong>A fast, extensible filesystem traversal and project inspection toolkit.</strong>
</p>

<p align="center">
  <em>One engine. Multiple interfaces. Structured project intelligence.</em>
</p>

<p align="center">
  <a href="LICENSE">License</a> ·
  <a href="#installation">Installation</a> ·
  <a href="#features">Features</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#roadmap">Roadmap</a>
</p>

---

## Overview

**treexx** is a filesystem traversal and project inspection toolkit designed for developers, development environments, and automated coding agents.

It provides a unified engine for exploring filesystem structures, discovering files and directories, applying filtering rules, collecting metadata, and presenting structured results.

Traditional filesystem utilities such as `tree`, `ls`, and `find` are useful for everyday tasks, but they often provide limited control over filtering, output consistency, and machine-readable results.

treexx aims to address these limitations through a reusable architecture that combines filesystem traversal, Git-aware filtering, and multiple output strategies. Project statistics and metrics remain planned.

The initial focus is a fast and reliable command-line interface with native `.gitignore` support. The architecture is designed to accommodate additional interfaces and integrations, including MCP servers for AI agents and development environments.

### Core principles

- **Unified engine:** All commands share the same traversal and filtering mechanisms.
- **Git-aware filtering:** Respect `.gitignore` rules instead of relying exclusively on manually maintained exclusion lists.
- **Composable architecture:** Separate filesystem traversal, filtering, application workflows, and output formatting. Statistics and metrics remain planned.
- **Multiple output formats:** Support human-readable terminal output and structured machine-readable data.
- **Extensibility:** Introduce additional commands and interfaces without duplicating core functionality.
- **Agent-oriented design:** Make project structure and filesystem information accessible to automated development tools.

## Project goals

treexx is intended to become more than a replacement for traditional filesystem commands.

Its long-term direction is to provide a reusable foundation for project structure inspection and filesystem intelligence.

The main goals are:

- Make filesystem exploration predictable and configurable.
- Reduce unnecessary output when inspecting development projects.
- Automatically exclude irrelevant files and directories using Git-aware filtering.
- Provide consistent results across different commands.
- Expose project information in formats suitable for both developers and automated tools.
- Enable future integrations without coupling the core engine to a specific interface.

## Architecture

treexx follows a layered architecture that separates the CLI, application workflows, core filesystem operations, and output formatting. Statistics and metrics are planned and are not part of this pipeline.

```text
                         CLI
                          |
                          v
                 +------------------+
                 |   Query Router   |
                 +--------+---------+
                          |
                          v
                 +------------------+
                 |   Application    |
                 |                  |
                 |    Use Cases     |
                 |                  |
                 |  tree / ls       |
                 |  find / du       |
                 +--------+---------+
                          |
                          v
                 +------------------+
                 |    Core Engine   |
                 |                  |
                 | +--------------+ |
                 | |  Traversal   | |
                 | +--------------+ |
                 |                  |
                 | +--------------+ |
                 | |  Filtering   | |
                 | +--------------+ |
                 +--------+---------+
                          |
                          v
                 +------------------+
                 |   Filesystem     |
                 +--------+---------+
                          |
                          v
                 +------------------+
                 | Output Strategies|
                 |                  |
                 | tree / ls / json |
                 +------------------+
```

### Architectural components

| Component | Responsibility |
|---|---|
| CLI | Command-line interface and argument parsing |
| Query Router | Routes commands to application workflows |
| Application | Coordinates individual use cases |
| Traversal | Recursively discovers filesystem entries |
| Filtering | Applies `.gitignore` and other exclusion rules |
| Filesystem | Provides access to filesystem entries and metadata |
| Analysis | Planned. Reserved for statistics and metrics; the current commands do not use it |
| Output | Formats results for terminal and machine consumption |

The core engine is independent of the CLI. This allows future interfaces, such as an MCP server, to reuse the same application workflows and filesystem capabilities without reimplementing traversal or filtering.

### Architectural boundaries

Each layer has a clearly defined responsibility:

- **CLI** handles user interaction and command-line input.
- **Application** coordinates the execution of individual use cases.
- **Core** provides reusable filesystem traversal and filtering mechanisms.
- **Analysis** is a reserved package for planned statistics and metrics. This release does not calculate them.
- **Output** transforms prepared results into the required presentation format.

The architecture is intentionally kept small. Additional abstractions and components should be introduced only when actual requirements justify them.

## Features

The following table distinguishes the project's intended capabilities from functionality planned for future development.

| Feature | Description | Status |
|---|---|---|
| Tree | Recursive directory and file visualization | Implemented |
| Gitignore | Git-aware exclusion rules | Implemented |
| LS | Directory content listing | Implemented |
| Find | Filesystem search | Implemented |
| DU | Disk usage analysis | Implemented |
| Statistics | Project structure statistics | Planned |
| Metrics | Derived structural measurements | Planned |
| JSON | Structured machine-readable output | Implemented |
| Snapshots | Save and compare project structures | Future |
| MCP | Integration with AI agents and development environments | Future |

*Feature statuses should be updated as functionality is implemented and released.*

## Git-aware filesystem traversal

One of the primary goals of treexx is to provide familiar filesystem exploration with automatic Git-aware filtering.

Traditional commands such as Windows `tree /f` display directory structures, including files, but do not automatically apply the project's `.gitignore` rules.

For example, consider the following command:

```powershell
tree /f
```

The equivalent treexx command:

```powershell
treex /f
```

is intended to provide similar filesystem exploration while applying configured exclusion rules.

### Example project

Consider a project with the following structure:

```text
project/
├── app/
│   ├── main.py
│   └── config.py
├── tests/
│   └── test_main.py
├── .venv/
├── __pycache__/
├── node_modules/
├── dist/
├── .git/
├── .gitignore
└── pyproject.toml
```

With the following `.gitignore`:

```gitignore
.venv/
__pycache__/
node_modules/
dist/
.git/
*.pyc
```

The expected filtered output is:

```text
project/
├── app/
│   ├── config.py
│   └── main.py
├── tests/
│   └── test_main.py
├── .gitignore
└── pyproject.toml
```

The filtering process is handled by a dedicated component rather than being embedded directly into the filesystem traversal implementation.

### Filtering capabilities

The filtering system is designed to support:

- `.gitignore` patterns.
- Nested `.gitignore` files.
- Negation patterns (`!`).
- Directory exclusions.
- File pattern matching.
- Additional configurable filtering rules.

The goal is to make filtering consistent across all application workflows rather than implementing separate exclusion logic for each command.

## Installation

treexx is distributed as a Python package.

### Requirements

- Python 3.13 or newer.
- pip.

### Install from PyPI

```bash
pip install treexx
```

### Command-line entry points

The package provides the following command aliases:

```bash
trx
trex
treex
treexx
```

All four commands run the same CLI application.

### Verify installation

```bash
treex --help
```

## Usage

treexx provides a unified command-line interface for filesystem exploration and project inspection.

The following examples illustrate the intended command interface.

### Display a directory tree

```bash
treex
```

### Include files

```bash
treex /f
```

### List directory contents

```bash
treex ls
```

### Search the filesystem

```bash
treex find
```

### Inspect disk usage

```bash
treex du
```

### Structured JSON output

```bash
treex --json
```

*The exact arguments and options are subject to the CLI implementation and may evolve between releases.*

## Project structure

The project follows a modular layout that separates filesystem operations, application workflows, and output rendering. The `analysis` package is reserved and empty.

```text
treexx/
│
├── assets/
│   └── logo.png                         # Project logo and visual identity
│
├── src/
│   └── treexx/
│       │
│       ├── analysis/                    # Planned and unused in this release
│       │   ├── __init__.py              # Reserved package marker
│       │   ├── metrics.py               # Reserved for structural metrics
│       │   └── statistics.py            # Reserved for project statistics
│       │
│       ├── application/
│       │   ├── dto/
│       │   │   ├── __init__.py          # DTO package initialization
│       │   │   └── query.py             # Query data structures for application workflows
│       │   │
│       │   ├── use_cases/
│       │   │   ├── __init__.py          # Use case package initialization
│       │   │   ├── du.py                # Disk usage inspection workflow
│       │   │   ├── find.py              # Filesystem search workflow
│       │   │   ├── ls.py                # Directory listing workflow
│       │   │   └── tree.py              # Recursive filesystem tree generation workflow
│       │   │
│       │   └── __init__.py              # Application package initialization
│       │
│       ├── cli/
│       │   ├── __init__.py              # CLI package initialization
│       │   ├── args.py                  # Command-line argument definitions and parsing
│       │   ├── main.py                  # CLI application initialization and execution
│       │   └── router.py                # Command dispatching and use case routing
│       │
│       ├── core/
│       │   ├── filtering/
│       │   │   ├── __init__.py          # Filtering package initialization
│       │   │   ├── engine.py            # Filtering engine and exclusion rule evaluation
│       │   │   └── gitignore.py         # Gitignore pattern processing and matching
│       │   │
│       │   ├── traversal/
│       │   │   ├── __init__.py          # Traversal package initialization
│       │   │   ├── models.py            # Filesystem entry and traversal data models
│       │   │   └── walker.py            # Filesystem traversal and directory discovery
│       │   │
│       │   └── __init__.py              # Core package initialization
│       │
│       ├── output/
│       │   ├── __init__.py              # Output package initialization
│       │   ├── base.py                  # Shared output renderer abstractions
│       │   ├── grep.py                  # Search result formatting
│       │   ├── json.py                  # JSON serialization and structured output
│       │   ├── ls.py                    # Directory listing rendering
│       │   └── tree.py                  # Hierarchical tree rendering
│       │
│       ├── __init__.py                  # Main package initialization and metadata
│       ├── __main__.py                  # Entry point for python -m treexx
│       └── py.typed                     # PEP 561 marker for typed package
│
├── tests/
│   │
│   ├── fixtures/                        # Shared test data and filesystem fixtures
│   │
│   ├── integration/                     # Integration tests for combined components
│   │
│   └── unit/
│       ├── application/                 # Use case tests
│       ├── cli/                         # Argument parsing, routing, and process entry
│       ├── core/                        # Walker, filtering, and models
│       ├── output/                      # Formatter tests
│       └── test_package.py              # Installed package version
│
├── .dockerignore                        # Files and directories excluded from Docker build context
├── .gitignore                           # Git tracking exclusion rules
│
├── git-commit-trailers.txt              # Git commit trailer reference data
├── git-commits.txt                      # Exported Git commit information
├── git-history.txt                      # Exported Git repository history
│
├── LICENSE                              # Project license and usage terms
├── uv.lock                          # Locked dependency versions
├── pyproject.toml                       # Package metadata, dependencies, CLI scripts, and tool configuration
└── README.md                            # Project overview, architecture, usage, and documentation
```

Additional components may be introduced as the project's functionality grows.

### Package responsibilities

| Package | Responsibility |
|---|---|
| `analysis/` | Planned. Empty package reserved for statistics and metrics |
| `application/` | Application workflows and coordination |
| `application/dto/` | Data structures exchanged between application components |
| `application/use_cases/` | Individual filesystem operations |
| `cli/` | Command-line interface and routing |
| `core/` | Core filesystem functionality |
| `core/traversal/` | Filesystem traversal and entry discovery |
| `core/filtering/` | Filtering rules and Gitignore processing |
| `output/` | Result formatting and serialization |
| `tests/fixtures/` | Shared test data and filesystem fixtures |
| `tests/unit/` | Isolated unit tests |
| `tests/integration/` | Tests covering interactions between components |

## Development

### Development environment

Clone the repository:

```bash
git clone https://github.com/AlgorithmAlchemy/treexx.git
cd treexx
```

Install dependencies using uv:

```bash
uv sync
```

Default suite runs unit and integration tests.
Seeded, performance, and stress suites stay opt-in:

```bash
uv run pytest
uv run pytest -m unit
uv run pytest -m integration
uv run pytest -m "performance or stress or seeded"
```

Coverage (unit suite):

```bash
uv run pytest -m unit --cov=treexx --cov-report=term-missing
```

### Development principles

The project follows a set of engineering principles intended to keep the codebase maintainable and predictable:

- **KISS:** Keep implementations simple and understandable.
- **SOLID:** Maintain clear responsibilities and component boundaries.
- **DRY:** Reuse traversal, filtering, and output mechanisms.
- **YAGNI:** Implement capabilities when they are needed rather than introducing speculative abstractions.
- **Separation of concerns:** Keep interfaces independent from core functionality.
- **Determinism:** Produce predictable results for reproducible workflows.
- **Testability:** Keep components independently testable and behavior verifiable.

## Roadmap

The roadmap describes the intended development direction. Individual items may change as the project evolves.

### Phase 1 — Core foundation

- [x] Implement reliable filesystem traversal.
- [x] Define traversal result models.
- [x] Implement the filtering engine.
- [x] Add `.gitignore` support.
- [x] Handle filesystem errors and symbolic links.
- [x] Establish deterministic traversal behavior.

### Phase 2 — CLI

- [x] Implement command routing.
- [x] Implement `tree`.
- [x] Implement `ls`.
- [x] Implement `find`.
- [x] Implement `du`.
- [x] Add JSON output.
- [x] Ensure consistent command behavior.

### Phase 3 — Project inspection

- [ ] Implement project statistics.
- [ ] Add file metadata inspection.
- [ ] Implement filtering diagnostics.
- [ ] Add configurable exclusion rules.
- [ ] Introduce structural metrics.

### Phase 4 — Advanced capabilities

- [ ] Project snapshots.
- [ ] Structural comparison between snapshots.
- [ ] Extended filesystem analysis.
- [ ] MCP server integration.
- [ ] AI-agent-oriented project exploration.
- [ ] Additional output and integration interfaces.

## Future direction

The architecture is designed to support several possible extensions.

### MCP integration

An MCP server could expose filesystem exploration and project inspection capabilities to AI agents and compatible development environments.

Potential operations include:

- Inspecting project structure.
- Listing files and directories.
- Searching for files.
- Retrieving filesystem metadata.
- Collecting project statistics.
- Comparing project snapshots.

The MCP interface would reuse the existing application workflows rather than implementing a separate filesystem engine.

### Project snapshots

Snapshots could make it possible to capture a project's structure at a specific point in time and compare it with a later state.

Potential use cases include:

- Detecting structural changes.
- Tracking directory and file growth.
- Comparing project layouts between releases.
- Identifying unexpected changes.
- Providing historical context to development tools.

These capabilities are future directions, not commitments to a specific implementation.

## Design philosophy

treexx is built around a straightforward idea:

**Filesystem traversal should be implemented once and reused everywhere.**

Commands, integrations, and output formats should build on the same core capabilities instead of maintaining separate implementations of similar functionality.

The goal is not to create another collection of filesystem commands, but to develop a reusable engine for filesystem exploration and project structure inspection.

The project prioritizes simplicity, predictable behavior, maintainability, and practical extensibility over unnecessary abstraction.

## License

See [LICENSE](LICENSE) for license information and usage terms.

---

<p align="center">
  <strong>treexx</strong>
</p>

<p align="center">
  One engine. Multiple interfaces. Structured project intelligence.
</p>
