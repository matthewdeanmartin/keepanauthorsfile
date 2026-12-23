# Keep an AUTHORS File

A plain text AUTHORS file format, Python parser and command-line toolkit for
software authorship, public contact information and attribution.

[Read the draft specification](docs/authors-design.md) ·
[Example AUTHORS](AUTHORS) · [Generator record](GENERATORS.md)

## AUTHORS file example

Create `AUTHORS` at the project root. Write your inclusion policy in a comment.
Use a chosen name, pseudonym, organization, handle or profile URL.

```text
# AUTHORS 0.1
# We credit authors of the software and its documentation.

Ren Ito
# | Designed the parser.
@luz@social.example
# | Translated the guide.
https://stackoverflow.com/users/12345
Orbit Studio <team@example.org> (https://example.org)
# @organization
```

No email or account is required. Attach a profile URL to disambiguate handles
across services. Keep the person's chosen spelling. Only publish contact
details they intend to share. For credit changes in this project, submit a
patch or contact the project author listed in `pyproject.toml`.

Explain any copyright attribution policy in the file. Preserve source notices
and license information separately. Listing a name makes no determination of
rights. Use THANKS for acknowledgments and optionally GENERATORS.md for AI
models and other tooling.

## Install and use the CLI

From this checkout with Python 3.13 or later, run `python -m pip install .`.
The toolkit uses only the standard library. Git is needed for suggestions.

```sh
# In a new project
authors init --name "@luz"
authors check
authors export > authors.json
authors render > credits.md
```

Each command accepts a path, defaulting to `AUTHORS`. Only init creates a
source file and it refuses to overwrite. JSON includes public emails.
Markdown hides the email field unless you pass `--include-email`. Names and
free-text notes remain public in both formats. Check exits with 0 for success,
1 for invalid files and 2 for usage or I/O failures.

## Review existing credits

Use the [import guide](docs/guide/import.md) for plain lists, handles,
Markdown, Git and npm contacts, simple RST links, Django-style URLs,
Pygments descriptions and obfuscated contacts.

```sh
authors detect CONTRIBUTORS.md
authors import CONTRIBUTORS.md --dry-run
authors import CONTRIBUTORS.md --format json > review.json
authors import CONTRIBUTORS.md --report > AUTHORS.draft
```

Use a fresh destination. Shell redirection can truncate an existing file.
Unresolved lines block draft generation. The JSON report preserves original
lines and may include personal information. Bare labels require
`--dialect plain` on a verified names-only list. The importer performs
no natural language processing or identity lookups.

- `authors inspect AUTHORS.md` labels each source line for human review,
  including original text and contact details. Run it locally. Preserve prose,
  aliases, intentional obfuscation and license annotations when migrating.
- `authors suggest --since v1.0` lists unmatched Git author and co-author
  names since a revision. Omit the flag for all history reachable from HEAD.
  It uses Git's mailmap and exact display-name comparisons. Check aliases,
  bots and people missing from Git before editing the file.

## Python API

```python
from pathlib import Path
from keepanauthorsfile import parse

doc = parse(Path("AUTHORS").read_bytes())
for author in doc.authors:
    print(author.name, author.kind, author.notes)
```

Invalid input raises `InvalidAuthors` with line-numbered `.errors`. Valid
documents expose `.source` (original bytes), `.warnings`, `.to_json()` and
`.markdown()`.

## Development

Run `python -m pytest` with pytest installed. Open `docs/index.html` locally
to try the templates. The separate
`collect_examples` research tool uses the development dependencies.

## Documentation

Zensical builds the [guide](docs/guide/index.md) into `site/guide/`.
Run `uv run --locked --only-group docs zensical serve` for local preview or
`uv run --locked --only-group docs zensical build --clean --strict` to build.
[Read the Docs configuration](.readthedocs.yaml) publishes the guide on its
own when the repository is connected to a Read the Docs project.

## GitHub Pages

The [Pages workflow](.github/workflows/pages.yml) checks pull requests and
publishes the interactive homepage and generated guide from `main` to
[Keep an AUTHORS File](https://matthewdeanmartin.github.io/keepanauthorsfile/).
Use GitHub Actions as the Pages source. To republish, run **Verify and
publish GitHub Pages** on `main` in the Actions tab.

Deployment requires the locked Python tests, Actions lockfile verification
and zizmor audit to pass. After changing an action version, regenerate and
review `.github/workflows/actions.lock` alongside the workflow. With the
`github/gh-actions-lock` extension installed, run

```sh
gh actions-lock
gh actions-lock --verify
uvx zizmor==1.33.1 --offline .github/workflows
```

When upgrading the verifier itself, update both its release version and
the Linux AMD64 SHA-256 digest in the workflow.
