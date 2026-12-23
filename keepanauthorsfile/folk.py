"""Deterministic, line-oriented import of explicitly marked credits."""

import json
import re
from dataclasses import asdict, dataclass

from .core import CONTROL, HEADER, Author, parse, parse_entry, valid_url

DIALECTS = ("auto", "plain", "git", "npm", "markdown", "rst", "django", "pygments", "obfuscated")
BULLET = re.compile(r"^[-*+]\s+")
HANDLE = re.compile(r"@[\w.-]+(?:@[\w.-]+)?")
LABEL = re.compile(r"[\w@][\w@.'’& +\-]*")
LINK = re.compile(r"\[([^\[\]]+)\]\((https?://[^\s()]+)\)")
ANGLE = re.compile(r"([^<>]+?)\s+<(https?://[^<>\s]+)>")
HIDDEN = re.compile(
    r"([^<>]+?)\s+<([\w.+-]+\s+(?:at|_at_|\[at\]|\(at\))\s+[\w.-]+(?:\s+(?:dot|_dot_|\[dot\]|\(dot\))\s+[\w-]+)*)>",
    re.I,
)
RST = re.compile(r"(?:(.+?)\s+)?\x60([^\x60<>]+?)\s+<(https?://[^\s<>]+)>\x60_\.?")
RULE = re.compile(r"([=\-~^\x60])\1{2,}")
NOTICE = re.compile(r"(?:copyright\b|license\b|spdx-|©)", re.I)


@dataclass(frozen=True)
class Line:
    number: int
    raw: str
    syntax: str
    author: Author | None = None
    reason: str = ""


@dataclass
class ImportResult:
    lines: list[Line]

    @property
    def authors(self) -> list[Author]:
        return [line.author for line in self.lines if line.author is not None]

    @property
    def review(self) -> list[Line]:
        return [line for line in self.lines if line.syntax == "review"]

    @property
    def dialect(self) -> str:
        kinds = {line.syntax for line in self.lines if line.author}
        if len(kinds) == 1:
            return next(iter(kinds))
        return "mixed" if kinds else "unknown"

    def to_json(self) -> str:
        return json.dumps(
            {"dialect": self.dialect, "lines": [asdict(line) for line in self.lines]},
            ensure_ascii=False,
            indent=2,
        )

    def to_authors(self) -> str:
        """Return a validated draft only when every non-comment line is understood."""
        if self.review or not self.authors:
            raise ValueError("Review unresolved lines or supply a list with at least one credit")
        output = [HEADER]
        for line in self.lines:
            author = line.author
            if author is None:
                output.append("# Source: " + line.raw.strip() if line.raw.strip() else "")
                continue
            output.append(_entry(author))
        draft = "\n".join(output) + "\n"
        if parse(draft).authors != self.authors:
            raise ValueError("Conversion changed the credits")
        return draft


def _entry(author: Author) -> str:
    entry = author.name
    if author.email:
        entry += f" <{author.email}>"
    if author.url and author.url != author.name:
        entry += f" ({author.url})"
    return "\n".join([entry, *("# | " + note for note in author.notes)])


def _credit(text: str, plain: bool) -> tuple[str, Author] | None:
    bullet = BULLET.match(text)
    body = text[bullet.end() :] if bullet else text
    if NOTICE.match(body) or body.startswith("#") or body.endswith(" --"):
        return None
    if match := LINK.fullmatch(body):
        return "markdown", Author(match[1], url=match[2])
    if match := RST.fullmatch(body):
        prefix, label, url = match.groups()
        author = parse_entry(prefix or label)
        if author.url or (prefix and not HANDLE.fullmatch(label)):
            return None
        author.url = url
        if prefix:
            author.notes.append(label)
        return "rst", author
    if match := ANGLE.fullmatch(body):
        return "django", Author(match[1], url=match[2])
    if match := HIDDEN.fullmatch(body.removeprefix("-")):
        return "obfuscated", Author(match[1], notes=[f"Contact as written: <{match[2]}>"])
    if bullet and " -- " in body:
        label, note = body.split(" -- ", 1)
        if note.strip() and LABEL.fullmatch(label):
            return "pygments", Author(label, notes=[note])
        return None
    if HANDLE.fullmatch(body) or valid_url(body):
        return ("markdown" if bullet else "plain"), parse_entry(body)
    author = parse_entry(body)
    if author.email or author.url:
        if not LABEL.fullmatch(author.name) or " -- " in author.name:
            return None
        return ("npm" if author.url else "git"), author
    if (
        (bullet or plain)
        and LABEL.fullmatch(body)
        and " -- " not in body
        and not body.endswith(".")
    ):
        return ("markdown" if bullet else "plain"), author
    return None


def _recognize(number: int, raw: str, dialect: str) -> Line:
    try:
        match = _credit(raw.strip(), dialect == "plain")
        if match:
            syntax, author = match
            if dialect not in ("auto", syntax) and (dialect, syntax) != ("npm", "git"):
                return Line(number, raw, "review", reason=f"Found {syntax}, expected {dialect}")
            if parse(HEADER + "\n" + _entry(author)).authors == [author]:
                return Line(number, raw, syntax, author)
    except ValueError:
        # Unsupported contact fields and invalid draft syntax stay in the report.
        pass
    return Line(number, raw, "review", reason="Unrecognized or ambiguous syntax")


def import_authors(data: bytes | str, *, dialect: str = "auto") -> ImportResult:
    """Read UTF-8 contents. Only explicit plain mode accepts unmarked labels."""
    if dialect not in DIALECTS:
        raise ValueError(f"Unknown dialect: {dialect}")
    text = data.decode() if isinstance(data, bytes) else data
    rows = text.splitlines()
    lines = []
    for i, raw in enumerate(rows, 1):
        body = raw.strip()
        if not body:
            line = Line(i, raw, "blank")
        elif CONTROL.search(body):
            line = Line(i, raw, "review", reason="Control character in source")
        elif body.startswith(("# AUTHORS ", "# |", "# @")):
            line = Line(i, raw, "review", reason="Use check for versioned AUTHORS files")
        elif (
            body.startswith("#")
            or RULE.fullmatch(body)
            or (i < len(rows) and LABEL.fullmatch(body) and RULE.fullmatch(rows[i].strip()))
        ):
            line = Line(i, raw, "heading/comment")
        else:
            line = _recognize(i, raw, dialect)
        lines.append(line)
    return ImportResult(lines)


def sniff(data: bytes | str) -> str:
    return import_authors(data).dialect
