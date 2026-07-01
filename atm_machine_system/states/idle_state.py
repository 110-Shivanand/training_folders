from states.atm_state import ATMState


class IdleState(ATMState):

    def handle(self):
        print("ATM is idle")
