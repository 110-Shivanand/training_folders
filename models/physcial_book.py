"""
OCP / LSP – PhysicalBook extends Book, adds shelf-location attribute.
"""
from models.book import Book


class PhysicalBook(Book):

    def __init__(self, book_id: int, title: str, author: str, isbn: str,
                 shelf_location: str = "General"):
        super().__init__(book_id, title, author, isbn)
        self.__shelf_location = shelf_location

    def get_shelf_location(self) -> str:
        return self.__shelf_location

    def display_info(self) -> None:
        super().display_info()
        print(f"   Shelf  : {self.__shelf_location}")
