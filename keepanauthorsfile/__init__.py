"""Public API for software authorship credits."""

from .core import Author, Diagnostic, Document, InvalidAuthors, parse
from .folk import ImportResult, Line, import_authors, sniff

__all__ = [
    "Author",
    "Diagnostic",
    "Document",
    "InvalidAuthors",
    "parse",
    "ImportResult",
    "Line",
    "import_authors",
    "sniff",
]
