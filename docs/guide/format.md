# AUTHORS file format 0.1

Save UTF-8 without a BOM. Start with the exact version line. Use LF or CRLF.
Include at least one public identity.

```text
# AUTHORS 0.1
# We list authors of code and documentation.

Ren Ito
# | Wrote the parser.
@luz@social.example
https://example.org/users/42
Orbit Studio <team@example.org> (https://example.org)
# @organization
```

Separate fields with one space. A name may stand alone. Use angle brackets
for email and parentheses for an HTTP(S) URL. Reserve both pairs of delimiters
in names. A profile URL alone becomes both the name and the URL.

Attach one optional `# @person` or `# @organization` and any number of
`# | ` notes directly below an entry. A blank or ordinary comment ends
the block. Order and duplicate names are preserved.

Keep licensing notices with the work. Record broader acknowledgments in
THANKS and generation tools in GENERATORS.md. Read the
[full design](https://github.com/matthewdeanmartin/keepanauthorsfile/blob/main/docs/authors-design.md).
