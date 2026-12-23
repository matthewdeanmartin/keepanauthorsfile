"""Public API for software authorship credits."""

from .core import Author, Diagnostic, Document, InvalidAuthors, parse

__all__ = ["Author", "Diagnostic", "Document", "InvalidAuthors", "parse"]
