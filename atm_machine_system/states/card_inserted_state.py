from states.atm_state import ATMState


class CardInsertedState(ATMState):

    def handle(self):
        print("Card inserted")
