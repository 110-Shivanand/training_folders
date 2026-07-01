"""
Observer Pattern – concrete observer that keeps an in-memory audit log.
SRP  – only responsible for logging events.
"""
from interfaces.observable import LibraryObserver


class AuditObserver(LibraryObserver):

    def __init__(self):
        self.__log: list[str] = []

    def update(self, event: str, data: dict) -> None:
        entry = f"[AUDIT] Event={event} | Data={data}"
        self.__log.append(entry)
        print(entry)

    def get_log(self) -> list[str]:
        return list(self.__log)
