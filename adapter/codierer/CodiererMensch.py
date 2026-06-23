from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Code import Code
from ports.CodiererPort import CodiererPort


class CodiererMensch(CodiererPort):
    def __init__(self, anzahl_positionen: int):
        self.anzahl_positionen = anzahl_positionen

    def geheim_erstellen(self) -> Code:
        pass

    def vergleichen(self, rat: Code, geheim: Code) -> Bewertung:
        pass

