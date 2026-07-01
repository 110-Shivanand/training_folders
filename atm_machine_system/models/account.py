class Account:

    def __init__(self, account_number, name, pin, balance=0,
                 account_type="savings", daily_limit=10000,
                 is_active=True, phone_number=None,
                 email=None, overdraft_limit=0):

        self.account_number = account_number
        self.name = name
        self.pin = pin
        self.balance = balance
        self.account_type = account_type
        self.daily_limit = daily_limit
        self.is_active = is_active
        self.phone_number = phone_number
        self.email = email
        self.overdraft_limit = overdraft_limit
        self.transactions = []

    def add_transaction(self, message):
        self.transactions.append(message)

    def __str__(self):
        return (f"Account[{self.account_number}] | Name: {self.name} | "
                f"Type: {self.account_type} | Balance: ₹{self.balance} | "
                f"Daily Limit: ₹{self.daily_limit} | Active: {self.is_active}")
