from states.atm_state import ATMState


class AuthenticatedState(ATMState):

    def handle(self):
        print("User authenticated")
