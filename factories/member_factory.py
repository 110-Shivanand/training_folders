"""
Factory Pattern – centralises member creation.
OCP  – add a new member type here without touching callers.
DIP  – callers depend on Member abstraction.
"""
from models.student import Student
from models.faculty import Faculty
from models.member import Member


class MemberFactory:

    @staticmethod
    def create(member_type: str, member_id: int, name: str) -> Member:
        """
        member_type : 'student' | 'faculty'
        """
        t = member_type.lower()

        if t == "student":
            return Student(member_id, name)
        if t == "faculty":
            return Faculty(member_id, name)

        raise ValueError(f"MemberFactory: unknown member type '{member_type}'")
