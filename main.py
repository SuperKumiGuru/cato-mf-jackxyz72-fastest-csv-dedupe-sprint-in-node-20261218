#!/usr/bin/env python3
# Single-pass CSV dedup: header once, exact duplicate data rows removed via set-backed streaming, stdlib only.
"""Fast, single-pass CSV dedupe — stdlib only, zero dependencies."""

import os
import sys


def find_io():
    """Return (input_path, output_path) from env vars or auto-discovery."""
    inp = os.environ.get("INPUT_FILE") or os.environ.get("INPUT_PATH")
    out = os.environ.get("OUTPUT_FILE") or os.environ.get("OUTPUT_PATH")
    if inp and out:
        return inp, out

    input_dir = "/input"
    output_dir = "/output"
    candidates = sorted(
        f for f in os.listdir(input_dir) if f.endswith(".in")
    )
    if not candidates:
        return None, None
    base = candidates[0][:-3]  # strip ".in"
    inp = os.path.join(input_dir, candidates[0])
    out = os.path.join(output_dir, base + ".out")
    return inp, out


def dedupe_csv(in_path, out_path):
    """Read CSV, write with exact duplicate data rows removed.

    Rules: header once unchanged, data-row equality via whole-line string
    comparison, trailing blank lines silently ignored, every line newline-terminated.
    Single-pass: opens file once, reads header, then streams rest into set-backed dedupe.
    """
    os.makedirs(os.path.dirname(out_path or "."), exist_ok=True)
    with open(in_path, "r", newline="", encoding="utf-8") as fin:
        row_iter = iter(fin)

        # Read & write header once
        first = next(row_iter, None)
        if first is None:
            # Empty input → nothing to write
            with open(out_path, "w", newline="", encoding="utf-8"):
                pass
            return

        out_header = first if first.endswith("\n") else first + "\n"

        seen = {first.rstrip("\n").rstrip("\r\n")}  # normalised (stripped) lines are dedupe keys
        with open(out_path, "w", newline="", encoding="utf-8") as fout:
            fout.write(out_header)
            for row in row_iter:
                stripped = row.rstrip("\n").rstrip("\r\n")
                if not stripped:
                    continue
                if stripped not in seen:
                    seen.add(stripped)
                    # Always emit with trailing newline
                    fout.write(stripped + "\n")


def write_entry():
    """Write the judged artifact — description of the entry."""
    entry_text = (
        "Single-pass CSV dedupe using Python stdlib. "
        "Reads /input/<id>.in line-by-line, tracks seen rows in an "
        "in-memory set for O(1) duplicate checks, preserves header and "
        "relative order. Ignores trailing blank lines. Writes to "
        "/output/<id>.out. Zero dependencies."
    )
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as f:
        f.write(entry_text)


def main():
    in_path, out_path = find_io()
    write_entry()
    if in_path is None or out_path is None:
        return
    dedupe_csv(in_path, out_path)


if __name__ == "__main__":
    main()
