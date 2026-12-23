import json
from html.parser import HTMLParser
import subprocess
import sys
from pathlib import Path

import pytest

from keepanauthorsfile import InvalidAuthors, parse
from keepanauthorsfile.__main__ import inspect_lines, suggestions

HEADER = "# AUTHORS 0.1\n"
ROOT = Path(__file__).resolve().parents[1]


def test_published_examples():
    parse((ROOT / "AUTHORS").read_bytes())
    for path in ("README.md", "docs/authors-design.md"):
        sample = (ROOT / path).read_text(encoding="utf8").split("```text\n")[1].split("```")[0]
        assert parse(sample).authors[-1].kind == "organization"

    class Template(HTMLParser):
        active = False
        sample = ""

        def handle_starttag(self, tag, attrs):
            self.active = ("id", "template") in attrs

        def handle_endtag(self, tag):
            self.active = False

        def handle_data(self, data):
            if self.active:
                self.sample += data

    page = Template()
    page.feed((ROOT / "docs/index.html").read_text(encoding="utf8"))
    assert len(parse(page.sample).authors) == 3


def test_profiles():
    data = (
        (
            HEADER + "# Policy\n\n雪\n# @person\n# | Design\n# | Docs\n"
            "@me@social.example\nhttps://stackoverflow.com/users/12345\n"
            "Group <web@example.org> (https://example.org)\n# @organization\n"
            "p (http://example.org)\nq <q@example.org>"
        )
        .replace("\n", "\r\n")
        .encode()
    )
    doc = parse(data)
    assert doc.source == data
    rows = json.loads(doc.to_json())["authors"]
    assert rows[0] == dict(name="雪", notes=["Design", "Docs"], kind="person", url=None, email=None)
    assert rows[1]["name"] == "@me@social.example"
    assert rows[1]["kind"] is None
    assert rows[2]["url"] == rows[2]["name"] == "https://stackoverflow.com/users/12345"
    assert rows[3]["kind"] == "organization"
    assert rows[4]["url"] == "http://example.org"
    assert rows[5]["email"] == "q@example.org"
    assert "web@example.org" not in doc.markdown()
    assert "web" in doc.markdown(include_email=True)


@pytest.mark.parametrize(
    ("body", "code"),
    [
        ("# policy", "E007"),
        ("a\tb", "E003"),
        ("a\rb", "E003"),
        ("# | x", "E004"),
        ("A\n\n# @person", "E004"),
        ("A\n# c\n# | x", "E004"),
        ("A\n# @person\n# @organization", "E005"),
        ("A\n# | ", "E005"),
        ("A\n# @model", "E005"),
        *[
            (line, "E006")
            for line in [
                " A",
                "A ",
                "<a@b>",
                "A <a>",
                "A <a@@b>",
                "A <a@b",
                "A  (https://a)",
                "A (javascript:msg)",
                "A (https://)",
                "https://a:b@example.org",
                "https://host:bad",
                "https://host (https://example.org)",
                "A (alias)",
            ]
        ],
    ],
)
def test_invalid(body, code):
    with pytest.raises(InvalidAuthors) as error:
        parse(HEADER + body)
    assert error.value.errors[0].code == code


def test_duplicates():
    doc = parse(HEADER + "Sam\nSam\nSam (https://example.org)")
    assert len(doc.authors) == 3
    assert [(w.line, w.code) for w in doc.warnings] == [(3, "W001")]


def test_escape():
    md = parse(HEADER + "[link]\n# | <script> **bold**").markdown()
    assert "<script>" not in md and "**bold**" not in md and "[link]" not in md


def test_inspect():
    rows = ["Prose", "", "* Ada -- Docs", "- [A](https://a)", "A <https://a>", "X <a@b> **R**"]
    report = inspect_lines("\n".join(rows).encode()).splitlines()
    assert len(report) == len(rows)
    for line, source in zip(report, rows, strict=True):
        assert line.endswith(source)
    assert "described credit" in report[2] and "review" in report[-1]


def cli(tmp_path, *args):
    return subprocess.run(
        [sys.executable, "-m", "keepanauthorsfile", *args, str(tmp_path / "AUTHORS")],
        cwd=ROOT,
        capture_output=True,
        encoding="utf8",
    )


def test_cli(tmp_path):
    assert cli(tmp_path, "check").returncode == 2
    assert cli(tmp_path, "init", "--name", "雪").returncode == 0
    assert cli(tmp_path, "init", "--name", "Other").returncode == 2
    assert cli(tmp_path, "check").returncode == 0
    assert json.loads(cli(tmp_path, "export").stdout)["authors"][0]["name"] == "雪"
    assert "雪" in cli(tmp_path, "render").stdout
    assert "雪" in cli(tmp_path, "inspect").stdout
    for raw, code in [
        (b"# AUTHORS 9\nA", "1: E002"),
        (b"# AUTHORS 0.1\nA\n\xff", "3: E001"),
        (b"# AUTHORS 0.1\nA\nB <bad>", "3: E006"),
    ]:
        (tmp_path / "AUTHORS").write_bytes(raw)
        result = cli(tmp_path, "export")
        assert result.returncode == 1 and not result.stdout and code in result.stderr


def test_git(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    def git(*args):
        subprocess.run(
            [
                "git",
                "-c",
                "user.name=Alice",
                "-c",
                "user.email=a@example.org",
                "-c",
                "commit.gpgsign=false",
                *args,
            ],
            check=True,
        )

    git("init", "-q")
    git("commit", "--allow-empty", "-m", "start")
    git("commit", "--allow-empty", "-m", "docs", "-m", "Co-authored-by: Bee <bee@example.org>")
    Path(".mailmap").write_text("B <bee@example.org>\n")
    assert suggestions({"Alice"}, "HEAD~1") == "B"
    assert suggestions(set(), "HEAD") == ""
