import json

from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Brett import Brett
from domain.spielbrett.Geheimcode import Geheimcode
from domain.spielbrett.Ratecode import Ratecode
from domain.spielbrett.Rateversuch import Rateversuch
from ports.SpielRepositoryPort import SpielRepositoryPort


class SpielRepository(SpielRepositoryPort):
    """Speichert und lädt Spielstände als JSON-Datei."""

    DATEINAME = "savegame.json"

    def speichern(
        self,
        brett: Brett,
        rolle: str,
        modus: str,
        verzoegerung: float | None = None,
        zeitlimit: int | None = None,
    ) -> None:
        """Speichert den aktuellen Spielstand als JSON-Datei."""
        if brett.geheimcode is None:
            raise ValueError("Spiel hat keinen Geheimcode.")

        spielstand = self._zu_dict(brett, rolle, modus, verzoegerung, zeitlimit)
        with open(self.DATEINAME, "w", encoding="utf-8") as datei:
            json.dump(spielstand, datei, indent=4)

    def laden(self) -> dict:
        """Lädt den gespeicherten Spielstand. Gibt leeres Dict zurück, wenn keiner existiert."""
        try:
            with open(self.DATEINAME, "r", encoding="utf-8") as datei:
                spielstand = json.load(datei)
            return self._aus_dict(spielstand)
        except (FileNotFoundError, json.JSONDecodeError, KeyError, ValueError):
            return {}

    # --- Serialisierung ---

    def _zu_dict(self, brett, rolle, modus, verzoegerung, zeitlimit) -> dict:
        """Wandelt den Spielstand in ein serialisierbares Dict um."""
        einstellungen = {}
        if verzoegerung is not None:
            einstellungen["verzoegerung_sekunden"] = verzoegerung
        if zeitlimit is not None:
            einstellungen["zeitlimit_sekunden"] = zeitlimit

        verlauf = [
            {
                "rate_code": versuch.rate_code.to_string(),
                "bewertung": versuch.bewertung.to_string(),
            }
            for versuch in brett.rate_versuche
        ]

        return {
            "spiel_status": {
                "rolle": rolle,
                "modus": modus,
                "aktuelle_zug_anzahl": len(brett.rate_versuche),
                "einstellungen": einstellungen,
            },
            "brett_konfiguration": {
                "anzahl_positionen": brett.anzahl_positionen,
                "anzahl_farben": brett.anzahl_farben,
                "anzahl_versuche": brett.anzahl_versuche,
            },
            "geheimcode": brett.geheimcode.to_string(),
            "verlauf_rateversuche": verlauf,
        }

    def _aus_dict(self, spielstand: dict) -> dict:
        """Rekonstruiert Brett und Metadaten aus dem geladenen Dict."""
        konfig = spielstand["brett_konfiguration"]
        brett = Brett(
            anzahl_positionen=konfig["anzahl_positionen"],
            anzahl_farben=konfig["anzahl_farben"],
            anzahl_versuche=konfig["anzahl_versuche"],
        )
        brett.geheimcode = Geheimcode.from_string(
            spielstand["geheimcode"],
            brett.anzahl_positionen,
        )

        for versuch in spielstand["verlauf_rateversuche"]:
            ratecode = Ratecode.from_string(
                versuch["rate_code"], brett.anzahl_positionen
            )
            bewertung = Bewertung.from_string(versuch["bewertung"])
            brett.versuch_hinzufuegen(Rateversuch(ratecode, bewertung))

        status = spielstand["spiel_status"]
        return {
            "rolle": status["rolle"],
            "modus": status["modus"],
            "brett": brett,
            "einstellungen": status["einstellungen"],
        }
