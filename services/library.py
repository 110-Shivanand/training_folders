"""
Singleton Pattern  – only one Library instance exists in the application.
Observer Pattern   – Library fires events; registered observers react.
SRP                – Library manages books and members; notification is
                     delegated to observers.
OCP                – New behaviour (logging, email) added via new observers,
                     not by changing Library.
DIP                – Library depends on LibraryObserver abstraction.
"""
from interfaces.searchable import Searchable
from interfaces.observable import LibrarySubject, LibraryObserver


class Library(Searchable, LibrarySubject):
    """
    Singleton + Observer subject.

    Get the instance:
        lib = Library.get_instance()
    """

    _instance = None   # Singleton – holds the single instance

    # ── Singleton ─────────────────────────────────────────────
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.__initialised = False
        return cls._instance

    def __init__(self):
        if self.__initialised:
            return
        self.__books     = []
        self.__members   = []
        self.__observers: list[LibraryObserver] = []
        self.__initialised = True

    @classmethod
    def get_instance(cls) -> "Library":
        return cls()

    # ── Observer registration ─────────────────────────────────
    def register_observer(self, observer: LibraryObserver) -> None:
        if observer not in self.__observers:
            self.__observers.append(observer)

    def remove_observer(self, observer: LibraryObserver) -> None:
        self.__observers.remove(observer)

    def notify_observers(self, event: str, data: dict) -> None:
        for observer in self.__observers:
            observer.update(event, data)

    # ── Book operations ───────────────────────────────────────
    def add_book(self, book) -> None:
        self.__books.append(book)
        self.notify_observers("BOOK_ADDED", {"title": book.get_title()})

    def get_books(self) -> list:
        return list(self.__books)

    def find_book_by_title(self, title: str):
        for book in self.__books:
            if book.get_title().lower() == title.lower():
                return book
        return None

    # Searchable interface
    def search_book(self, title: str) -> None:
        book = self.find_book_by_title(title)
        if book:
            print("  Book found:")
            book.display_info()
        else:
            print(f"  No book titled '{title}' found.")

    # ── Member operations ─────────────────────────────────────
    def add_member(self, member) -> None:
        self.__members.append(member)
        self.notify_observers("MEMBER_ADDED",
                              {"name": member.get_name(),
                               "role": member.get_role()})

    def get_members(self) -> list:
        return list(self.__members)

    def find_member_by_name(self, name: str):
        for member in self.__members:
            if member.get_name().lower() == name.lower():
                return member
        return None

    # ── Borrow / Return (fires observer events) ───────────────
    def borrow_book(self, member_name: str, book_title: str) -> None:
        member = self.find_member_by_name(member_name)
        book   = self.find_book_by_title(book_title)

        if not member:
            print(f"  Member '{member_name}' not found.")
            return
        if not book:
            print(f"  Book '{book_title}' not found.")
            return

        member.borrow_book(book)
        self.notify_observers("BOOK_BORROWED",
                              {"book": book.get_title(),
                               "member": member.get_name()})

    def return_book(self, member_name: str, book_title: str) -> None:
        member = self.find_member_by_name(member_name)
        book   = self.find_book_by_title(book_title)

        if not member:
            print(f"  Member '{member_name}' not found.")
            return
        if not book:
            print(f"  Book '{book_title}' not found.")
            return

        member.return_book(book)
        self.notify_observers("BOOK_RETURNED",
                              {"book": book.get_title(),
                               "member": member.get_name()})
