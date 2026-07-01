"""
Builder Pattern – constructs a Book step by step.
SRP  – building logic is separated from the Book model itself.
OCP  – new book types can be added to the builder without changing Book.
"""
from models.ebook import EBook
from models.audiobook import AudioBook
from models.physcial_book import PhysicalBook


class BookBuilder:
    """
    Fluent builder for all book types.

    Usage:
        book = (BookBuilder()
                .set_id(1)
                .set_title("Clean Code")
                .set_author("Robert Martin")
                .set_isbn("ISBN001")
                .set_type("ebook")
                .set_file_format("EPUB")
                .build())
    """

    def __init__(self):
        self._book_id        = None
        self._title          = None
        self._author         = None
        self._isbn           = None
        self._book_type      = "physical"   # default
        self._file_format    = "PDF"
        self._duration       = 0
        self._shelf_location = "General"

    # ── Fluent setters ────────────────────────────────────────
    def set_id(self, book_id: int) -> "BookBuilder":
        self._book_id = book_id
        return self

    def set_title(self, title: str) -> "BookBuilder":
        self._title = title
        return self

    def set_author(self, author: str) -> "BookBuilder":
        self._author = author
        return self

    def set_isbn(self, isbn: str) -> "BookBuilder":
        self._isbn = isbn
        return self

    def set_type(self, book_type: str) -> "BookBuilder":
        """Accepted values: 'ebook', 'audiobook', 'physical'"""
        self._book_type = book_type.lower()
        return self

    def set_file_format(self, fmt: str) -> "BookBuilder":
        self._file_format = fmt
        return self

    def set_duration(self, minutes: int) -> "BookBuilder":
        self._duration = minutes
        return self

    def set_shelf_location(self, location: str) -> "BookBuilder":
        self._shelf_location = location
        return self

    # ── Build ─────────────────────────────────────────────────
    def build(self):
        self._validate()

        if self._book_type == "ebook":
            return EBook(self._book_id, self._title, self._author,
                         self._isbn, self._file_format)

        if self._book_type == "audiobook":
            return AudioBook(self._book_id, self._title, self._author,
                             self._isbn, self._duration)

        # default → physical
        return PhysicalBook(self._book_id, self._title, self._author,
                            self._isbn, self._shelf_location)

    def _validate(self):
        missing = [f for f, v in [("ID",     self._book_id),
                                   ("Title",  self._title),
                                   ("Author", self._author),
                                   ("ISBN",   self._isbn)] if v is None]
        if missing:
            raise ValueError(f"BookBuilder: missing required fields: {missing}")
