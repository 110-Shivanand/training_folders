"""
Utility script — run once to generate bcrypt hashes for the fake user DB.
Usage: python seed_passwords.py
"""

from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

passwords = {"alice": "secret", "bob": "secret"}

for user, pw in passwords.items():
    print(f"{user}: {pwd_context.hash(pw)}")
