# Tech Stack Decisions

## Overview

The Crossword Generator project is focused on building a high-quality crossword
construction engine (NYT / LA Times caliber) with an extensible architecture.
We prioritize **algorithmic quality and experimentation** while keeping a clear
path to a production-ready web application.

## Language & Runtime

- **Language:** Python 3.11+
- **Rationale:**
  - Excellent fit for algorithm-heavy work (CSP, backtracking, heuristics).
  - Large ecosystem for data processing and experimentation.
  - Natural integration with AI/ML tooling for future clue/quality features.
  - Familiar to a broad base of potential contributors.

## Application Structure

The project is structured primarily as a **Python library + CLI**, with an
optional HTTP API for integration into web or desktop applications.

Planned components:

- `core/` – grid representation, fill engine, theme logic
- `data/` – database models and repositories
- `db/` – database session and configuration
- `clue/` – clue selection and (future) clue generation helpers
- `quality/` – puzzle quality metrics and validation
- `cli/` – command-line entry points for local use
- `api/` (optional, later) – FastAPI app exposing puzzle generation endpoints

The core engine does **not** depend on FastAPI. The API layer imports and
wraps the engine, not the other way around.

## Database & Storage

We support **SQL databases via SQLAlchemy**, with the following targets:

- **Development / Testing Default:** SQLite
- **Production / Multi-User Deployments:** MySQL

This is controlled by a configurable database URL, for example:

- `sqlite:///./crossword.db`
- `mysql+pymysql://user:password@host:3306/crossword`

### Why SQLite + MySQL?

- SQLite:
  - Zero configuration for contributors.
  - Excellent for local experimentation, unit tests, and CI.
- MySQL:
  - Strong choice for production deployments and multi-user web apps.
  - Widely supported by cloud providers and hosting platforms.

By using SQLAlchemy and Alembic, the schema and queries remain **DB-agnostic**,
so running on SQLite vs MySQL is a configuration choice, not a code change.

### Data Access Layer

We encapsulate database operations behind repository interfaces, e.g.:

- `EntryRepository`
- `ClueRepository`
- `PuzzleRepository`

These abstractions ensure that the core engine depends on interfaces rather
than on raw SQL or a specific database technology.

## Dependencies & Tooling

- **Package / Environment Management:** Standard virtualenv + `pip` (or any tool the
  contributor prefers; `requirements.txt` is provided).
- **ORM:** SQLAlchemy
- **Migrations:** Alembic
- **Testing:** pytest
- **Linting & Formatting:**
  - Ruff (lint)
  - Black (format)
  - MyPy (optional static typing)
- **Continuous Integration:** GitHub Actions (planned)
  - Run tests on each PR (against SQLite by default).
  - Optionally add a CI job that runs tests against MySQL.

## Future Frontend / UI

The initial milestones focus on the engine, CLI, and API. A future milestone
may introduce a web-based UI (e.g., React) that communicates with the FastAPI
backend. This does **not** influence the core engine design, which is kept
framework agnostic.

## Summary of Key Decisions

- Python 3.11+ as the main implementation language.
- Core crossword logic implemented as a standalone library.
- Optional FastAPI layer for HTTP access.
- SQLAlchemy + Alembic for database access and migrations.
- SQLite as the default dev/test database, MySQL as the preferred production DB,
  selectable via configuration.
