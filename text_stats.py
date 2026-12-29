"""Summarize text input with counts and a reading-time estimate."""

from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

VERSION = "0.1.0"
DEFAULT_WORDS_PER_MINUTE = 200

@dataclass(frozen=True)
class TextStats:
    """Summary metrics: counts, paragraph total, and reading-time estimate."""
    words: int
    characters: int
    characters_without_whitespace: int
    lines: int
    paragraphs: int
    reading_minutes: int

def analyze_text(text: str, words_per_minute: int = DEFAULT_WORDS_PER_MINUTE) -> TextStats:
    """Count text metrics and estimate reading minutes at the requested speed."""
    if words_per_minute <= 0:
        raise ValueError("words_per_minute must be greater than zero")

    words = text.split()
    count = len(words)
    paragraphs = 0
    inside_paragraph = False
    for line in text.splitlines():
        has_content = bool(line.strip())
        if has_content and not inside_paragraph:
            paragraphs += 1
        inside_paragraph = has_content

    minutes = (count + words_per_minute - 1) // words_per_minute
    return TextStats(
        words=count,
        characters=len(text),
        characters_without_whitespace=sum(not char.isspace() for char in text),
        lines=len(text.splitlines()),
        paragraphs=paragraphs,
        reading_minutes=minutes,
    )

def main() -> int:
    """Parse arguments, analyze input, and write the requested report."""
    parser = argparse.ArgumentParser(
        description="Count text metrics and estimate reading time."
    )
    parser.add_argument("file", nargs="?", type=Path, help="text file to analyze; reads stdin when omitted")
    parser.add_argument("--encoding", default="utf-8", help="encoding used to decode the input file (default: utf-8)")
    parser.add_argument("--output", type=Path, help="write the report here, creating parent directories as needed")
    parser.add_argument("--words-per-minute", type=int, default=200, help="positive reading speed in words per minute (default: 200)")
    parser.add_argument("--format", choices=("text", "json", "csv"), default="text", help="report format: text, JSON, or CSV (default: text)")
    parser.add_argument("--csv-no-header", action="store_true", help="omit the first row from CSV output")
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    args = parser.parse_args()

    if args.words_per_minute <= 0:
        parser.error("--words-per-minute must be greater than zero")
    if args.csv_no_header and args.format != "csv":
        parser.error("--csv-no-header requires --format csv")
    if args.file and args.output and args.file.resolve() == args.output.resolve():
        parser.error("--output must not overwrite the input file")

    try:
        text = args.file.read_text(encoding=args.encoding) if args.file else sys.stdin.read()
    except (OSError, UnicodeError, LookupError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")

    stats = analyze_text(text, args.words_per_minute)
    if args.format == "json":
        report = json.dumps(asdict(stats), indent=2)
    elif args.format == "csv":
        values = asdict(stats)
        buffer = io.StringIO(newline="")
        writer = csv.writer(buffer)
        if not args.csv_no_header:
            writer.writerow(values.keys())
        writer.writerow(values.values())
        report = buffer.getvalue().rstrip("\r\n")
    else:
        report = "\n".join(
            (
                f"Words: {stats.words}",
                f"Characters: {stats.characters}",
                f"Characters (without whitespace): {stats.characters_without_whitespace}",
                f"Lines: {stats.lines}",
                f"Paragraphs: {stats.paragraphs}",
                f"Estimated reading time: {stats.reading_minutes} min",
            )
        )

    try:
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(report + "\n", encoding="utf-8")
        else:
            print(report)
    except OSError as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
