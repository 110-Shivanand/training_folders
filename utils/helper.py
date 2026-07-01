"""
SRP – Utility helpers for input parsing; no business logic here.
"""


def read_int(prompt: str) -> int | None:
    """Read an integer from stdin; return None on invalid input."""
    try:
        return int(input(prompt).strip())
    except ValueError:
        print("  Invalid input – please enter a number.")
        return None


def read_str(prompt: str) -> str:
    """Read a non-empty string from stdin."""
    return input(prompt).strip()
