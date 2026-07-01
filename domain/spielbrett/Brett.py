from domain.spielbrett.Geheimcode import Geheimcode
from domain.spielbrett.Rateversuch import Rateversuch


class Brett:
    def __init__(
        self, anzahl_positionen: int, anzahl_farben: int, anzahl_versuche: int
    ):
        self.rate_versuche: list[Rateversuch] = []
        self.anzahl_positionen = anzahl_positionen
        self.anzahl_farben = anzahl_farben
        self.anzahl_versuche = anzahl_versuche
        self.geheimcode: Geheimcode | None = None

    def versuch_hinzufuegen(self, rateversuch: Rateversuch) -> None:
        self.rate_versuche.append(rateversuch)
