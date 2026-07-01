import unittest
from unittest.mock import patch
from observers.sms_notification import SMSNotification
from observers.email_notification import EmailNotification
from services.bank_service import BankService


class TestSMSNotification(unittest.TestCase):

    @patch("builtins.print")
    def test_sms_update(self, mock_print):
        sms = SMSNotification()
        sms.update("Transaction completed for John")
        mock_print.assert_called_with("SMS ALERT: Transaction completed for John")


class TestEmailNotification(unittest.TestCase):

    @patch("builtins.print")
    def test_email_update(self, mock_print):
        email = EmailNotification()
        email.update("Transaction completed for John")
        mock_print.assert_called_with("EMAIL ALERT: Transaction completed for John")


class TestBankService(unittest.TestCase):

    def setUp(self):
        # Reset observers before each test
        BankService.observers = []

    def test_add_observer(self):
        sms = SMSNotification()
        BankService.add_observer(sms)
        self.assertIn(sms, BankService.observers)

    def test_notify_all_observers(self):
        sms = SMSNotification()
        email = EmailNotification()
        BankService.add_observer(sms)
        BankService.add_observer(email)

        with patch.object(sms, "update") as mock_sms, \
             patch.object(email, "update") as mock_email:
            BankService.notify_observers("Test message")
            mock_sms.assert_called_once_with("Test message")
            mock_email.assert_called_once_with("Test message")

    def test_no_observers_no_error(self):
        # Should not raise any exception
        BankService.notify_observers("Test message")

    def test_multiple_observers_added(self):
        BankService.add_observer(SMSNotification())
        BankService.add_observer(EmailNotification())
        self.assertEqual(len(BankService.observers), 2)


if __name__ == "__main__":
    unittest.main()
