"""
ISP – Borrowable is a focused interface only for borrow/return behaviour.
"""
from abc import ABC, abstractmethod


class Borrowable(ABC):

    @abstractmethod
    def borrow_book(self, book) -> None:
        pass

    @abstractmethod
    def return_book(self, book) -> None:
        pass
