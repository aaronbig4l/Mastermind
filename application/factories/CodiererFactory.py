from adapter.codierer.CodiererKI import CodiererKI
from adapter.codierer.CodiererMensch import CodiererMensch
from adapter.codierer.EntfernterCodierer import EntfernterCodierer
from application.SpielConfig import SpielConfig
from domain.spielbrett.Geheimcode import Geheimcode
from ports.CodiererPort import CodiererPort


class CodiererFactory:
    """Erstellt den passenden Codierer-Adapter basierend auf der Spielkonfiguration."""

    @staticmethod
    def erstellen(
        config: SpielConfig, ist_mensch: bool, geheimcode: Geheimcode | None = None
    ) -> CodiererPort:
        """Erstellt einen Codierer (KI, Mensch oder Entfernt).

        Args:
            config: Spielkonfiguration mit Netzwerk- und Spielparametern.
            ist_mensch: True wenn der menschliche Spieler Codierer ist.

        Returns:
            Eine konkrete Implementierung von CodiererPort.
        """
        if config.ist_entfernt:
            return EntfernterCodierer(
                ip=config.ip,
                port=config.port,
                anzahl_farben=config.anzahl_farben,
                spieler_id=config.spielername,
                anzahl_positionen=config.anzahl_positionen,
            )
        if ist_mensch:
            return CodiererMensch(config.anzahl_positionen, geheimcode)
        return CodiererKI(config.anzahl_positionen)
