import json
import subprocess
import sys
from pathlib import Path

import pytest

from keepanauthorsfile import import_authors, parse, sniff

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.mark.parametrize(
    ("file", "syntax", "names"),
    [
        ("rich/CONTRIBUTORS.md", "markdown", ["Patrick Arminio", "Gregory Beauregard"]),
        ("jquery/AUTHORS.txt", "git", ["John Resig", "Gilles van den Hoven"]),
    ],
)
def test_mit_credits(file, syntax, names):
    data = (FIXTURES / file).read_bytes()
    assert sniff(data) == syntax
    result = import_authors(data, dialect=syntax)
    assert [a.name for a in result.authors] == names
    assert parse(result.to_authors()).authors == result.authors
    assert all(a.email if syntax == "git" else a.url for a in result.authors)


def test_mixed():
    result = import_authors((FIXTURES / "mixed.txt").read_bytes())
    assert result.dialect == "mixed"
    authors = parse(result.to_authors()).authors
    assert len(authors) == 9
    assert authors[0].email == "ren@example.org" and authors[0].url == "https://example.org/ren"
    assert authors[1].name == "@orbit@social.example"
    assert authors[2].name == authors[2].url
    assert authors[3].name == "山田"
    assert authors[4].url == "https://example.org/sky"
    assert authors[5].url == "https://example.org/luz" and authors[5].email is None
    assert authors[6].notes == ["Parser and lexer"]
    assert authors[7].notes == ["@jo"]
    assert authors[8].email is None and "ira _at_ example.org" in authors[8].notes[0]


@pytest.mark.parametrize(
    "address",
    [
        "a at example dot org",
        "a [at] example [dot] org",
        "a (at) example.org",
        "a _at_ example.org",
    ],
)
def test_obfuscated(address):
    result = import_authors(f"Jane <{address}>", dialect="obfuscated")
    assert result.authors[0].email is None
    assert address in result.to_authors() and "a@example.org" not in result.to_authors()


@pytest.mark.parametrize(
    "source",
    [
        "Jane and Bob wrote it.",
        "Originally written by Rae.",
        "A <a@b> **R**",
        "Copyright 2026 Sky <sky@example.org>",
        "A <bad>",
        "[a](javascript:x)",
        "A <https://>",
        "- [a](https://u:p@example.org)",
        "A <a@b> and B <b@c>",
        "Jane Doe",
        "Thanks to everybody",
        "* Rae --",
        "# AUTHORS 0.1",
        "# | description",
        "- Some prose.",
        "- A <a@b> `@a <https://example.org>`_, maintainer",
    ],
)
def test_no_partial_conversion(source):
    raw = "@ren\r\n\r\n" + source
    result = import_authors(raw)
    assert [line.number for line in result.review] == [3]
    assert [line["raw"] for line in json.loads(result.to_json())["lines"]] == raw.splitlines()
    with pytest.raises(ValueError):
        result.to_authors()


def test_plain_override():
    text = "Original authors\n================\n\nRen Ito\nRen Ito"
    assert sniff(text) == "unknown"
    draft = import_authors(text, dialect="plain").to_authors()
    assert "Original authors" in draft
    assert [a.name for a in parse(draft).authors] == ["Ren Ito", "Ren Ito"]
    assert import_authors("@ren", dialect="rst").review
    with pytest.raises(ValueError):
        import_authors("test", dialect="bad")
    with pytest.raises(ValueError):
        import_authors("# no credits").to_authors()


def test_rst():
    data = "Authors\n-------\n- Ren <r@example.org> `@ren <https://example.org/r>`_.\n`Sky <https://example.org/s>`_"
    r = import_authors(data, dialect="rst")
    assert r.authors[0].email == "r@example.org" and r.authors[1].name == "Sky"
    assert parse(r.to_authors()).authors == r.authors


def test_cli(tmp_path):
    path = tmp_path / "AUTHORS.md"

    def run(*args):
        return subprocess.run(
            [sys.executable, "-m", "keepanauthorsfile", *args, str(path)],
            capture_output=True,
            encoding="utf8",
        )

    path.write_text("- [A](https://example.org)")
    assert run("detect").stdout.strip() == "markdown"
    assert run("import", "--dry-run").returncode == 0
    assert parse(run("import", "--report").stdout).authors[0].name == "A"
    original = b"@sky\nA sentence."
    path.write_bytes(original)
    bad = run("import")
    assert bad.returncode == 1 and not bad.stdout and ":2:" in bad.stderr
    report = run("import", "--format", "json")
    assert report.returncode == 0 and json.loads(report.stdout)["lines"][1]["syntax"] == "review"
    assert path.read_bytes() == original
