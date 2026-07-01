from strategies.withdraw_strategy import WithdrawStrategy
from strategies.deposit_strategy import DepositStrategy
from strategies.balance_strategy import BalanceStrategy
from strategies.pin_change_strategy import PinChangeStrategy


class TransactionFactory:

    @staticmethod
    def get_transaction(choice):
        transactions = {
            "1": WithdrawStrategy(),
            "2": DepositStrategy(),
            "3": BalanceStrategy(),
            "4": PinChangeStrategy()
        }

        return transactions.get(choice)
