import unittest
from unittest.mock import patch
from states.idle_state import IdleState
from states.card_inserted_state import CardInsertedState
from states.authenticated_state import AuthenticatedState


class TestIdleState(unittest.TestCase):

    @patch("builtins.print")
    def test_handle_prints_idle(self, mock_print):
        state = IdleState()
        state.handle()
        mock_print.assert_called_with("ATM is idle")


class TestCardInsertedState(unittest.TestCase):

    @patch("builtins.print")
    def test_handle_prints_card_inserted(self, mock_print):
        state = CardInsertedState()
        state.handle()
        mock_print.assert_called_with("Card inserted")


class TestAuthenticatedState(unittest.TestCase):

    @patch("builtins.print")
    def test_handle_prints_authenticated(self, mock_print):
        state = AuthenticatedState()
        state.handle()
        mock_print.assert_called_with("User authenticated")


if __name__ == "__main__":
    unittest.main()
