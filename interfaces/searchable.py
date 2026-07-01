"""
ISP – Searchable is a focused interface only for search behaviour.
"""
from abc import ABC, abstractmethod


class Searchable(ABC):

    @abstractmethod
    def search_book(self, title: str):
        pass
