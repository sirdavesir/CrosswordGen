# Crossword Generator

A work-in-progress, NYT/LA Times–style crossword puzzle generation engine,
designed for high-quality themed puzzles and collaborative development on GitHub.

## Project Goals

- Generate American-style crosswords (e.g., 15×15 daily, 21×21 Sunday).
- Support themed puzzles with symmetric theme entry placement.
- Prioritize fill quality: minimize obscurities, abbreviations, and "crosswordese".
- Provide a clean Python API, CLI tools, and an optional HTTP API.
- Support both local single-user workflows and multi-user web deployment.

## Getting Started (Development)

1. Ensure you have **Python 3.11+** installed.
2. (Optional) Create and activate a virtual environment.
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Run tests to verify the setup:

   ```bash
   pytest
   ```

5. Try the example CLI command:

   ```bash
   python -m crosswordgen.cli.main --help
   ```

## Repository Structure

- `src/crosswordgen/` – main Python package
  - `core/` – grid representation, fill engine, theme logic
  - `data/` – database models and repositories
  - `db/` – database session and configuration
  - `clue/` – clue selection and validation
  - `quality/` – puzzle quality metrics
  - `cli/` – command-line tools
  - `api/` – optional FastAPI app (future)
- `docs/` – architecture, requirements, and usage documentation
- `tests/` – unit and integration tests

## Status

This repository currently contains a **skeleton implementation**:
basic module layout, database models, and stubs for the core engine,
clue system, and quality metrics. The next steps are to refine the
requirements, flesh out the algorithms, and iteratively improve puzzle
quality.

## License

This project is provided under the MIT License (see `LICENSE`).
