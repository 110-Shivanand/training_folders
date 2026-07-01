from models.account import Account


class AccountBuilder:
    """
    Builder pattern for constructing Account objects step by step.
    Allows optional fields to be set individually before calling build().
    """

    def __init__(self):
        self._account_number = None
        self._name = None
        self._pin = None
        self._balance = 0
        self._account_type = "savings"
        self._daily_limit = 10000
        self._is_active = True
        self._phone_number = None
        self._email = None
        self._overdraft_limit = 0

    def set_account_number(self, account_number):
        self._account_number = account_number
        return self                              # enables method chaining

    def set_name(self, name):
        self._name = name
        return self

    def set_pin(self, pin):
        self._pin = pin
        return self

    def set_balance(self, balance):
        self._balance = balance
        return self

    def set_account_type(self, account_type):
        self._account_type = account_type
        return self

    def set_daily_limit(self, daily_limit):
        self._daily_limit = daily_limit
        return self

    def set_active(self, is_active):
        self._is_active = is_active
        return self

    def set_phone_number(self, phone_number):
        self._phone_number = phone_number
        return self

    def set_email(self, email):
        self._email = email
        return self

    def set_overdraft_limit(self, overdraft_limit):
        self._overdraft_limit = overdraft_limit
        return self

    def build(self):
        # Validate required fields before building
        if not self._account_number:
            raise ValueError("Account number is required")
        if not self._name:
            raise ValueError("Account holder name is required")
        if not self._pin:
            raise ValueError("PIN is required")

        return Account(
            account_number=self._account_number,
            name=self._name,
            pin=self._pin,
            balance=self._balance,
            account_type=self._account_type,
            daily_limit=self._daily_limit,
            is_active=self._is_active,
            phone_number=self._phone_number,
            email=self._email,
            overdraft_limit=self._overdraft_limit
        )
