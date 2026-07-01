"""
main.py – entry point and interactive CLI.

Patterns demonstrated here:
  Singleton  – Library.get_instance()
  Factory    – BookFactory, MemberFactory
  Builder    – used inside BookFactory via BookBuilder
  Observer   – NotificationObserver, AuditObserver registered on Library
  Decorator  – PremiumMemberDecorator upgrades a member's borrow limit
  Adapter    – LegacyBookAdapter wraps a legacy dict into a Book
  Strategy   – borrow limits injected via StudentBorrowStrategy / FacultyBorrowStrategy

SOLID:
  SRP – each class has one reason to change
  OCP – extend via new factories/observers/strategies, not by editing existing code
  LSP – Student/Faculty/PremiumMemberDecorator all substitute for Member
  ISP – Borrowable, Searchable, LibraryObserver are focused interfaces
  DIP – Library depends on abstractions (LibraryObserver, BorrowLimitStrategy)
"""

import sys
import os

# ── Make sure project root is on the path ────────────────────
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.library import Library
from factories.book_factory import BookFactory
from factories.member_factory import MemberFactory
from decorators.premium_member_decorator import PremiumMemberDecorator
from adapters.legacy_book_adapter import LegacyBookAdapter
from observers.notification_observer import NotificationObserver
from observers.audit_observer import AuditObserver
from utils.helper import read_int, read_str


# ─────────────────────────────────────────────────────────────
#  Menu
# ─────────────────────────────────────────────────────────────
def print_menu() -> None:
    print("""
╔══════════════════════════════════════════╗
║      Library Management System           ║
╠══════════════════════════════════════════╣
║  1.  Add Book                            ║
║  2.  Add Member                          ║
║  3.  Search Book                         ║
║  4.  Borrow Book                         ║
║  5.  Return Book                         ║
║  6.  Check Book Status                   ║
║  7.  List All Books                      ║
║  8.  List All Members                    ║
║  9.  Upgrade Member to Premium           ║
║  10. Import Legacy Book (Adapter demo)   ║
║  11. Show Audit Log                      ║
║  0.  Exit                                ║
╚══════════════════════════════════════════╝""")


# ─────────────────────────────────────────────────────────────
#  Operations
# ─────────────────────────────────────────────────────────────
def add_book(library: Library) -> None:
    print("\n--- Add Book ---")
    print("  Types:  1. EBook   2. AudioBook   3. Physical Book")
    choice = read_str("  Select type (1/2/3): ")

    type_map = {"1": "ebook", "2": "audiobook", "3": "physical"}
    book_type = type_map.get(choice)
    if not book_type:
        print("  Invalid type.")
        return

    book_id = read_int("  Book ID   : ")
    if book_id is None:
        return

    title  = read_str("  Title     : ")
    author = read_str("  Author    : ")
    isbn   = read_str("  ISBN      : ")

    kwargs = {}
    if book_type == "ebook":
        kwargs["file_format"] = read_str("  Format (PDF/EPUB) [PDF]: ") or "PDF"
    elif book_type == "audiobook":
        dur = read_int("  Duration (minutes): ")
        kwargs["duration"] = dur or 0
    else:
        kwargs["shelf_location"] = read_str("  Shelf location [General]: ") or "General"

    # Factory + Builder under the hood
    book = BookFactory.create(book_type, book_id, title, author, isbn, **kwargs)
    library.add_book(book)


def add_member(library: Library) -> None:
    print("\n--- Add Member ---")
    print("  Types:  1. Student   2. Faculty")
    choice = read_str("  Select type (1/2): ")

    type_map = {"1": "student", "2": "faculty"}
    member_type = type_map.get(choice)
    if not member_type:
        print("  Invalid type.")
        return

    member_id = read_int("  Member ID : ")
    if member_id is None:
        return

    name = read_str("  Name      : ")

    # Factory Pattern
    member = MemberFactory.create(member_type, member_id, name)
    library.add_member(member)


def search_book(library: Library) -> None:
    print("\n--- Search Book ---")
    title = read_str("  Enter title: ")
    library.search_book(title)


def borrow_book(library: Library) -> None:
    print("\n--- Borrow Book ---")
    member_name = read_str("  Member name : ")
    book_title  = read_str("  Book title  : ")
    library.borrow_book(member_name, book_title)


def return_book(library: Library) -> None:
    print("\n--- Return Book ---")
    member_name = read_str("  Member name : ")
    book_title  = read_str("  Book title  : ")
    library.return_book(member_name, book_title)


def check_book_status(library: Library) -> None:
    print("\n--- Check Book Status ---")
    title = read_str("  Enter title: ")
    book  = library.find_book_by_title(title)
    if not book:
        print(f"  Book '{title}' not found.")
        return
    book.display_info()


def list_all_books(library: Library) -> None:
    print("\n--- All Books ---")
    books = library.get_books()
    if not books:
        print("  No books in the library.")
        return
    for book in books:
        book.display_info()


def list_all_members(library: Library) -> None:
    print("\n--- All Members ---")
    members = library.get_members()
    if not members:
        print("  No members registered.")
        return
    for m in members:
        borrowed = len(m.get_borrowed_books())
        print(f"  [{m.get_id()}] {m.get_name()} | Role: {m.get_role()} "
              f"| Borrowed: {borrowed}/{m.get_max_limit()}")


def upgrade_to_premium(library: Library) -> None:
    """Decorator Pattern – wraps an existing member with premium privileges."""
    print("\n--- Upgrade Member to Premium ---")
    name = read_str("  Member name : ")
    member = library.find_member_by_name(name)
    if not member:
        print(f"  Member '{name}' not found.")
        return

    extra = read_int("  Extra borrow slots to add [5]: ")
    if extra is None:
        extra = 5

    # Decorator Pattern
    premium = PremiumMemberDecorator(member, extra=extra)

    # Replace the old member with the decorated one in the library
    members = library.get_members()
    library._Library__members = [
        premium if m.get_name().lower() == name.lower() else m
        for m in members
    ]
    print(f"  {name} upgraded to {premium.get_role()} "
          f"(new limit: {premium.get_max_limit()}).")


def import_legacy_book(library: Library) -> None:
    """Adapter Pattern – import a book stored in legacy dict format."""
    print("\n--- Import Legacy Book ---")
    print("  (Simulates importing from an old system that uses different field names)")

    book_id = read_int("  Legacy book_id : ")
    if book_id is None:
        return
    name   = read_str("  Legacy name    : ")
    writer = read_str("  Legacy writer  : ")
    code   = read_str("  Legacy code    : ")

    legacy_data = {"book_id": book_id, "name": name,
                   "writer": writer, "code": code}

    # Adapter Pattern – wraps legacy dict into a Book-compatible object
    adapted_book = LegacyBookAdapter(legacy_data)
    library.add_book(adapted_book)
    print("  Legacy book imported successfully via Adapter.")


def show_audit_log(audit: AuditObserver) -> None:
    print("\n--- Audit Log ---")
    log = audit.get_log()
    if not log:
        print("  No events recorded yet.")
        return
    for entry in log:
        print(f"  {entry}")


# ─────────────────────────────────────────────────────────────
#  Main
# ─────────────────────────────────────────────────────────────
def main() -> None:
    # Singleton Pattern – one library for the whole application
    library = Library.get_instance()

    # Observer Pattern – attach observers to the library
    notification_observer = NotificationObserver()
    audit_observer        = AuditObserver()
    library.register_observer(notification_observer)
    library.register_observer(audit_observer)


    print("\nWelcome to the Library Management System")
    print("All patterns active: Singleton, Factory, Builder, Strategy,")
    print("Observer, Decorator, Adapter + SOLID principles.\n")

    while True:
        print_menu()
        choice = read_str("Enter your choice: ")

        if   choice == "1":  add_book(library)
        elif choice == "2":  add_member(library)
        elif choice == "3":  search_book(library)
        elif choice == "4":  borrow_book(library)
        elif choice == "5":  return_book(library)
        elif choice == "6":  check_book_status(library)
        elif choice == "7":  list_all_books(library)
        elif choice == "8":  list_all_members(library)
        elif choice == "9":  upgrade_to_premium(library)
        elif choice == "10": import_legacy_book(library)
        elif choice == "11": show_audit_log(audit_observer)
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("  Invalid choice. Please enter a number from the menu.")


if __name__ == "__main__":
    main()
