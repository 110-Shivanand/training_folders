"""
Strategy Pattern – concrete strategy: student borrow limit.
"""
from interfaces.borrow_limit_strategy import BorrowLimitStrategy


class StudentBorrowStrategy(BorrowLimitStrategy):

    def get_max_limit(self) -> int:
        return 3
