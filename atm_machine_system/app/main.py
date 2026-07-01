from models.account_builder import AccountBuilder
from repository.account_repository import AccountRepository
from services.atm_service import ATMService
from services.bank_service import BankService
from observers.sms_notification import SMSNotification
from observers.email_notification import EmailNotification


def create_account():
    print("\n===== CREATE ACCOUNT =====")
    acc_no = input("Enter account number: ")
    name = input("Enter account holder name: ")
    pin = input("Set 4-digit PIN: ")
    balance = float(input("Enter initial balance: "))
    account_type = input("Account type (savings/current) [default: savings]: ") or "savings"
    daily_limit = input("Daily withdrawal limit [default: 10000]: ")
    daily_limit = float(daily_limit) if daily_limit else 10000
    phone = input("Phone number (optional): ") or None
    email = input("Email address (optional): ") or None

    account = (AccountBuilder()
               .set_account_number(acc_no)
               .set_name(name)
               .set_pin(pin)
               .set_balance(balance)
               .set_account_type(account_type)
               .set_daily_limit(daily_limit)
               .set_phone_number(phone)
               .set_email(email)
               .build())

    AccountRepository.add_account(account)
    print("Account created successfully")
    print(account)


def login():
    print("\n===== ATM LOGIN =====")
    acc_no = input("Enter account number: ")
    pin = input("Enter PIN: ")

    account = AccountRepository.get_account(acc_no)

    if not account:
        print("Account not found")
        return None

    if account.pin != pin:
        print("Incorrect PIN")
        return None

    print(f"Welcome {account.name}")
    return account


def main():
    BankService.add_observer(SMSNotification())
    BankService.add_observer(EmailNotification())

    atm_service = ATMService()

    while True:
        print("\n===== ATM SYSTEM =====")
        print("1. Create Account")
        print("2. Login")
        print("3. Exit")

        choice = input("Enter choice: ")

        if choice == "1":
            create_account()

        elif choice == "2":
            account = login()
            if account:
                atm_service.perform_transaction(account)

        elif choice == "3":
            print("Exiting ATM")
            break

        else:
            print("Invalid choice")


if __name__ == "__main__":
    main()
