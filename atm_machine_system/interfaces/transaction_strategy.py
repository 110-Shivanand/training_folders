from abc import ABC, abstractmethod


class TransactionStrategy(ABC):

    @abstractmethod
    def execute(self, account):
        pass
