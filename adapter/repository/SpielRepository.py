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
        """Speichert den aktuellen Spielstand als JSON-Datei an dem Ort wo das Programm gestartet wird.

        Args:
            brett: Das aktuelle Spielbrett mit allen Versuchen und Konfigurationen.
            rolle: Die Rolle des Spielers (z. B. "Rater", "Codierer").
            modus: Der gewählte Spielmodus (z. B. "Normal", "Zeitlimit").
            verzoegerung: Optionale Verzögerungszeit für den Verögerungs Modus.
            zeitlimit: Optionales Zeitlimit für den Zeitlimit Modus.

        Raises:
            ValueError: Wenn das Spielbrett noch keinen Geheimcode besitzt.
        """
        if brett.geheimcode is None:
            raise ValueError("Spiel hat keinen Geheimcode.")

        spielstand = self._zu_dict(brett, rolle, modus, verzoegerung, zeitlimit)
        with open(self.DATEINAME, "w", encoding="utf-8") as datei:
            json.dump(spielstand, datei, indent=4)

    def laden(self) -> dict:
        """Laedt den gespeicherten Spielstand.

        Returns:
            Ein Dictionary mit den rekonstruierten Spieldaten (Rolle, Modus, Brett, Einstellungen)
            oder ein leeres Dictionary {}, falls ein Fehler auftritt oder keine Datei existiert.
        """
        try:
            with open(self.DATEINAME, "r", encoding="utf-8") as datei:
                spielstand = json.load(datei)
            return self._aus_dict(spielstand)
        except (FileNotFoundError, json.JSONDecodeError, KeyError, ValueError):
            return {}

    # --- Serialisierung ---

    def _zu_dict(self, brett, rolle, modus, verzoegerung, zeitlimit) -> dict:
        """Wandelt den Spielstand in ein serialisierbares Dict um.

        Args:
            brett: Das Spielbrett.
            rolle: Die Rolle des Spielers.
            modus: Der Spielmodus.
            verzoegerung: Die eingestellte Verzögerung.
            zeitlimit: Das eingestellte Zeitlimit.

        Returns:
            Ein Dictionary, das direkt in eine JSON-Datei geschrieben werden kann.
        """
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
        """Rekonstruiert Brett und Metadaten aus dem geladenen Dict.

        Args:
            spielstand: Das aus der JSON-Datei eingelesene Dictionary.

        Returns:
            Ein strukturiertes Dictionary fuer das Spiel.
        """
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
