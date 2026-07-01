"""
Observer Pattern – concrete observer that prints event notifications.
SRP  – only responsible for displaying notifications.
OCP  – new observers can be added without changing Library.
"""
from interfaces.observable import LibraryObserver


class NotificationObserver(LibraryObserver):

    def update(self, event: str, data: dict) -> None:
        if event == "BOOK_ADDED":
            print(f"  [Notification] New book added: '{data['title']}'")

        elif event == "MEMBER_ADDED":
            print(f"  [Notification] New member registered: {data['name']} ({data['role']})")

        elif event == "BOOK_BORROWED":
            print(f"  [Notification] '{data['book']}' was borrowed by {data['member']}.")

        elif event == "BOOK_RETURNED":
            print(f"  [Notification] '{data['book']}' was returned by {data['member']}.")
