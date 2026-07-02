from application.SpielConfig import SpielConfig
from application.factories.SpielmodusFactory import SpielmodusFactory
from application.services.SpielService import SpielService
from domain.spielbrett.Farbe import Farbe
from domain.spielbrett.Geheimcode import Geheimcode


class SpielStartHandler:
    """Koordiniert die Spielerstellung für alle Rollen und Modi.

    Nimmt UI-Eingaben entgegen, erstellt über den SpielService
    das passende Spiel und gibt die Kontrolle an den Controller
    zurück für Screen-Routing.
    """

    def __init__(self, service: SpielService):
        self._service = service

    def starte_rater(
        self, modus_name: str, config: SpielConfig, zeitlimit: float = 0
    ) -> None:
        """Startet ein Spiel als Rater (Mensch rät, KI/Remote codiert).

        Args:
            modus_name: "Standard", "Feedback" oder "Zeitlimit".
            config: Spielkonfiguration.
            zeitlimit: Zeitlimit in Sekunden (nur bei Zeitlimit-Modus).
        """
        spielmodus = SpielmodusFactory.erstellen(modus_name, zeitlimit)
        self._service.neues_spiel_rater(spielmodus, config)

    def starte_codierer(
        self,
        modus_name: str,
        config: SpielConfig,
        geheimcode_hex: list[str],
        zeitlimit: float = 0,
        on_ratecode_callback=None,
    ) -> None:
        """Startet ein Spiel als Codierer (KI rät, Mensch codiert).

        Args:
            modus_name: "Standard", "Feedback" oder "Zeitlimit".
            config: Spielkonfiguration.
            geheimcode_hex: Hex-Farbcodes des vom Mensch gewählten Geheimcodes.
            zeitlimit: Zeitlimit in Sekunden (nur bei Zeitlimit-Modus).
        """
        farben = Farbe.hex_to_enum_farben(geheimcode_hex)
        geheimcode = Geheimcode(farben, config.anzahl_positionen)
        spielmodus = SpielmodusFactory.erstellen(
            modus_name, zeitlimit, codierer_ist_mensch=True
        )
        self._service.neues_spiel_codierer(
            spielmodus, config, geheimcode, on_ratecode_callback
        )

    def starte_zuschauer(
        self, modus_name: str, config: SpielConfig, zeitlimit: float = 0
    ) -> None:
        """Startet ein Zuschauer-Spiel (KI vs KI).

        Args:
            modus_name: "Standard", "Feedback" oder "Zeitlimit".
            config: Spielkonfiguration.
            zeitlimit: Zeitlimit in Sekunden (nur bei Zeitlimit-Modus).
        """
        spielmodus = SpielmodusFactory.erstellen(modus_name, zeitlimit)
        self._service.neues_spiel_zuschauer(spielmodus, config)
