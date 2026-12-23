"""Lossless AUTHORS 0.1 reader and credit projections."""

import json
import re
import string
from dataclasses import asdict, dataclass, field
from urllib.parse import urlsplit

VERSION = "0.1"
HEADER = f"# AUTHORS {VERSION}"
ENTRY = re.compile(r"([^<>()]+?)(?: <([^<>()\s]+)>)?(?: \(([^<>()\s]+)\))?")
CONTROL = re.compile(r"[\x00-\x1f\x7f]")


@dataclass
class Author:
    name: str
    email: str | None = None
    url: str | None = None
    kind: str | None = None
    notes: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class Diagnostic:
    line: int
    code: str
    message: str


class InvalidAuthors(ValueError):
    def __init__(self, errors: list[Diagnostic]):
        self.errors = errors
        super().__init__("\n".join(f"{e.line}: {e.code} {e.message}" for e in errors))


@dataclass
class Document:
    source: bytes
    authors: list[Author]
    warnings: list[Diagnostic]

    def to_json(self) -> str:
        return json.dumps(
            {"version": VERSION, "authors": [asdict(a) for a in self.authors]},
            ensure_ascii=False,
            indent=2,
        )

    def markdown(self, *, include_email: bool = False) -> str:
        lines = ["# Authors", ""]
        for author in self.authors:
            label = escape(author.name)
            if author.url:
                label = f"[{label}](<{author.url}>)"
            if include_email and author.email:
                label += " &lt;" + escape(author.email) + "&gt;"
            lines.append(
                "- " + "  \n  ".join([label, *(escape(note.strip()) for note in author.notes)])
            )
        return "\n".join(lines)


def escape(text: str) -> str:
    return "".join("\\" + c if c in string.punctuation else c for c in text)


def valid_url(value: str) -> bool:
    if not value.startswith(("https://", "http://")) or re.search(r"[\s\\<>()]", value):
        return False
    try:
        parts = urlsplit(value)
        return bool(
            parts.hostname
            and parts.username is None
            and not parts.netloc.endswith(":")
            and parts.port != 0
        )
    except ValueError:
        return False


def parse_entry(line: str) -> Author:
    match = ENTRY.fullmatch(line)
    if not match or match[1].strip() != match[1] or not match[1].strip():
        raise ValueError("Expected Name, optionally followed by <email> and (url)")
    name, email, url = match.groups()
    if email and not re.fullmatch(r"[^@]+@[^@]+", email):
        raise ValueError("Expected a single email address inside <...>")
    if name.startswith(("http://", "https://")):
        if url:
            raise ValueError("A profile URL used as the name cannot have a second URL")
        url = name
    if url and not valid_url(url):
        raise ValueError("Use an HTTP(S) profile URL with a host and no credentials")
    return Author(name, email, url)


def parse(source: bytes | str) -> Document:
    """Validate a complete document. Never return partial records on failure."""
    raw = source.encode() if isinstance(source, str) else source
    try:
        lines = raw.decode().replace("\r\n", "\n").split("\n")
    except UnicodeDecodeError as exc:
        number = raw[: exc.start].count(b"\n") + 1
        raise InvalidAuthors([Diagnostic(number, "E001", "Expected UTF-8")]) from exc
    if lines[0] != HEADER:
        raise InvalidAuthors(
            [Diagnostic(1, "E002", f"Expected {HEADER}. Use inspect for other formats.")]
        )
    errors: list[Diagnostic] = []
    doc = Document(raw, [], [])
    current = None
    entries: list[int] = []
    for number, line in enumerate(lines[1:], 2):
        if CONTROL.search(line):
            errors.append(Diagnostic(number, "E003", "Unexpected control character"))
            current = None
        elif line.startswith(("# |", "# @")):
            if current is None:
                errors.append(
                    Diagnostic(number, "E004", "Annotation must immediately follow an entry")
                )
            elif line.startswith("# | ") and line[4:].strip():
                current.notes.append(line[4:])
            elif line in ("# @person", "# @organization") and current.kind is None:
                current.kind = line[3:]
            else:
                errors.append(
                    Diagnostic(number, "E005", "Invalid note or unknown or repeated author kind")
                )
        elif not line.strip(" ") or line.startswith("#"):
            current = None
        else:
            try:
                current = parse_entry(line)
            except ValueError as exc:
                errors.append(Diagnostic(number, "E006", str(exc)))
                current = None
            else:
                entries.append(number)
                doc.authors.append(current)
    if errors:
        raise InvalidAuthors(errors)
    if not entries:
        raise InvalidAuthors([Diagnostic(1, "E007", "Add at least one author")])
    seen = set()
    for number, author in zip(entries, doc.authors, strict=True):
        key = (author.name, author.email, author.url, author.kind, tuple(author.notes))
        if key in seen:
            doc.warnings.append(Diagnostic(number, "W001", "Repeated credit retained"))
        seen.add(key)
    return doc
