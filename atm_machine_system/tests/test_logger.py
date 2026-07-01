import unittest
from unittest.mock import patch
from singleton.logger import Logger


class TestLogger(unittest.TestCase):

    def test_singleton_same_instance(self):
        logger1 = Logger()
        logger2 = Logger()
        self.assertIs(logger1, logger2)

    def test_singleton_same_id(self):
        logger1 = Logger()
        logger2 = Logger()
        self.assertEqual(id(logger1), id(logger2))

    @patch("builtins.print")
    def test_log_output(self, mock_print):
        logger = Logger()
        logger.log("Test message")
        mock_print.assert_called_with("[LOG]: Test message")

    @patch("builtins.print")
    def test_log_multiple_messages(self, mock_print):
        logger = Logger()
        logger.log("First")
        logger.log("Second")
        self.assertEqual(mock_print.call_count, 2)


if __name__ == "__main__":
    unittest.main()
