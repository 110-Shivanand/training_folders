class AccountRepository:

    accounts = {}

    @classmethod
    def add_account(cls, account):
        cls.accounts[account.account_number] = account

    @classmethod
    def get_account(cls, account_number):
        return cls.accounts.get(account_number)
