from abc import ABC, abstractmethod


class SpielSteuerungPort(ABC):
    @abstractmethod
    def starten(self):
        pass

    @abstractmethod
    def fortsetzen(self):
        pass

    @abstractmethod
    def abbrechen(self):
        pass