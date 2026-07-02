from abc import ABC, abstractmethod

from domain.spielbrett.Brett import Brett
from ports.CodiererPort import CodiererPort
from ports.RaterPort import RaterPort


class Spielmodus(ABC):
    """Stellt die Schnittstelle für die Spielmodis da"""

    @abstractmethod
    def spielzug(self, brett: Brett, codierer: CodiererPort, rater: RaterPort):
        """Führt einen Spielzug für den jeweligen Spielmodus aus.

            Regelt den Ablauf zwischen den Codierer und Rater und ermittelt den Spielstand

        Args:
            brett: Das Brett auf dem gespielt werden soll
            codierer: Der Codierer der diesen Spiezug durchführen soll
            rater: Der Rater der diesen Spielzug durchführen soll

        Returns:
            Der resultierende Spielstand nach diesem Spielzug
        """
        pass
