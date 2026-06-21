from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Code import Code
from ports.CodiererPort import CodiererPort


class CodiererMensch(CodiererPort):
    def geheim_erstellen(self) -> Code:
        pass

    def vergleichen(self, rat: Code, geheim: Code) -> Bewertung:
        pass

