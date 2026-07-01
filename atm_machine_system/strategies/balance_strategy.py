from interfaces.transaction_strategy import TransactionStrategy


class BalanceStrategy(TransactionStrategy):

    def execute(self, account):
        print(f"Available Balance: ₹{account.balance}")
