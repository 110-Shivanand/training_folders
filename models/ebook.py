"""
OCP / LSP – EBook extends Book, adds format-specific attribute.
"""
from models.book import Book


class EBook(Book):

    def __init__(self, book_id: int, title: str, author: str, isbn: str,
                 file_format: str = "PDF"):
        super().__init__(book_id, title, author, isbn)
        self.__file_format = file_format

    def get_file_format(self) -> str:
        return self.__file_format

    def display_info(self) -> None:
        super().display_info()
        print(f"   Format : {self.__file_format}")
