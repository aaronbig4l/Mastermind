from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Code import Code
from domain.spielbrett.Geheimcode import Geheimcode
from ports.CodiererPort import CodiererPort


class CodiererMensch(CodiererPort):
    def __init__(self, anzahl_positionen: int, geheimcode: Geheimcode):
        self._geheimcode = geheimcode
        self.anzahl_positionen = anzahl_positionen

    @property
    def ist_mensch(self) -> bool:
        return True

    def geheim_erstellen(self) -> Geheimcode:
        """Gibt den gesetzten Code zurück."""
        return self._geheimcode

    def vergleichen(self, rat: Code, geheim: Code) -> Bewertung:
        pass

