class BankService:

    observers = []

    @classmethod
    def add_observer(cls, observer):
        cls.observers.append(observer)

    @classmethod
    def notify_observers(cls, message):
        for observer in cls.observers:
            observer.update(message)
