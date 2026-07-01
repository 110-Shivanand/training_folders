"""
Decorator Pattern – wraps any Member and upgrades its borrow limit.
OCP  – adds behaviour without modifying Member or its subclasses.
LSP  – PremiumMemberDecorator is substitutable wherever Member is expected.
Strategy Pattern – swaps the wrapped member's strategy with PremiumBorrowStrategy.
"""
from models.member import Member
from strategies.premium_borrow_strategy import PremiumBorrowStrategy


class PremiumMemberDecorator(Member):
    """
    Wraps an existing Member and gives it a higher borrow limit.

    Usage:
        student = Student(1, "Alice")
        premium = PremiumMemberDecorator(student, extra=5)
        # premium now has limit = student.get_max_limit() + 5
    """

    def __init__(self, member: Member, extra: int = 5):
        # Reuse the wrapped member's strategy, boosted by PremiumBorrowStrategy
        premium_strategy = PremiumBorrowStrategy(member._strategy, extra)
        super().__init__(member.get_id(), member.get_name(), premium_strategy)

        # Carry over already-borrowed books
        self._borrowed_books = member.get_borrowed_books()
        self.__wrapped = member

    def get_role(self) -> str:
        return f"Premium {self.__wrapped.get_role()}"
