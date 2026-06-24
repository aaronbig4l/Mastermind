from ports.RaterPort import RaterPort
from ports.RaterEingabePort import RaterEingabePort
from domain.spielbrett.Code import Code


class RaterMensch(RaterPort, RaterEingabePort):
    """Menschliche Implementierung von RaterPort und RaterEingabePort.
    Eingaben werden über die UI gesammelt und bei raten() als Code zurückgegeben."""

    def __init__(self):
        self._aktueller_rat = []
        self._letzte_bewertung = None

    def farbe_hinzufuegen(self, farben):
        """Fügt eine Farbe zum aktuellen Rateversuch hinzu."""
        self._aktueller_rat = farben
        #self._aktueller_rat.append(farbe)

    def farbe_entfernen(self):
        """Entfernt die zuletzt hinzugefügte Farbe."""
        if self._aktueller_rat:
            self._aktueller_rat.pop()

    def zuruecksetzen(self):
        """Setzt den aktuellen Rateversuch zurück."""
        self._aktueller_rat = []

    def bewertung_setzen(self, bewertung):
        print("BEWERTUNG_SETZEN AUFGERUFEN")
        self._letzte_bewertung = bewertung
        print("Bewertung",bewertung.to_string())

        """Mensch sieht die Bewertung über die UI"""
        pass

    def raten(self):
        print("RATER.RATEN AUFGERUFEN")
        """Gibt den aktuellen Rateversuch als Code zurück und setzt ihn danach zurück."""
        code = Code(self._aktueller_rat.copy(), len(self._aktueller_rat))

        print("AKTUELLER RAT:", self._aktueller_rat)
    
        self.zuruecksetzen()

        print("CODE",code.to_string())
        return code
