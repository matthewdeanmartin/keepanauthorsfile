# Import existing AUTHORS and CONTRIBUTORS files

Start with a local report. Keep the original file intact. **Never redirect
output to the input file** because your shell may truncate it before the
command runs.

```sh
authors detect CONTRIBUTORS.md
authors inspect CONTRIBUTORS.md
authors import CONTRIBUTORS.md --dry-run
authors import CONTRIBUTORS.md --format json > review.json
authors import CONTRIBUTORS.md --report > AUTHORS.draft
```

Inspect and JSON include original contact details. Keep both private while
reviewing. Inspect prints a numbered view. JSON includes each line's raw
text without its terminator, detected syntax, candidate author and reason
for review. Unknown lines prevent draft generation. Review them manually
and retry with a separate file containing just the credits.

## Supported line syntax

| Dialect | Example | Conversion |
| --- | --- | --- |
| plain | `@ren@social.example` | Handle or HTTP(S) profile |
| plain | `Ren Ito` | Bare labels require explicit `--dialect plain` |
| git | `Ren <ren@example.org>` | Email |
| npm | `Ren <ren@example.org> (https://example.org)` | Email and profile, either optional |
| markdown | `- [Ren](https://example.org)` | Profile link or simple bullet label |
| rst | ``Ren `@ren <https://example.org>`_.`` | Profile and handle note |
| django | `Ren <https://example.org>` | Angle-bracket profile |
| pygments | `* Ren -- Lexer` | Label and contribution note |
| obfuscated | `-Ren <ren _at_ example.org>` | Verbatim contact note, email stays empty |

By default, each line is considered independently. Detection returns
`mixed` for multiple recognized dialects and `unknown` if there are no candidates.
Use `--dialect` to restrict recognition to one family. The npm mode also
accepts Git-style emails. For a verified names-only file use
`authors import names.txt --dialect plain`.

## Review boundaries

The reader recognizes delimiters, not people. It does no entity extraction,
network lookups, or address reconstruction. A simple bullet is treated as a
label. Check that the list really is a list of authors. Headings and comments
are carried into the draft as comments. They do not establish roles.
Separate THANKS, licensing material and other sections yourself before import.
A structured-looking sentence can still be a false positive.

The CLI never updates a source file. A successful conversion means that
the draft round-trips through the strict reader. It says nothing about
completeness, authorship or permission to publish.
