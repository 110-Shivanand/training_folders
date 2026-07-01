from abc import ABC, abstractmethod


class ATMState(ABC):

    @abstractmethod
    def handle(self):
        pass
