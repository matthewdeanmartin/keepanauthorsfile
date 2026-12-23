# Python API

Pass UTF-8 bytes or text contents. A string is always file contents.

```python
from pathlib import Path
from keepanauthorsfile import import_authors, parse, sniff

data = Path("CONTRIBUTORS.md").read_bytes()
print(sniff(data))
result = import_authors(data, dialect="auto")
for line in result.review:
    print(line.number, line.reason)
if result.authors and not result.review:
    doc = parse(result.to_authors())
    print(doc.markdown())
```

## ImportResult

`lines` retains ordered source records. Each has `number`, `raw`, `syntax`,
`reason` and optional `author`. Use `to_json()` for the full review report.
`to_authors()` raises `ValueError` for incomplete or empty conversions.

## Document

`parse()` returns a document with original `source` bytes, `authors` and
`warnings`. Each author exposes `name`, `email`, `url`, `kind` and `notes`.
Use `to_json()` for structured export and `markdown(include_email=True)`
for publication with contact fields. Invalid files raise `InvalidAuthors`
with line-numbered `errors`.
