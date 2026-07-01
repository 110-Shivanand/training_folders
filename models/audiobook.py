"""
OCP / LSP – AudioBook extends Book, adds duration-specific attribute.
"""
from models.book import Book


class AudioBook(Book):

    def __init__(self, book_id: int, title: str, author: str, isbn: str,
                 duration_minutes: int = 0):
        super().__init__(book_id, title, author, isbn)
        self.__duration_minutes = duration_minutes

    def get_duration(self) -> int:
        return self.__duration_minutes

    def display_info(self) -> None:
        super().display_info()
        print(f"   Duration: {self.__duration_minutes} min")
