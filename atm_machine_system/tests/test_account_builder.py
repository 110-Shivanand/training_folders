import unittest
from models.account_builder import AccountBuilder


class TestAccountBuilder(unittest.TestCase):

    def test_build_with_required_fields(self):
        account = (AccountBuilder()
                   .set_account_number("ACC001")
                   .set_name("John")
                   .set_pin("1234")
                   .build())

        self.assertEqual(account.account_number, "ACC001")
        self.assertEqual(account.name, "John")
        self.assertEqual(account.pin, "1234")

    def test_default_balance_is_zero(self):
        account = (AccountBuilder()
                   .set_account_number("ACC001")
                   .set_name("John")
                   .set_pin("1234")
                   .build())

        self.assertEqual(account.balance, 0)

    def test_default_account_type_is_savings(self):
        account = (AccountBuilder()
                   .set_account_number("ACC001")
                   .set_name("John")
                   .set_pin("1234")
                   .build())

        self.assertEqual(account.account_type, "savings")

    def test_default_daily_limit(self):
        account = (AccountBuilder()
                   .set_account_number("ACC001")
                   .set_name("John")
                   .set_pin("1234")
                   .build())

        self.assertEqual(account.daily_limit, 10000)

    def test_default_is_active_true(self):
        account = (AccountBuilder()
                   .set_account_number("ACC001")
                   .set_name("John")
                   .set_pin("1234")
                   .build())

        self.assertTrue(account.is_active)

    def test_build_with_all_fields(self):
        account = (AccountBuilder()
                   .set_account_number("ACC002")
                   .set_name("Jane")
                   .set_pin("5678")
                   .set_balance(8000)
                   .set_account_type("current")
                   .set_daily_limit(20000)
                   .set_active(True)
                   .set_phone_number("9999999999")
                   .set_email("jane@mail.com")
                   .set_overdraft_limit(500)
                   .build())

        self.assertEqual(account.account_number, "ACC002")
        self.assertEqual(account.balance, 8000)
        self.assertEqual(account.account_type, "current")
        self.assertEqual(account.daily_limit, 20000)
        self.assertEqual(account.phone_number, "9999999999")
        self.assertEqual(account.email, "jane@mail.com")
        self.assertEqual(account.overdraft_limit, 500)

    def test_missing_account_number_raises_error(self):
        with self.assertRaises(ValueError):
            (AccountBuilder()
             .set_name("John")
             .set_pin("1234")
             .build())

    def test_missing_name_raises_error(self):
        with self.assertRaises(ValueError):
            (AccountBuilder()
             .set_account_number("ACC001")
             .set_pin("1234")
             .build())

    def test_missing_pin_raises_error(self):
        with self.assertRaises(ValueError):
            (AccountBuilder()
             .set_account_number("ACC001")
             .set_name("John")
             .build())

    def test_method_chaining_returns_builder(self):
        builder = AccountBuilder()
        result = builder.set_account_number("ACC001")
        self.assertIsInstance(result, AccountBuilder)

    def test_inactive_account(self):
        account = (AccountBuilder()
                   .set_account_number("ACC001")
                   .set_name("John")
                   .set_pin("1234")
                   .set_active(False)
                   .build())

        self.assertFalse(account.is_active)


if __name__ == "__main__":
    unittest.main()
