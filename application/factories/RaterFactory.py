from adapter.rater.RaterKI import RaterKI
from adapter.rater.RaterMensch import RaterMensch
from application.SpielConfig import SpielConfig
from domain.spielbrett.Farbe import Farbe
from ports.RaterPort import RaterPort


class RaterFactory:
    """Erstellt den passenden Rater-Adapter basierend auf der Spielkonfiguration."""

    @staticmethod
    def erstellen(config: SpielConfig, ist_mensch: bool = True) -> RaterPort:
        """Erstellt einen Rater (Mensch oder KI).

        Args:
            config: Spielkonfiguration mit Spielparametern.
            ist_mensch: True wenn der menschliche Spieler Rater ist.

        Returns:
            Eine konkrete Implementierung von RaterPort.
        """
        if ist_mensch:
            return RaterMensch()
        return RaterKI(Farbe, config.anzahl_positionen)
