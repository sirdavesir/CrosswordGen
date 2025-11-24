# Architecture Overview

At a high level, the project is divided into four layers:

1. **Core Engine (`core/`)**
   - Grid representation (cells, entries, numbering).
   - Fill engine (backtracking / constraint-based search).
   - Theme placement logic and puzzle configuration.

2. **Data Layer (`db/`, `data/`)**
   - Database connection and session management.
   - ORM models for entries, clues, and puzzles.
   - Repository classes that expose high-level operations to the core.

3. **Interfaces (`cli/`, `api/`)**
   - Command-line tools for local generation and experimentation.
   - Optional FastAPI-based HTTP API for integration with web UIs or external services.

4. **Auxiliary Modules (`clue/`, `quality/`)**
   - Clue selection, retrieval, and style enforcement.
   - Quality metrics and validators for evaluating generated puzzles.

The guiding principles are:

- **Separation of concerns** – each layer has a clear responsibility.
- **Testability** – core logic is pure and unit-testable without external services.
- **Extensibility** – new heuristics, metrics, and data sources can be added with minimal friction.
