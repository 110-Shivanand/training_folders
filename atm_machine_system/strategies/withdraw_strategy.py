from interfaces.transaction_strategy import TransactionStrategy


class WithdrawStrategy(TransactionStrategy):

    def execute(self, account):
        amount = float(input("Enter amount to withdraw: "))

        if amount > account.balance:
            print("Insufficient balance")
            return

        account.balance -= amount
        message = f"Withdrawn ₹{amount}"
        account.add_transaction(message)
        print(message)
