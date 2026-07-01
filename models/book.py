"""
SRP  – Book only holds book data and exposes it.
OCP  – Subclasses extend Book without modifying it.
"""
from enums.book_status import BookStatus


class Book:

    def __init__(self, book_id: int, title: str, author: str, isbn: str):
        self.__id     = book_id
        self.__title  = title
        self.__author = author
        self.__isbn   = isbn
        self.__status = BookStatus.AVAILABLE

    # ── Getters ──────────────────────────────────────────────
    def get_id(self) -> int:
        return self.__id

    def get_title(self) -> str:
        return self.__title

    def get_author(self) -> str:
        return self.__author

    def get_isbn(self) -> str:
        return self.__isbn

    def get_status(self) -> BookStatus:
        return self.__status

    # ── Setter ───────────────────────────────────────────────
    def set_status(self, status: BookStatus) -> None:
        self.__status = status

    def display_info(self) -> None:
        print(f"[{self.__id}] '{self.__title}' by {self.__author} "
              f"| ISBN: {self.__isbn} | Status: {self.__status.value}")
