# Keep an AUTHORS File

**Design proposal · draft 0.1**  
Who helped make this project, and what did they do?

## Start here

Create a UTF-8 file called `AUTHORS` in the project root. Copy this example,
replace the policy and names, and review it like any other public documentation.

```text
# AUTHORS 0.1
# We credit people and groups who created or improved this project.
# Add yourself in first-contribution order. See CONTRIBUTING.md for corrections.

Ren Ito
# | Designed the first parser and wrote the migration guide.
@luz (https://example.org/luz)
# | Translated the documentation into Spanish.
River Collective <hello@example.org> (https://example.org)
# @organization
```

The smallest useful file is the version line and one name. A name alone is
enough credit. Use the person's chosen spelling, script or pseudonym. Ask before
publishing contact details. Offer a private route for corrections and removals.
Keep past contributors when maintainers change. At release time, ask who is
missing, especially people whose work never appeared in a commit.

Choose an inclusion rule and write it down. A library might credit anyone who
improved the release, including reviewers and translators. A project with
separate files might credit original authors here and acknowledge wider help
in `CONTRIBUTORS`. Respect existing policies, especially where the file already
serves as a copyright record. This convention defines public credit. It makes
no assertion about ownership, licensing, current responsibility or citation order.

## Why this shape

The useful precedent from [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
is a copyable example backed by editorial guidance. The equivalent mistake here
is publishing a Git log as the definitive list of people who made a project.

* [GNU's maintainer guidance](https://www.gnu.org/prep/maintain/html_node/Recording-Contributors.html)
  motivates recording the work alongside its author. Avoid calling a particular
  email syntax “Gnits style” without a source for that grammar.
* [Google's guidance](https://opensource.google/documentation/reference/releasing/authors)
  gives the same filename a specific copyright-related purpose. A filename
  alone cannot establish the meaning of a list.
* [npm already documents a reader](https://docs.npmjs.com/cli/v11/configuring-npm/package-json/#default-values)
  for root `AUTHORS` with optional email and URL. Twine independently gives us
  a Python example of that spelling. Put the version, policy and descriptions
  in comments so line readers that ignore comments see just the credits.
  Check package metadata before publishing. npm can populate missing
  `contributors` from this file.
  In a local test with npm 12.0.1's bundled `@npmcli/package-json`, calling
  `prepare` on a package without `contributors` returned all three sample
  names in order, both URLs and the email. No comments became contributors.
* [All Contributors](https://allcontributors.org/en/project/specification/requirements/)
  already offers a richer vocabulary and public presentation. Start with
  free text. Render Markdown for a README and JSON for tools from one source.
  Avoid requiring people to maintain two synchronized files or a forge account.

## What the local collection tells us

The current untracked `results/` has 14 files from 14 Python projects.
Seven are named `AUTHORS*`, six `CONTRIBUTORS*`, and one `THANKS.txt`.
These are examples of variation. We lack a record of unsuccessful lookups,
so we cannot estimate adoption from them.

| Local example | Evidence | Design consequence |
| --- | --- | --- |
| Twine | 29 entries in first-contribution order. 28 fit the proposed entry spelling. One URL lacks a scheme. | Preserve order. Ask before repairing a URL. |
| Django | Prose followed by indented entries. Angle brackets contain emails or web links. | Distinguish URLs before interpreting email. |
| GitPython | Bullets without spaces and obfuscated addresses. | Preserve intentional obfuscation. |
| Pygments | 279 star bullets, many describing work after `--`, followed by a closing thank-you. | Preserve descriptions and detect the end of a list. |
| pytest | Founding credits, a heading and plain names. | A valid-looking name can be a heading. |
| python-dateutil | Markdown badges record relicensing history. | Block automatic replacement when meaning would be lost. |
| Requests | reStructuredText sections and linked handles. | Keep section context and distinguish a handle from a second person. |

The other files make useful controls. Rich demonstrates the README's linked
Markdown style, tox has plain names, and NumPy has multi-line narrative thanks.
Test that discovery never silently combines these different kinds of credit.

## Proposed interchange rules

These rules apply only to files that opt in. Editorial advice above is optional.

1. Use UTF-8 without a BOM. Accept LF or CRLF and an optional final newline.
   The first line must be exactly `# AUTHORS 0.1`. Stop on unknown versions.
   An unmarked file needs inspection or explicit import. Never declare an
   existing project invalid solely because it uses a different convention.
2. After the header, accept empty lines, whole-line comments beginning with
   `#` in column one, and one or more entries. A line containing only spaces
   counts as empty. No inline comments. Reject ASCII control characters in
   line content, including tabs and DEL.
3. An entry is one of the following four forms. Each field separator is one
   ASCII space. No indentation or trailing spaces.

   ```text
   Name
   Name <email>
   Name (url)
   Name <email> (url)
   ```

4. Read an optional final parenthesized URL first, then an optional final
   angle-bracketed email. The remaining name must be nonempty, have no outer
   whitespace, start with a character other than `#`, and contain none of
   `< > ( )`. Preserve case, internal spaces, punctuation and Unicode.
   Reserving parentheses makes malformed links detectable but excludes some
   real display names. Django and pytest have parenthesized aliases, and
   Requests has a Japanese name followed by a parenthesized transliteration.
   Flag these for review on import. Preserve the full original spelling in
   the review report. A note can carry an alternate spelling if approved.
5. Email has exactly one `@`, with nonempty text on both sides. URL begins
   with literal `https://` or `http://` and has a nonempty host portion before
   the first slash, question mark or hash after the scheme. URLs exclude
   credentials and backslashes. Ports, when present, must be in 1–65535.
   A name starting with either scheme is itself a profile URL and supplies
   both name and URL in JSON. It cannot have a second URL. A handle or
   service-specific ID is otherwise an opaque name. Neither contact field
   permits whitespace or `< > ( )`. These are token checks only. Never
   contact an address or fetch a URL during validation.
6. A comment starting with `# | ` and nonempty text describes the immediately
   preceding entry. Consecutive such lines extend the same description in
   order. A blank or ordinary comment ends attachment. Reserve the prefix
   `# |` and `# @` and report malformed or detached annotations. In the
   same block, allow at most one explicit kind, `# @organization` or
   `# @person`. The kind is otherwise unknown. Never guess it from the name.
   All other comments are opaque.
7. Preserve order and repeated names. An identical entry merits a warning.
   A shared name, address or URL never authorizes merging two records.
   Tools must escape output for the rendering context.

A validator can check structure. It cannot tell whether “Other contributors”
is a person's chosen name. The header is the author's explicit choice to
interpret unmarked text lines as credits. Keep that decision out of heuristics.

## Tool design

The Python 3.13+ reader has no runtime dependencies. Install from the
repository with `python -m pip install .`. The collector remains separate.

| Command | Contract |
| --- | --- |
| `authors init --name "@luz"` | Create a new file. Refuse to overwrite existing work. |
| `authors check AUTHORS` | Offline validation with line numbers and stable diagnostic codes. Exit 0 for valid, 1 for format errors, 2 for usage or I/O errors. |
| `authors export --format json AUTHORS` | Validate first. Emit ordered records on stdout, diagnostics on stderr. No partial export on errors. |
| `authors render --format markdown AUTHORS` | Produce a readable list with links and notes. Omit email by default. |
| `authors inspect AUTHORS.rst` | Show candidate entries, evidence, ambiguous spans and unparsed lines. Never write the input. |
| `authors suggest --since v1.2.0` | Show possible omissions for human review. Never add, delete or rank people automatically. |

Keep a document representation with original lines, comments, positions and
line endings. Derive a separate ordered list of credits for consumers. For
the first entry above, the JSON projection of a one-entry file would be

```json
{
  "version": "0.1",
  "authors": [
    {
      "name": "Ren Ito",
      "email": null,
      "url": null,
      "kind": null,
      "notes": ["Designed the first parser and wrote the migration guide."]
    }
  ]
}
```

JSON includes public email when present. Missing optional fields are null,
and absent notes produce an empty array. Comments and layout stay in the
source document. Never use this projection to overwrite the original.

For Git suggestions, use [git shortlog](https://git-scm.com/docs/git-shortlog)
with author and `Co-authored-by` trailer grouping and respect `.mailmap`.
Review bots and aliases locally. Hide email in reports by default. A name
absent from recent history is no reason to remove it. Keep suggestions out
of required CI checks.

## Release checklist and future work

1. **Publish the guide and fixtures together.** Use invented identities.
   Cover all four forms, non-Latin names, duplicate names, CRLF, missing final
   newline, notes and policy comments. Include failures for missing names,
   detached notes, broken brackets, unknown versions and invalid UTF-8.
   Each fixture gets expected JSON or a diagnostic code and line number.
2. **Verify check and export.** Test the
   installed wheel, byte-for-byte preservation on unchanged documents, and
   identical JSON from a second independent reader. Run checks on this
   project's own reviewed file.
3. **Pilot migration.** Start with Twine, Django and Pygments. Compare with
   hand-labelled samples. Count invented credits, missed credits, lost notes
   and lines needing review separately. Require every input line to remain
   accounted for. Use python-dateutil as a test for refusing lossy migration.
4. **Broaden evidence before 1.0.** The collector currently tries 60 filenames
   on two guessed branches, up to 120 raw requests per repository. Instead,
   resolve the default branch, list the root once and fetch only matches.
   Record repository, revision, path, retrieval outcome and digest. Distinguish
   missing files from failed requests. Sample other ecosystems. Keep raw
   personal data out of published fixtures.

Before committing to 1.0, ask pilot maintainers whether the version line and
attached notes earn their complexity, which names the grammar excludes, and
whether a Markdown source format solves a problem rendering cannot. Defer
role taxonomies, persistent IDs, dates and affiliations until a concrete
consumer needs them.
