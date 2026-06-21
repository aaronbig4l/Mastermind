from abc import ABC, abstractmethod
from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Code import Code


class CodiererPort(ABC):

    @abstractmethod
    def geheim_erstellen(self) -> Code:
        pass

    @abstractmethod
    def vergleichen(self,rat:Code, geheim:Code) -> Bewertung:
        pass
