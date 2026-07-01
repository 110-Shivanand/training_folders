from interfaces.transaction_strategy import TransactionStrategy


class PinChangeStrategy(TransactionStrategy):

    def execute(self, account):
        old_pin = input("Enter old PIN: ")

        if old_pin != account.pin:
            print("Incorrect PIN")
            return

        new_pin = input("Enter new PIN: ")
        account.pin = new_pin
        print("PIN changed successfully")
