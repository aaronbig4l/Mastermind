from abc import ABC, abstractmethod
from domain.SpielZustand import SpielZustand


class SpielSteuerungPort(ABC):
    """Driving Port: Controller steuert das Spiel."""

    @abstractmethod
    def starten(self) -> None:
        """Startet das Spiel: Geheimcode erstellen und setzt Zustand auf "IMSPIEL"."""
        pass

    @abstractmethod
    def fortsetzen(self) -> None:
        """Setzt ein pausiertes Spiel fort."""
        pass

    @abstractmethod
    def abbrechen(self) -> None:
        """Bricht das laufende Spiel ab."""
        pass

    @abstractmethod
    def spielzug_ausfuehren(self) -> SpielZustand:
        """Führt einen Spielzug aus und gibt den neuen Zustand zurück.

        Die Spielmodus-Klassen: NormalesSpiel, ZeitlimitSpiel und VerzoegertesFeedback enthalten
        die konkrete Spielzug-Logik (raten, vergleichen, Versuch speichern).

        Returns:
            Der Spielzustand der durch den Spielzug entsteht
        """
        pass

    @abstractmethod
    def pausieren(self) -> None:
        """Pausiert das laufende Spiel."""
        pass
