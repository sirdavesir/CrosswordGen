# System Requirements

This document describes the functional and non-functional requirements for
the Crossword Generator system.

## 1. Functional Requirements

### 1.1 Wordlist & Clue Management

- The system shall import and store wordlists containing:
  - The answer text (word or phrase).
  - Optional metadata (frequency, part of speech, tags).
- The system shall import and store clue data, including:
  - Answer text.
  - Clue text.
  - Optional metadata (source, date, difficulty).
- The system shall provide APIs to:
  - Add, update, and query entries.
  - Add, update, and query clues for a given entry.

### 1.2 Puzzle Configuration

- The system shall allow configuring puzzle parameters, such as:
  - Grid size (e.g., 15×15, 21×21).
  - Symmetry requirements (e.g., rotational 180°).
  - Minimum word length (default: 3).
  - Maximum black-square percentage.
- The system shall allow specifying theme constraints, such as:
  - A set of theme entries (answers).
  - Optional positions or pattern constraints for theme entries.

### 1.3 Puzzle Generation

- The system shall generate a filled crossword grid given a configuration and
  a wordlist.
- The generation process shall:
  - Respect symmetry and structural constraints.
  - Avoid illegal patterns (e.g., isolated cells, 2-letter entries).
  - Attempt to maximize overall fill quality according to defined metrics.
- The system shall allow deterministic generation with a given random seed.

### 1.4 Clue Assignment

- For each filled puzzle, the system shall assign clues by:
  - Retrieving appropriate clues from the clue database where available.
  - Optionally generating placeholder clues where none exist.
- The system shall support different difficulty profiles (e.g., easy, medium,
  hard) by selecting clues of appropriate difficulty.

### 1.5 Export & Integration

- The system shall provide an internal representation of a puzzle including:
  - Grid cells, numbering, and entries.
  - Across and down clue lists.
- The system shall export puzzles in at least:
  - The XD format suitable for programmatic and human consumption.
- Future requirement: export to additional formats (PDF, .puz, etc.).

### 1.6 Command-Line Interface (CLI)

- The system shall provide CLI commands to:
  - Generate a puzzle from a configuration file or CLI arguments.
  - Export the result to XD.
  - In the future, additional commands for analyzing or scoring puzzles.

## 2. Non-Functional Requirements

### 2.1 Performance

- The system should generate a typical 15×15 puzzle within a reasonable
  time on modern hardware (exact targets to be refined as the engine evolves).
- Performance-critical sections should be designed so they can be optimized
  or replaced without affecting high-level APIs.

### 2.2 Extensibility

- The system shall allow new:
  - Quality metrics.
  - Heuristics and scoring functions.
  - Data sources (wordlists, clues).
- The internal APIs should be documented and stable enough for extension by
  external contributors.

### 2.3 Reliability & Testability

- Core algorithms shall be covered by unit tests.
- Integration tests shall verify end-to-end generation workflows.
- Where randomness is involved, tests shall rely on deterministic seeds.

### 2.4 Portability

- The system shall run on major platforms:
  - Linux
  - macOS
  - Windows
- The system shall only depend on widely available Python packages.

### 2.5 Security

- For local and offline use, security concerns are minimal.
- If and when an HTTP API is exposed, best practices for input validation and
  basic API security (rate limiting, logging) shall be considered.
