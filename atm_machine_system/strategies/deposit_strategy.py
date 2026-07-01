from interfaces.transaction_strategy import TransactionStrategy


class DepositStrategy(TransactionStrategy):

    def execute(self, account):
        amount = float(input("Enter deposit amount: "))
        account.balance += amount
        message = f"Deposited ₹{amount}"
        account.add_transaction(message)
        print(message)
