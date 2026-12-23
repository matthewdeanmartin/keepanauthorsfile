# Command-line reference

Each command accepts a path, defaulting to `AUTHORS`. Run `authors COMMAND --help`
for options.

| Command | Result |
| --- | --- |
| `init --name NAME` | Create a file exclusively |
| `check` | Validate the versioned format |
| `export` | JSON with email, kind, URL and notes |
| `render` | Markdown, with optional `--include-email` |
| `detect` | Identify structured syntax |
| `inspect` | Number and label the original lines |
| `import` | [Convert existing credits](import.md) |
| `suggest --since REV` | Compare Git names and co-authors with listed names |

Omit `--since` for all history reachable from HEAD. Suggestions require Git.
Review aliases and bots. Markdown hides email fields by default but names,
profiles and notes may still disclose personal information.

## Exit codes

Success returns 0. Invalid AUTHORS files, unresolved imports and empty
conversions return 1. Usage and I/O errors return 2. An import JSON report
can succeed with unresolved lines. Use `--dry-run` as a conversion check.
Diagnostics go to standard error.
