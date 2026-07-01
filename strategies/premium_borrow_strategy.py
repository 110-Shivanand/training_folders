"""
Strategy Pattern – concrete strategy: premium member borrow limit.
Used by the Decorator to give extra borrowing capacity.
"""
from interfaces.borrow_limit_strategy import BorrowLimitStrategy


class PremiumBorrowStrategy(BorrowLimitStrategy):

    def __init__(self, base_strategy: BorrowLimitStrategy, extra: int = 5):
        self.__base     = base_strategy
        self.__extra    = extra

    def get_max_limit(self) -> int:
        return self.__base.get_max_limit() + self.__extra
