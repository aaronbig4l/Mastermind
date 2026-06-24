from abc import ABC, abstractmethod


class RaterEingabePort(ABC):
    @abstractmethod
    def farbe_hinzufuegen(self, farbe):
        """Fügt eine Farbe zum aktuellen Rateversuch hinzu."""
        pass

    @abstractmethod
    def farbe_entfernen(self):
        """Entfernt die zuletzt hinzugefügte Farbe."""
        pass

    @abstractmethod
    def zuruecksetzen(self):
        """Setzt den aktuellen Rateversuch zurück."""
        pass
