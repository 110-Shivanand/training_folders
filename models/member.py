"""
SRP    – Member handles membership data and borrow/return logic only.
DIP    – Depends on BorrowLimitStrategy abstraction, not concrete limits.
Strategy Pattern – borrow limit is injected, not hard-coded.
Template Method  – borrow_book / return_book define the algorithm skeleton.
"""
from abc import ABC, abstractmethod

from interfaces.borrowable import Borrowable
from interfaces.borrow_limit_strategy import BorrowLimitStrategy
from enums.book_status import BookStatus


class Member(Borrowable, ABC):

    def __init__(self, member_id: int, name: str,
                 strategy: BorrowLimitStrategy):
        self._member_id      = member_id
        self._name           = name
        self._strategy       = strategy          # Strategy Pattern
        self._borrowed_books = []

    # ── Strategy – delegate limit to injected strategy ───────
    def get_max_limit(self) -> int:
        return self._strategy.get_max_limit()

    # ── Template Method – algorithm skeleton ─────────────────
    def borrow_book(self, book) -> None:
        if len(self._borrowed_books) >= self.get_max_limit():
            print(f"  Borrow limit of {self.get_max_limit()} reached for {self._name}.")
            return

        if book.get_status() == BookStatus.BORROWED:
            print(f"  '{book.get_title()}' is already borrowed.")
            return

        self._borrowed_books.append(book)
        book.set_status(BookStatus.BORROWED)
        print(f"  {self._name} borrowed '{book.get_title()}'.")

    def return_book(self, book) -> None:
        if book not in self._borrowed_books:
            print(f"  '{book.get_title()}' was not borrowed by {self._name}.")
            return

        self._borrowed_books.remove(book)
        book.set_status(BookStatus.AVAILABLE)
        print(f"  {self._name} returned '{book.get_title()}'.")

    # ── Accessors ─────────────────────────────────────────────
    def get_id(self) -> int:
        return self._member_id

    def get_name(self) -> str:
        return self._name

    def get_borrowed_books(self) -> list:
        return list(self._borrowed_books)

    @abstractmethod
    def get_role(self) -> str:
        """Return a human-readable role label."""
        pass
