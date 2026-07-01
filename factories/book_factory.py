"""
Factory Pattern – centralises book creation.
OCP  – add a new book type by extending this factory, not modifying callers.
DIP  – callers depend on Book abstraction returned by the factory.
"""
from builders.book_builder import BookBuilder
from models.book import Book


class BookFactory:
    """Creates Book objects via the BookBuilder."""

    @staticmethod
    def create(book_type: str, book_id: int, title: str,
               author: str, isbn: str, **kwargs) -> Book:
        """
        book_type : 'ebook' | 'audiobook' | 'physical'
        kwargs    : file_format, duration, shelf_location
        """
        builder = (BookBuilder()
                   .set_id(book_id)
                   .set_title(title)
                   .set_author(author)
                   .set_isbn(isbn)
                   .set_type(book_type))

        if "file_format" in kwargs:
            builder.set_file_format(kwargs["file_format"])
        if "duration" in kwargs:
            builder.set_duration(kwargs["duration"])
        if "shelf_location" in kwargs:
            builder.set_shelf_location(kwargs["shelf_location"])

        return builder.build()
