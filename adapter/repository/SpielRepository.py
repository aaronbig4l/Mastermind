import json

from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Brett import Brett
from domain.spielbrett.Geheimcode import Geheimcode
from domain.spielbrett.Ratecode import Ratecode
from domain.spielbrett.Rateversuch import Rateversuch
from ports.SpielRepositoryPort import SpielRepositoryPort


class SpielRepository(SpielRepositoryPort):
    """Sorgt für das lokale speichern und laden eines Spiels"""

    def speichern(
            self,
            brett: Brett,
            rolle: str,
            modus: str,
            verzoegerung: float | None = None,
            zeitlimit: int | None = None,
    ) -> None:
        """Speichert den aktuellen Spielstand in eine JSON file und auf die Festplatte"""

        verlauf_json = []
        for versuch in brett.rate_versuche:
            verlauf_json.append({
                "rate_code": versuch.rate_code.to_string(),
                "bewertung": versuch.bewertung.to_string()
            })


        if brett.geheimcode is None:
            raise ValueError("Spiel hat kein Geheimcode")

        einstellungen = {}
        if verzoegerung is not None:
            einstellungen["verzoegerung_sekunden"] = verzoegerung
        if zeitlimit is not None:
            einstellungen["zeitlimit_sekunden"] = zeitlimit

        spielstand_dict = {
            "spiel_status": {
                "rolle": rolle,
                "modus": modus,
                "aktuelle_zug_anzahl": len(brett.rate_versuche),
                "einstellungen": einstellungen
            },
            "brett_konfiguration": {
                "anzahl_positionen": brett.anzahl_positionen,
                "anzahl_farben": brett.anzahl_farben,
                "anzahl_versuche": brett.anzahl_versuche
            },
            "geheimcode": brett.geheimcode.to_string(),
            "verlauf_rateversuche": verlauf_json
        }

        json_string = json.dumps(spielstand_dict, indent=4)

        with open("savegame.json", "w", encoding="utf-8") as datei:
            datei.write(json_string)


    def laden(self) -> dict:
        """Lädt den letzt gespeicherten Spielstand aus einer JSON file """
        try:

            with open("savegame.json", "r", encoding="utf-8") as datei:
                spielstand_dict = json.load(datei)

            rolle = spielstand_dict["spiel_status"]["rolle"]
            modus = spielstand_dict["spiel_status"]["modus"]
            einstellungen = spielstand_dict["spiel_status"]["einstellungen"]

            brett= Brett(
            anzahl_positionen = spielstand_dict["brett_konfiguration"]["anzahl_positionen"],
            anzahl_farben = spielstand_dict["brett_konfiguration"]["anzahl_farben"],
            anzahl_versuche = spielstand_dict["brett_konfiguration"]["anzahl_versuche"],
            )

            geheimcode_str = spielstand_dict["geheimcode"]
            alle_rateversuche = spielstand_dict["verlauf_rateversuche"]

            brett.geheimcode = Geheimcode.from_string(geheimcode_str, brett.anzahl_positionen)
            for versuch in alle_rateversuche:
                ratecode_obj = Ratecode.from_string(versuch["rate_code"], brett.anzahl_positionen)
                bewertung_obj = Bewertung.from_string(versuch["bewertung"], brett.anzahl_positionen)

                versuch_obj = Rateversuch(ratecode_obj, bewertung_obj)
                brett.versuch_hinzufuegen(versuch_obj)

            return{
                "rolle": rolle,
                "modus": modus,
                "brett": brett,
                "einstellungen": einstellungen
            }
        except (FileNotFoundError, json.JSONDecodeError, KeyError, ValueError):
            return {}