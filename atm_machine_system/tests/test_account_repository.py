import unittest
from models.account import Account
from repository.account_repository import AccountRepository


class TestAccountRepository(unittest.TestCase):

    def setUp(self):
        # Clear repository before each test
        AccountRepository.accounts = {}
        self.account = Account("ACC001", "John", "1234", 5000)

    def test_add_and_get_account(self):
        AccountRepository.add_account(self.account)
        result = AccountRepository.get_account("ACC001")
        self.assertEqual(result, self.account)

    def test_get_nonexistent_account_returns_none(self):
        result = AccountRepository.get_account("INVALID")
        self.assertIsNone(result)

    def test_add_multiple_accounts(self):
        acc2 = Account("ACC002", "Jane", "5678", 3000)
        AccountRepository.add_account(self.account)
        AccountRepository.add_account(acc2)
        self.assertEqual(AccountRepository.get_account("ACC001"), self.account)
        self.assertEqual(AccountRepository.get_account("ACC002"), acc2)

    def test_overwrite_existing_account(self):
        AccountRepository.add_account(self.account)
        new_account = Account("ACC001", "John Updated", "9999", 9000)
        AccountRepository.add_account(new_account)
        result = AccountRepository.get_account("ACC001")
        self.assertEqual(result.name, "John Updated")


if __name__ == "__main__":
    unittest.main()
