from abc import ABC, abstractmethod
from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Geheimcode import Geheimcode
from domain.spielbrett.Ratecode import Ratecode


class CodiererPort(ABC):
    """Abstract Class des Codierer Port die den Codierer für Superhirn darstellt"""

    @abstractmethod
    def geheim_erstellen(self) -> Geheimcode:
        """Erstellt den Geheimcode der vom Rater erraten werden muss

        Returns:
            Der zu erratende Geheimcode
        """
        pass

    @abstractmethod
    def vergleichen(self, rat: Ratecode, geheim: Geheimcode) -> Bewertung:
        """Vergleicht den Ratecode mit dem Geheimcode und gibt eine Bewertung ab

        Args:
            rat: Der zu bewertende Ratecode
            geheim: Der Geheimcode mit dem der Ratecode verglichen wird

        Returns:
            Die Bewertung des Ratecodes
        """
        pass

    def feedback_setzen(self, bewertung: Bewertung) -> None:
        """Optional: Manuelle Bewertung setzen. Nur für CodiererMensch.

        Args:
            bewertung: Die zusetzende Bewertung
        """
        pass

    def set_on_ratecode_erhalten(self, callback) -> None:
        """Optional: Callback wenn ein Ratecode empfangen wird. Nur für CodiererMensch.

        Args:
            callback: Der Callback für wenn ein Ratecode empfangen wurde.
        """
        pass
