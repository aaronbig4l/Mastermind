from abc import ABC, abstractmethod
from domain.SpielZustand import SpielZustand


class SpielSteuerungPort(ABC):
    """Driving Port: Controller steuert das Spiel."""

    @abstractmethod
    def starten(self) -> None:
        pass

    @abstractmethod
    def fortsetzen(self) -> None:
        pass

    @abstractmethod
    def abbrechen(self) -> None:
        pass

    @abstractmethod
    def spielzug_ausfuehren(self) -> SpielZustand:
        pass

    @abstractmethod
    def pausieren(self) -> None:
        pass