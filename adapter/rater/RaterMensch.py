from domain.spielbrett.Code import Code
from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Farbe import Farbe
from ports.RaterPort import RaterPort


class RaterMensch(RaterPort):
    """Menschliche Implementierung von RaterPort und RaterEingabePort.

    Eingaben werden über die UI gesammelt und bei raten() als Code zurückgegeben.
    """

    def __init__(self):
        """Initialisiert den menschlichen Rater mit einem leeren Versuch."""
        self._aktueller_rat: list[Farbe] = []
        self._letzte_bewertung: Bewertung | None = None

    def farbe_hinzufuegen(self, farben: list[Farbe]) -> None:
        """Setzt die Farben für den aktuellen Rateversuch.

        Args:
            farben: Eine Liste von Farben, die für den Zug gesetzt werden sollen.
        """
        self._aktueller_rat = farben

    def farbe_entfernen(self) -> None:
        """Entfernt die zuletzt hinzugefügte Farbe."""
        if self._aktueller_rat:
            self._aktueller_rat.pop()

    def zuruecksetzen(self) -> None:
        """Setzt den aktuellen Rateversuch zurück."""
        self._aktueller_rat = []

    def bewertung_setzen(self, bewertung: Bewertung) -> None:
        """Speichert die Bewertung des letzten Ratecodes.

        Args:
            bewertung: Die vom Codierer berechnete Bewertung.
        """
        self._letzte_bewertung = bewertung

    def raten(self) -> Code:
        """ "Gibt den aktuellen Rateversuch als Code zurück und setzt ihn danach zurück.

        Returns:
            Ein code, das die ausgewählten Farben enthält.
        """
        code = Code(self._aktueller_rat.copy(), len(self._aktueller_rat))
        self.zuruecksetzen()
        return code
