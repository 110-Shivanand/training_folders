import unittest
from models.account import Account


class TestAccount(unittest.TestCase):

    def setUp(self):
        self.account = Account("ACC001", "John", "1234", 5000)

    def test_initial_balance(self):
        self.assertEqual(self.account.balance, 5000)

    def test_initial_transactions_empty(self):
        self.assertEqual(self.account.transactions, [])

    def test_account_number(self):
        self.assertEqual(self.account.account_number, "ACC001")

    def test_account_name(self):
        self.assertEqual(self.account.name, "John")

    def test_account_pin(self):
        self.assertEqual(self.account.pin, "1234")

    def test_add_transaction(self):
        self.account.add_transaction("Withdrawn ₹500")
        self.assertIn("Withdrawn ₹500", self.account.transactions)

    def test_add_multiple_transactions(self):
        self.account.add_transaction("Deposited ₹1000")
        self.account.add_transaction("Withdrawn ₹200")
        self.assertEqual(len(self.account.transactions), 2)

    def test_default_balance_is_zero(self):
        acc = Account("ACC002", "Jane", "0000")
        self.assertEqual(acc.balance, 0)


if __name__ == "__main__":
    unittest.main()
