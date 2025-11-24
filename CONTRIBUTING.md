# Contributing

Thanks for your interest in contributing to the Crossword Generator project!

## Workflow

- Fork the repository and create a feature branch:
  - `feature/<short-description>`
  - `bugfix/<short-description>`
  - `docs/<short-description>`
- Keep pull requests focused and reasonably small.
- Write tests for new functionality.
- Ensure all tests and linters pass before opening a PR.

## Development Setup

1. Create and activate a Python 3.11+ virtual environment.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Run tests:

   ```bash
   pytest
   ```

4. Run linters/formatters (optional but encouraged):

   ```bash
   black src tests
   ruff src tests
   ```

## Code Style

- Follow PEP 8 as enforced by `black` and `ruff`.
- Use type hints where practical.
- Keep modules focused and small.

## Testing

- Put unit tests under `tests/`.
- Use descriptive test names, e.g. `test_fill_engine_respects_min_word_length`.

## Architecture Notes

- The **core logic** (grid, fill engine, quality metrics) lives under `src/crosswordgen/core`.
- The **data layer** (ORM models, repositories, sessions) lives under `src/crosswordgen/data` and `src/crosswordgen/db`.
- The **API** and **CLI** layers are thin wrappers around the core.

For bigger design decisions, please open a GitHub issue first so we can
discuss them before implementation.
