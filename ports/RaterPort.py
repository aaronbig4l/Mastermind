from abc import ABC, abstractmethod

from domain.spielbrett.Farbe import Farbe


class RaterPort(ABC):
    """Abstract Class des Rater Port die den Rater für Superhirn darstellt"""

    @abstractmethod
    def bewertung_setzen(self, bewertung):
        """Speichert die Bewertung des letzten Zugs.

        Args
            bewertung: Bewertung des Rateversuchs
        """
        pass

    def verzoegerte_bewertung_setzen(
        self, bewertung, echte_treffer: int = -1, schwarze_vorheriger_zug: int = -1
    ) -> None:
        """Setzt eine verzögerte Bewertung. Standard: identisch zu bewertung_setzen.

        Args:
            bewertung: Bewertung des Rateversuchs
            echte_treffer: Wie viele echte treffer es in diese Bewertung gab
            schwarze_vorheriger_zug: Wie viele schwarze Pins es im vorherigen Zug gab
        """
        self.bewertung_setzen(bewertung)

    @abstractmethod
    def raten(self):
        """Gibt den nächsten Rateversuch als Code zurück."""
        pass

    def farbe_hinzufuegen(self, farben: list[Farbe]) -> None:
        """Optional: Setzt Farben für den nächsten Rateversuch.

        Nur relevant für menschliche Rater. KI ignoriert dies.

        Args:
            farben: Die List an Farben die als Rateversuch gelten soll
        """
        pass

    def farbe_entfernen(self):
        """Entfernt die zuletzt hinzugefügte Farbe."""
        pass

    def zuruecksetzen(self):
        """Setzt den aktuellen Rateversuch zurück."""
        pass

    def verlauf_einspeisen(
        self, ratecode, bewertung, ist_verzoegert: bool = False
    ) -> None:
        """KI-Zustand aus gespeichertem Zug wiederherstellen.

        Args:
            ratecode: Liste an Ratecodes die der KI übergeben werden
            bewertung: List an Bewertung die der KI übergeben werden
            ist_verzoegert: True wenn es ein verzögerter Modus ist
        """
        pass
