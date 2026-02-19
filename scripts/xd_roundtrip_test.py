#!/usr/bin/env python3
from __future__ import annotations

import argparse
import difflib
import subprocess
import sys
from pathlib import Path


def normalize_xd(text: str) -> list[str]:
    """
    Normalize XD text to tolerate:
      - Single vs multiple blank lines between blocks
      - Trailing whitespace differences

    IMPORTANT:
      - We do NOT treat '#' as a comment marker, because '#' is a black cell in the grid.
      - Therefore, comment lines (if present) are treated as meaningful and will appear in diffs.
    """
    lines = text.splitlines()

    # Strip trailing whitespace only (preserve leading whitespace verbatim).
    cleaned = [line.rstrip() for line in lines]

    # Collapse multiple blank lines -> single blank line.
    collapsed: list[str] = []
    blank_run = False
    for line in cleaned:
        if line.strip() == "":
            if not blank_run:
                collapsed.append("")
                blank_run = True
        else:
            collapsed.append(line)
            blank_run = False

    def is_clue_line(line: str) -> bool:
        # Lightweight test used to detect an Across/Down boundary around a blank line.
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            return False
        if not (stripped.startswith("A") or stripped.startswith("D")):
            return False
        dot_index = stripped.find(".")
        tilde_index = stripped.rfind("~")
        return dot_index > 1 and tilde_index >= 0

    # Remove a blank line between Across and Down clue blocks (optional in source files).
    squashed: list[str] = []
    idx = 0
    while idx < len(collapsed):
        line = collapsed[idx]
        if (
            line == ""
            and idx > 0
            and idx + 1 < len(collapsed)
            and is_clue_line(collapsed[idx - 1])
            and is_clue_line(collapsed[idx + 1])
            and collapsed[idx - 1].lstrip().startswith("A")
            and collapsed[idx + 1].lstrip().startswith("D")
        ):
            idx += 1
            continue
        squashed.append(line)
        idx += 1

    # Trim leading/trailing blank lines.
    while squashed and squashed[0] == "":
        squashed.pop(0)
    while squashed and squashed[-1] == "":
        squashed.pop()

    return squashed


def format_dir_path(dir_path: Path) -> str:
    # Print paths in a compact, shell-like form for progress output.
    try:
        rel = dir_path.relative_to(Path.cwd())
    except ValueError:
        return dir_path.as_posix()
    rel_str = rel.as_posix()
    return f"./{rel_str}" if rel_str != "." else "."


def roundtrip_with_parse_script(parse_script: Path, xd_file: Path) -> str:
    """
    Invoke scripts/parse_xd.py on xd_file and return stdout as text.
    """
    cmd = [sys.executable, str(parse_script), str(xd_file)]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")

    if proc.returncode != 0:
        stderr = proc.stderr.strip()
        stdout = proc.stdout.strip()
        msg = f"Round-trip failed (exit {proc.returncode})."
        if stderr:
            msg += f"\nSTDERR:\n{stderr}"
        if stdout:
            msg += f"\nSTDOUT:\n{stdout}"
        raise RuntimeError(msg)

    return proc.stdout


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Recursively round-trip .xd files and report meaningful diffs."
    )
    parser.add_argument(
        "root_dir",
        help="Directory containing .xd files (recursively).",
    )
    parser.add_argument(
        "--parse-script",
        default="scripts/parse_xd.py",
        help="Path to the round-trip script that parses and prints an .xd file (default: scripts/parse_xd.py).",
    )
    parser.add_argument(
        "--show-ok-names",
        action="store_true",
        help="If set, print each file name even when OK (otherwise prints '.' for OK files).",
    )
    parser.add_argument(
        "--show-dirs",
        action="store_true",
        help="If set, print the directories that contain .xd files before processing.",
    )
    args = parser.parse_args(argv)

    root = Path(args.root_dir)
    if not root.exists() or not root.is_dir():
        print(f"Error: not a directory: {root}", file=sys.stderr)
        return 2

    parse_script = Path(args.parse_script)
    if not parse_script.exists():
        print(f"Error: parse script not found: {parse_script}", file=sys.stderr)
        return 2

    xd_files = sorted(root.rglob("*.xd"))
    if not xd_files:
        print("No .xd files found.")
        return 0

    any_failures = False
    current_dir: Path | None = None
    line_open = False

    for xd_path in xd_files:
        if args.show_dirs and xd_path.parent != current_dir:
            if line_open:
                print()
                line_open = False
            print(format_dir_path(xd_path.parent))
            current_dir = xd_path.parent

        try:
            original = xd_path.read_text(encoding="utf-8", errors="replace")
            emitted = roundtrip_with_parse_script(parse_script, xd_path)

            norm_in = normalize_xd(original)
            norm_out = normalize_xd(emitted)

            if norm_in == norm_out:
                if args.show_ok_names:
                    if line_open:
                        print()
                        line_open = False
                    print(xd_path.name)
                else:
                    print(".", end="", flush=True)
                    line_open = True
                continue

            any_failures = True
            if line_open:
                print()
                line_open = False
            print(xd_path.name)
            diff = difflib.unified_diff(
                norm_in,
                norm_out,
                fromfile="input(normalized)",
                tofile="output(normalized)",
                lineterm="",
            )
            for line in diff:
                print(line)

        except Exception as e:
            any_failures = True
            if line_open:
                print()
                line_open = False
            print(xd_path.name)
            print(f"ERROR: {e}")

    if not args.show_ok_names and line_open:
        print()  # newline after dots

    return 1 if any_failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
