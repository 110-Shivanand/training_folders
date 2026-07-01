"""
Strategy Pattern – concrete strategy: faculty borrow limit.
"""
from interfaces.borrow_limit_strategy import BorrowLimitStrategy


class FacultyBorrowStrategy(BorrowLimitStrategy):

    def get_max_limit(self) -> int:
        return 5
