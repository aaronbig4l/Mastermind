from domain.spielbrett.Geheimcode import Geheimcode
from domain.spielbrett.Rateversuch import Rateversuch


class Brett:
    """Stellt ein Brett für das Spiel Superhirn dar"""

    def __init__(
        self, anzahl_positionen: int, anzahl_farben: int, anzahl_versuche: int
    ):
        """Initalisiert das Brett auf dem Gespielt wird

        Args:
            anzahl_positionen: Wie viele positionen ein Code haben soll
            anzahl_farben: Mit wie vielen Farben geraten werden soll
            anzahl_versuche: Wie viele maximale Versuche der Rater haben darf
        """
        self.rate_versuche: list[Rateversuch] = []
        self.anzahl_positionen = anzahl_positionen
        self.anzahl_farben = anzahl_farben
        self.anzahl_versuche = anzahl_versuche
        self.geheimcode: Geheimcode | None = None

    def versuch_hinzufuegen(self, rateversuch: Rateversuch) -> None:
        """Fügt ein Rateversuch zum Brett hinzu

        Args:
            rateversuch: Der hinzuzufügende Rateversuch
        """
        self.rate_versuche.append(rateversuch)
