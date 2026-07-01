import unittest
from factory.transaction_factory import TransactionFactory
from strategies.withdraw_strategy import WithdrawStrategy
from strategies.deposit_strategy import DepositStrategy
from strategies.balance_strategy import BalanceStrategy
from strategies.pin_change_strategy import PinChangeStrategy


class TestTransactionFactory(unittest.TestCase):

    def test_choice_1_returns_withdraw(self):
        strategy = TransactionFactory.get_transaction("1")
        self.assertIsInstance(strategy, WithdrawStrategy)

    def test_choice_2_returns_deposit(self):
        strategy = TransactionFactory.get_transaction("2")
        self.assertIsInstance(strategy, DepositStrategy)

    def test_choice_3_returns_balance(self):
        strategy = TransactionFactory.get_transaction("3")
        self.assertIsInstance(strategy, BalanceStrategy)

    def test_choice_4_returns_pin_change(self):
        strategy = TransactionFactory.get_transaction("4")
        self.assertIsInstance(strategy, PinChangeStrategy)

    def test_invalid_choice_returns_none(self):
        strategy = TransactionFactory.get_transaction("99")
        self.assertIsNone(strategy)

    def test_empty_choice_returns_none(self):
        strategy = TransactionFactory.get_transaction("")
        self.assertIsNone(strategy)


if __name__ == "__main__":
    unittest.main()
