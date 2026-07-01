"""
LSP – Student is a fully substitutable Member.
Strategy Pattern – receives StudentBorrowStrategy by default.
"""
from models.member import Member
from strategies.student_borrow_strategy import StudentBorrowStrategy
from interfaces.borrow_limit_strategy import BorrowLimitStrategy


class Student(Member):

    def __init__(self, member_id: int, name: str,
                 strategy: BorrowLimitStrategy = None):
        super().__init__(member_id, name, strategy or StudentBorrowStrategy())

    def get_role(self) -> str:
        return "Student"
