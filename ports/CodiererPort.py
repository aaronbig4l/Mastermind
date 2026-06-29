from abc import ABC, abstractmethod
from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Geheimcode import Geheimcode
from domain.spielbrett.Ratecode import Ratecode


class CodiererPort(ABC):

    @abstractmethod
    def geheim_erstellen(self) -> Geheimcode:
        pass

    @abstractmethod
    def vergleichen(self, rat: Ratecode, geheim: Geheimcode) -> Bewertung:
        pass

    def feedback_setzen(self, bewertung: Bewertung) -> None:
        """Optional: Manuelle Bewertung setzen. Nur für CodiererMensch."""
        pass

    def set_on_ratecode_erhalten(self, callback) -> None:
        """Optional: Callback wenn ein Ratecode empfangen wird. Nur für CodiererMensch."""
        pass
