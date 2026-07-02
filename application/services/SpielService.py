from application.SpielConfig import SpielConfig
from application.factories.SpielmodusFactory import SpielmodusFactory
from application.factories.CodiererFactory import CodiererFactory
from application.factories.RaterFactory import RaterFactory
from application.factories.SpielFactory import SpielFactory
from domain.Spiel import Spiel
from domain.SpielZustand import SpielZustand
from domain.Zuschauer import Zuschauer
from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Farbe import Farbe
from domain.spielbrett.Geheimcode import Geheimcode
from domain.spielmodus.Spielmodus import Spielmodus
from ports.SpielRepositoryPort import SpielRepositoryPort


class SpielService:
    """Application Service: Orchestriert Spielerstellung und Spielzüge."""

    def __init__(self, repository: SpielRepositoryPort | None = None):
        """Intialisiert den SpielService

        Args:
            repository: Der zu benutzende RepositoryPort um zu laden, oder speichern
        """
        self._repository = repository
        self.spiel: Spiel | None = None
        self.zuschauer: Zuschauer | None = None

    def neues_spiel_rater(self, spielmodus: Spielmodus, config: SpielConfig) -> None:
        """Erstellt und startet ein Spiel wo der Mensch Rater ist.

        Args:
            spielmodus: Der gewählte Spielmodus.
            config: Spielkonfiguration.
        """
        rater = RaterFactory.erstellen(config, ist_mensch=True)
        codierer = CodiererFactory.erstellen(config, ist_mensch=False)
        self._erstelle_und_starte(spielmodus, rater, codierer, config)

    def neues_spiel_codierer(
        self,
        spielmodus: Spielmodus,
        config: SpielConfig,
        geheimcode: Geheimcode,
        on_ratecode_callback=None,
    ) -> None:
        """Erstellt und startet ein Spiel wo der Mensch Codierer ist.

        Args:
            spielmodus: Der gewählte Spielmodus.
            config: Spielkonfiguration.
            geheimcode: Der vom Mensch gewählte Geheimcode.
        """
        rater = RaterFactory.erstellen(config, ist_mensch=False)
        codierer = CodiererFactory.erstellen(
            config, ist_mensch=True, geheimcode=geheimcode
        )
        codierer.geheim_erstellen()
        if on_ratecode_callback is not None:
            codierer.set_on_ratecode_erhalten(on_ratecode_callback)
        self._erstelle_und_starte(spielmodus, rater, codierer, config)

    def neues_spiel_zuschauer(
        self, spielmodus: Spielmodus, config: SpielConfig
    ) -> None:
        """Erstellt und startet ein Spiel wo beide Rollen von KI übernommen werden.

        Args:
            spielmodus: Der gewählte Spielmodus.
            config: Spielkonfiguration.
        """
        rater = RaterFactory.erstellen(config, ist_mensch=False)
        codierer = CodiererFactory.erstellen(config, ist_mensch=False)
        self._erstelle_und_starte(spielmodus, rater, codierer, config)
        self.zuschauer = self.spiel.zuschauer_anmelden(Zuschauer())

    def spielzug(self, farben: list[Farbe] | None = None) -> SpielZustand:
        """Führt einen Spielzug aus.

        Bei menschlichem Rater werden die gewählten Farben übergeben.
        Bei KI-Rater wird ohne Farben aufgerufen (KI wählt selbst).

        Args:
            farben: Liste der gewählten Farben (nur bei menschlichem Rater).

        Returns:
            Der neue SpielZustand nach dem Zug.
        """
        if self.spiel is None:
            raise RuntimeError("Kein aktives Spiel.")
        if farben is not None:
            self.spiel.rater.farbe_hinzufuegen(farben)
        return self.spiel.spielzug_ausfuehren()

    def spiel_pausieren(self) -> None:
        """Pausiert das aktuelle Spiel."""
        if self.spiel is not None:
            self.spiel.pausieren()

    def spiel_abbrechen(self) -> None:
        """Bricht das aktuelle Spiel ab und räumt auf."""
        if self.spiel is not None:
            self.spiel.abbrechen()
        self.spiel = None
        self.zuschauer = None

    def hat_aktives_spiel(self) -> bool:
        """Prüft ob ein aktives Spiel existiert."""
        return self.spiel is not None

    def get_letzter_versuch(self):
        """Gibt den letzten Rateversuch zurück für UI-Updates."""
        if self.spiel is None or not self.spiel.brett.rate_versuche:
            return None
        return self.spiel.brett.rate_versuche[-1]

    def get_zuschauer_verzoegerung(self) -> float:
        """Gibt die Zuschauer-Verzögerung in Sekunden zurück."""
        if self.zuschauer is not None:
            return self.zuschauer.verzoegerung_in_sekunden
        return 1.0

    def feedback_setzen(self, bewertung: Bewertung) -> None:
        """Gibt die manuelle Bewertung an den Codierer weiter.

        Args:
            bewertung: Die manuelle Bewertung die weitergegeben wird
        """
        if self.spiel is not None:
            self.spiel.codierer.feedback_setzen(bewertung)

    def _erstelle_und_starte(
        self,
        spielmodus: Spielmodus,
        rater,
        codierer,
        config: SpielConfig,
    ) -> None:
        """Interne Hilfsmethode: Erstellt ein Spiel über die Factory und startet es.

        Args:
            spielmodus: Der Spielmodus mit dem gestartet werden soll
            rater: Der Rater der spielen soll
            codierer: Der Codierer der spielen soll
            config: Die Configuration die für das Spiel benutzt werden soll
        """
        self.spiel = SpielFactory.erstellen(spielmodus, rater, codierer, config)
        self.spiel.starten()

    def get_geheimcode_hex(self) -> list[str]:
        """Wandelt den Geheimcode von eine liste an Farbe zu Farbcode (String)

        Returns:
            Den umgewandelten Geheimcode in Farbcode (String)
        """
        if self.spiel is None or self.spiel.brett.geheimcode is None:
            return []
        geheimcode = self.spiel.brett.geheimcode.get_farbcode()
        return Farbe.enum_to_hex_farben(geheimcode)

    def spiel_fortsetzen(self) -> dict | None:
        """Lädt einen gespeicherten Spielstand und stellt das Spiel wieder her.

        Returns:
            Dict mit 'rolle', 'modus', 'zeitlimit', 'brett' für die UI,
            oder None wenn kein Spielstand existiert.
        """
        daten = self._repository.laden()
        if not daten:
            return None

        brett = daten["brett"]
        rolle = daten["rolle"]
        modus = daten["modus"]
        zeitlimit = daten["einstellungen"].get("zeitlimit_sekunden", 0)

        config = SpielConfig(
            anzahl_positionen=brett.anzahl_positionen,
            anzahl_farben=brett.anzahl_farben,
            anzahl_versuche=brett.anzahl_versuche,
        )
        spielmodus = SpielmodusFactory.erstellen(modus, zeitlimit)

        rater, codierer = self._rollen_fuer_fortsetzen(rolle, config, brett)
        self.spiel = SpielFactory.erstellen_aus_speicherstand(
            spielmodus, rater, codierer, brett
        )
        self.spiel.spielzustand = SpielZustand.IMSPIEL

        return {"rolle": rolle, "modus": modus, "zeitlimit": zeitlimit, "brett": brett}

    def spiel_speichern(self, rolle: str, modus: str, zeitlimit: float = 0) -> bool:
        """Speichert den aktuellen Spielstand über das Repository.

        Args:
            rolle: Die Rolle des Spielers ("Rater" oder "Codierer").
            modus: Der Spielmodus ("Standard", "Feedback", "Zeitlimit").
            zeitlimit: Zeitlimit in Sekunden, 0 wenn keins.

        Returns:
            True wenn gespeichert wurde, False wenn kein aktives Spiel existiert.
        """
        if self.spiel is None:
            return False

        self._repository.speichern(
            brett=self.spiel.brett,
            rolle=rolle,
            modus=modus,
            zeitlimit=int(zeitlimit) if zeitlimit > 0 else None,
        )
        return True

    def _rollen_fuer_fortsetzen(self, rolle, config, brett):
        """Erstellt Rater und Codierer passend zur gespeicherten Rolle.

        Args:
            rolle: Die Rolle die der User haben soll
            config: Die Konfiguration des Spiels
            brett: Das Brett auf dem gespielt werden soll
        """
        if rolle == "Rater":
            return (
                RaterFactory.erstellen(config, ist_mensch=True),
                CodiererFactory.erstellen(config, ist_mensch=False),
            )
        if rolle == "Codierer":
            return (
                RaterFactory.erstellen(config, ist_mensch=False),
                CodiererFactory.erstellen(
                    config, ist_mensch=True, geheimcode=brett.geheimcode
                ),
            )
        if rolle == "Zuschauer":
            return (
                RaterFactory.erstellen(config, ist_mensch=False),
                CodiererFactory.erstellen(config, ist_mensch=False),
            )
        raise ValueError(f"Fortsetzen für Rolle '{rolle}' nicht unterstützt.")

    def rater_verlauf_wiederherstellen(
        self, rate_versuche, ist_verzoegert: bool = False
    ) -> None:
        """Bringt die KI auf den Stand vor dem Speichern.
        
        Args:
            rate_versuche: Eine Liste an Rateversuche
            ist_verzoegert: True or False falls der verzoegert Modus aktiv ist oder nicht

        Returns:

        """
        if self.spiel is None:
            return
        for versuch in rate_versuche:
            self.spiel.rater.verlauf_einspeisen(
                versuch.rate_code, versuch.bewertung, ist_verzoegert
            )
