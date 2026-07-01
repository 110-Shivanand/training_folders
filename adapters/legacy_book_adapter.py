"""
Adapter Pattern – adapts a legacy dict-based book record to the Book interface.
OCP  – existing code that works with Book objects works unchanged.
DIP  – callers depend on Book, not on the legacy format.

Imagine an old system that stores books as plain dicts:
    {"book_id": 99, "name": "Old Title", "writer": "Old Author", "code": "OLD001"}

The adapter translates that format so it can be used anywhere a Book is expected.
"""
from models.book import Book
from enums.book_status import BookStatus


class LegacyBookAdapter(Book):
    """
    Wraps a legacy book dictionary and exposes the standard Book interface.

    Legacy dict keys expected:
        book_id  – int
        name     – str  (maps to title)
        writer   – str  (maps to author)
        code     – str  (maps to isbn)
    """

    def __init__(self, legacy_data: dict):
        super().__init__(
            book_id = legacy_data["book_id"],
            title   = legacy_data["name"],
            author  = legacy_data["writer"],
            isbn    = legacy_data["code"],
        )
        self.__legacy_data = legacy_data

    def display_info(self) -> None:
        super().display_info()
        print(f"   [Adapted from legacy record: {self.__legacy_data}]")
