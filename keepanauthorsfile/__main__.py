"""Command-line interface for Keep an AUTHORS File."""

import argparse
import re
import subprocess
import sys
from pathlib import Path

from .core import HEADER, InvalidAuthors, parse, parse_entry


def inspect_lines(data: bytes) -> str:
    """Account for every source line, keeping ambiguous text for review."""
    report = []
    for i, line in enumerate(data.decode().splitlines(), 1):
        text = line.strip()
        if not text:
            label = "blank"
        elif text.startswith("#"):
            label = "heading/comment"
        elif re.fullmatch(r"[-*] \[.+\]\(https?://\S+\)", text):
            label = "linked profile"
        elif re.fullmatch(r"[-*] .+ -- .+", text):
            label = "described credit"
        elif re.search(r"<https?://[^>]+>", text):
            label = "angle link"
        elif text.startswith(("- ", "* ")):
            label = "list item"
        else:
            try:
                entry = parse_entry(text)
            except ValueError:
                label = "review"
            else:
                label = "contact candidate" if entry.email or entry.url else "name or prose"
        report.append(f"{i:4}  {label:18} {line}")
    return "\n".join(report)


def suggestions(names: set[str], since: str | None) -> str:
    revision = "HEAD"
    if since:
        commit = subprocess.check_output(
            ["git", "rev-parse", "--verify", "--end-of-options", since + "^{commit}"],
            encoding="ascii",
        ).strip()
        revision = f"{commit}..HEAD"
    result = subprocess.check_output(
        [
            "git",
            "shortlog",
            "-s",
            "--group=author",
            "--group=trailer:co-authored-by",
            revision,
            "--",
        ],
        encoding="utf-8",
    )
    candidates = set()
    for row in result.splitlines():
        _, _, name = row.partition("\t")
        name = name.strip()
        if name and name not in names and "@" not in name.lstrip("@"):
            candidates.add(name)
    return "\n".join(sorted(candidates))


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        prog="authors", description="Create, check and publish software authorship credits"
    )
    commands = parser.add_subparsers(required=True, dest="action")
    init = commands.add_parser("init", help="Create a new file without overwriting anything")
    init.add_argument("--name", required=True, help="First public name, handle or profile URL")
    check = commands.add_parser("check", help="Validate an AUTHORS file offline")
    export = commands.add_parser("export", help="Write JSON including any public emails")
    export.add_argument("--format", choices=["json"], default="json")
    render = commands.add_parser("render", help="Write a Markdown list")
    render.add_argument("--format", choices=["markdown"], default="markdown")
    render.add_argument("--include-email", action="store_true")
    inspect = commands.add_parser("inspect", help="Annotate legacy lines locally for manual review")
    suggest = commands.add_parser("suggest", help="List unmatched Git names for review")
    suggest.add_argument("--since", metavar="REV")
    for command in [init, check, export, render, inspect, suggest]:
        command.add_argument("file", type=Path, nargs="?", default=Path("AUTHORS"))
    args = parser.parse_args()
    path = args.file
    try:
        if args.action == "init":
            if "\n" in args.name or "\r" in args.name:
                parser.error("Supply one name")
            source = f"{HEADER}\n# We list people and organizations who authored this project.\n\n{args.name}\n"
            doc = parse(source)
            if doc.authors[0].name != args.name:
                parser.error("Supply a name, handle or URL without additional fields")
            with path.open("xb") as output:
                output.write(doc.source)
            return 0
        data = path.read_bytes()
        if args.action == "inspect":
            print(inspect_lines(data))
            return 0
        doc = parse(data)
        for warning in doc.warnings:
            print(f"{path}:{warning.line}: {warning.code} {warning.message}", file=sys.stderr)
        if args.action == "check":
            print(f"{path}: {len(doc.authors)} credits")
        elif args.action == "export":
            print(doc.to_json())
        elif args.action == "render":
            print(doc.markdown(include_email=args.include_email))
        elif args.action == "suggest":
            result = suggestions({a.name for a in doc.authors}, args.since)
            if result:
                print(result)
    except InvalidAuthors as exc:
        for error in exc.errors:
            print(f"{path}:{error.line}: {error.code} {error.message}", file=sys.stderr)
        return 1
    except (OSError, UnicodeError, subprocess.CalledProcessError) as exc:
        print(f"authors: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
