"""
LSP – Faculty is a fully substitutable Member.
Strategy Pattern – receives FacultyBorrowStrategy by default.
"""
from models.member import Member
from strategies.faculty_borrow_strategy import FacultyBorrowStrategy
from interfaces.borrow_limit_strategy import BorrowLimitStrategy


class Faculty(Member):

    def __init__(self, member_id: int, name: str,
                 strategy: BorrowLimitStrategy = None):
        super().__init__(member_id, name, strategy or FacultyBorrowStrategy())

    def get_role(self) -> str:
        return "Faculty"
