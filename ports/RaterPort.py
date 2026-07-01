from abc import ABC, abstractmethod

from domain.spielbrett.Farbe import Farbe


class RaterPort(ABC):

    @abstractmethod
    def bewertung_setzen(self, bewertung):
        """Speichert die Bewertung des letzten Zugs."""
        pass

    def verzoegerte_bewertung_setzen(self, bewertung, echte_treffer: int = -1,
                                     schwarze_vorheriger_zug: int = -1) -> None:
        """Setzt eine verzögerte Bewertung. Standard: identisch zu bewertung_setzen."""
        self.bewertung_setzen(bewertung)

    @abstractmethod
    def raten(self):
        """Gibt den nächsten Rateversuch als Code zurück."""
        pass

    def farbe_hinzufuegen(self, farben: list[Farbe]) -> None:
        """Optional: Setzt Farben für den nächsten Rateversuch.

        Nur relevant für menschliche Rater. KI ignoriert dies.
        """
        pass

    def farbe_entfernen(self):
        """Entfernt die zuletzt hinzugefügte Farbe."""
        pass

    def zuruecksetzen(self):
        """Setzt den aktuellen Rateversuch zurück."""
        pass


    def verlauf_einspeisen(self, ratecode, bewertung, ist_verzoegert: bool = False) -> None:
        """KI-Zustand aus gespeichertem Zug wiederherstellen.""" # noch nicht implementiert
        pass
