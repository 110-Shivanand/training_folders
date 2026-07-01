"""
Observer Pattern – interfaces for subject and observer.
ISP  – each interface has a single responsibility.
"""
from abc import ABC, abstractmethod


class LibraryObserver(ABC):
    """Any class that wants to react to library events implements this."""

    @abstractmethod
    def update(self, event: str, data: dict) -> None:
        pass


class LibrarySubject(ABC):
    """Any class that fires library events implements this."""

    @abstractmethod
    def register_observer(self, observer: LibraryObserver) -> None:
        pass

    @abstractmethod
    def remove_observer(self, observer: LibraryObserver) -> None:
        pass

    @abstractmethod
    def notify_observers(self, event: str, data: dict) -> None:
        pass
