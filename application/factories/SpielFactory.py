from application.SpielConfig import SpielConfig
from domain.Spiel import Spiel
from domain.spielbrett.Brett import Brett
from domain.spielmodus.Spielmodus import Spielmodus
from ports.CodiererPort import CodiererPort
from ports.RaterPort import RaterPort


class SpielFactory:
    """Erstellt ein Spiel-Objekt mit Brett und allen Abhängigkeiten."""

    @staticmethod
    def erstellen(
        spielmodus: Spielmodus,
        rater: RaterPort,
        codierer: CodiererPort,
        config: SpielConfig,
    ) -> Spiel:
        """Erstellt ein neues Spiel.

        Args:
            spielmodus: Der gewählte Spielmodus (Normal, Zeitlimit, Verzögert).
            rater: Der Rater-Adapter (Mensch oder KI).
            codierer: Der Codierer-Adapter (Mensch, KI oder Entfernt).
            config: Spielkonfiguration mit Brett-Parametern.

        Returns:
            Ein konfiguriertes, aber noch nicht gestartetes Spiel.
        """
        brett = Brett(
            config.anzahl_positionen,
            config.anzahl_farben,
            config.anzahl_versuche,
        )
        return Spiel(spielmodus, rater, codierer, brett)

    @staticmethod
    def erstellen_aus_speicherstand(
        spielmodus: Spielmodus,
        rater: RaterPort,
        codierer: CodiererPort,
        brett: Brett,
    ) -> Spiel:
        """Erstellt ein Spiel aus einem gespeicherten Spielstand.

        Args:
            spielmodus: Der gewählte Spielmodus (Normal, Zeitlimit, Verzögert).
            rater: Der Rater-Adapter (Mensch oder KI).
            codierer: Der Codierer-Adapter (Mensch, KI oder Entfernt).
            brett: Das zu benutzende Brett

        Returns:
            Ein konfiguriertes, aber noch nicht gestartetes Spiel.
        """
        return Spiel(spielmodus, rater, codierer, brett)
