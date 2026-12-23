"""Command-line interface for Keep an AUTHORS File."""

import argparse
import subprocess
import sys
from pathlib import Path

from .core import HEADER, InvalidAuthors, parse
from .folk import DIALECTS, import_authors


def inspect_lines(data: bytes) -> str:
    """Account for every source line, keeping ambiguous text for review."""
    return "\n".join(
        f"{line.number:4}  {line.syntax:18} {line.raw}" for line in import_authors(data).lines
    )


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
    detect = commands.add_parser("detect", help="Identify structured credit syntax")
    convert = commands.add_parser("import", help="Convert structured credits to an AUTHORS draft")
    convert.add_argument("--dialect", choices=DIALECTS, default="auto")
    convert.add_argument("--format", choices=["authors", "json"], default="authors")
    convert.add_argument("--report", action="store_true", help="Print accounting to stderr")
    convert.add_argument("--dry-run", action="store_true", help="Report without emitting a draft")
    suggest = commands.add_parser("suggest", help="List unmatched Git names for review")
    suggest.add_argument("--since", metavar="REV")
    for command in [init, check, export, render, inspect, detect, convert, suggest]:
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
        if args.action in ("import", "detect"):
            result = import_authors(data, dialect=getattr(args, "dialect", "auto"))
            if args.action == "detect":
                print(result.dialect)
                return 0
            blocked = bool(result.review or not result.authors)
            if args.report or args.dry_run or blocked:
                print(
                    f"{result.dialect}: {len(result.authors)} credits, "
                    f"{len(result.review)} for review, {len(result.lines)} lines",
                    file=sys.stderr,
                )
                for item in result.review:
                    print(f"{path}:{item.number}: {item.reason}", file=sys.stderr)
            if args.dry_run:
                return int(blocked)
            if args.format == "json":
                print(result.to_json())
                return 0
            if blocked:
                return 1
            print(result.to_authors(), end="")
            return 0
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
            names = suggestions({a.name for a in doc.authors}, args.since)
            if names:
                print(names)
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
