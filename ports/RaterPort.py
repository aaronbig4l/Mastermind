# pylint: disable=invalid-name, missing-function-docstring, missing-module-docstring, missing-class-docstring
from abc import ABC, abstractmethod

from domain.spielbrett.Farbe import Farbe


class RaterPort(ABC):
    @property
    def ist_mensch(self) -> bool:
        return False

    @abstractmethod
    def bewertung_setzen(self, bewertung):
        pass

    @abstractmethod
    def raten(self):
        pass

    def farbe_hinzufuegen(self, farben: list[Farbe]) -> None:
        """Optional: Setzt Farben für den nächsten Rateversuch.

        Nur relevant für menschliche Rater. KI ignoriert dies.
        """
        pass
