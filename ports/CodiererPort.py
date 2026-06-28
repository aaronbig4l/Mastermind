from abc import ABC, abstractmethod
from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Geheimcode import Geheimcode
from domain.spielbrett.Ratecode import Ratecode


class CodiererPort(ABC):
    @property
    def ist_mensch(self) -> bool:
        return False

    @abstractmethod
    def geheim_erstellen(self) -> Geheimcode:
        pass

    @abstractmethod
    def vergleichen(self, rat: Ratecode, geheim: Geheimcode) -> Bewertung:
        pass