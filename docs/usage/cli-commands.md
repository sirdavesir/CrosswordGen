# CLI Commands (Draft)

The CLI is in an early stage and currently provides a basic entry point for
experimentation.

## Basic Usage

From the project root (after installing dependencies):

```bash
python -m crosswordgen.cli.main --help
```

Example (planned behavior):

```bash
python -m crosswordgen.cli.main generate --size 15x15 --output puzzle.json
```

As the project evolves, this document will be updated with:
- Detailed command descriptions.
- Configuration file formats.
- Examples for theme-based generation and quality analysis.
