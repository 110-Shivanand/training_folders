from factory.transaction_factory import TransactionFactory
from services.bank_service import BankService


class ATMService:

    def perform_transaction(self, account):
        while True:
            print("\n===== ATM MENU =====")
            print("1. Withdraw")
            print("2. Deposit")
            print("3. Check Balance")
            print("4. Change PIN")
            print("5. Mini Statement")
            print("6. Exit")

            choice = input("Enter choice: ")

            if choice == "6":
                print("Thank you for using ATM")
                break

            elif choice == "5":
                print("\nTransaction History")
                for transaction in account.transactions:
                    print(transaction)
                continue

            strategy = TransactionFactory.get_transaction(choice)

            if strategy:
                strategy.execute(account)
                BankService.notify_observers(
                    f"Transaction completed for {account.name}"
                )
            else:
                print("Invalid choice")
