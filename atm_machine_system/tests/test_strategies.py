import unittest
from unittest.mock import patch
from models.account import Account
from strategies.withdraw_strategy import WithdrawStrategy
from strategies.deposit_strategy import DepositStrategy
from strategies.balance_strategy import BalanceStrategy
from strategies.pin_change_strategy import PinChangeStrategy


class TestWithdrawStrategy(unittest.TestCase):

    def setUp(self):
        self.account = Account("ACC001", "John", "1234", 5000)
        self.strategy = WithdrawStrategy()

    @patch("builtins.input", return_value="1000")
    def test_successful_withdrawal(self, mock_input):
        self.strategy.execute(self.account)
        self.assertEqual(self.account.balance, 4000)

    @patch("builtins.input", return_value="1000")
    def test_withdrawal_adds_transaction(self, mock_input):
        self.strategy.execute(self.account)
        self.assertIn("Withdrawn ₹1000.0", self.account.transactions)

    @patch("builtins.input", return_value="9000")
    def test_withdrawal_insufficient_balance(self, mock_input):
        self.strategy.execute(self.account)
        self.assertEqual(self.account.balance, 5000)  # balance unchanged

    @patch("builtins.input", return_value="9000")
    def test_withdrawal_insufficient_no_transaction(self, mock_input):
        self.strategy.execute(self.account)
        self.assertEqual(len(self.account.transactions), 0)


class TestDepositStrategy(unittest.TestCase):

    def setUp(self):
        self.account = Account("ACC001", "John", "1234", 5000)
        self.strategy = DepositStrategy()

    @patch("builtins.input", return_value="2000")
    def test_successful_deposit(self, mock_input):
        self.strategy.execute(self.account)
        self.assertEqual(self.account.balance, 7000)

    @patch("builtins.input", return_value="2000")
    def test_deposit_adds_transaction(self, mock_input):
        self.strategy.execute(self.account)
        self.assertIn("Deposited ₹2000.0", self.account.transactions)

    @patch("builtins.input", return_value="0")
    def test_deposit_zero_amount(self, mock_input):
        self.strategy.execute(self.account)
        self.assertEqual(self.account.balance, 5000)


class TestBalanceStrategy(unittest.TestCase):

    def setUp(self):
        self.account = Account("ACC001", "John", "1234", 5000)
        self.strategy = BalanceStrategy()

    @patch("builtins.print")
    def test_balance_display(self, mock_print):
        self.strategy.execute(self.account)
        mock_print.assert_called_with("Available Balance: ₹5000")

    def test_balance_does_not_modify_account(self):
        self.strategy.execute(self.account)
        self.assertEqual(self.account.balance, 5000)


class TestPinChangeStrategy(unittest.TestCase):

    def setUp(self):
        self.account = Account("ACC001", "John", "1234", 5000)
        self.strategy = PinChangeStrategy()

    @patch("builtins.input", side_effect=["1234", "9999"])
    def test_successful_pin_change(self, mock_input):
        self.strategy.execute(self.account)
        self.assertEqual(self.account.pin, "9999")

    @patch("builtins.input", side_effect=["wrong_pin", "9999"])
    def test_wrong_old_pin(self, mock_input):
        self.strategy.execute(self.account)
        self.assertEqual(self.account.pin, "1234")  # pin unchanged

    @patch("builtins.input", side_effect=["1234", "0000"])
    def test_pin_change_to_new_value(self, mock_input):
        self.strategy.execute(self.account)
        self.assertNotEqual(self.account.pin, "1234")


if __name__ == "__main__":
    unittest.main()
