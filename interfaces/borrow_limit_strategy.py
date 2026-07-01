"""
Strategy Pattern – interface for pluggable borrow-limit algorithms.
OCP  – new limit rules can be added without touching Member.
DIP  – Member depends on this abstraction, not on concrete limits.
"""
from abc import ABC, abstractmethod


class BorrowLimitStrategy(ABC):

    @abstractmethod
    def get_max_limit(self) -> int:
        pass
