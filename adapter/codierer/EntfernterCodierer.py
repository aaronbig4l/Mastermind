import requests

from application.exceptions.netzwerk_verbindungs_fehler import NetzwerkVerbindungsFehler
from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Ratecode import Ratecode
from domain.spielbrett.Geheimcode import Geheimcode
from ports.CodiererPort import CodiererPort


class EntfernterCodierer(CodiererPort):
    def __init__(
        self,
        ip: str,
        port: int,
        anzahl_farben: int,
        spieler_id: str,
        anzahl_positionen: int,
    ):
        self.url = f"http://{ip}:{port}"
        self.game_id = 0
        self.spieler_id = spieler_id
        self.anzahl_farben = anzahl_farben
        self.anzahl_positionen = anzahl_positionen

    def geheim_erstellen(self):
        self._spiel_init(self.anzahl_positionen)
        return None

    def vergleichen(self, ratecode: Ratecode, geheimcode: Geheimcode) -> Bewertung:
        try:
            daten = {
                "gameid": self.game_id,
                "gamerid": self.spieler_id,
                "positions": self.anzahl_positionen,
                "colors": self.anzahl_farben,
                "value": ratecode.to_string(),
            }
            response = requests.post(url=self.url, json=daten, timeout=10)
            print("SERVER ANTWORT:", response.json())
            return Bewertung.from_string(response.json()["value"])
        except Exception as e:
            raise NetzwerkVerbindungsFehler(
                f"Kommunikation mit Server fehlgeschlagen: {e}"
            ) from e

    def _spiel_init(self, positions: int):
        try:
            daten = {
                "gameid": 0,
                "gamerid": self.spieler_id,
                "positions": positions,
                "colors": self.anzahl_farben,
                "value": "",
            }
            response = requests.post(url=self.url, json=daten, timeout=10)
            self.game_id = response.json()["gameid"]
        except Exception as e:
            raise NetzwerkVerbindungsFehler(
                f"Spiel-Initialisierung fehlgeschlagen: {e}"
            ) from e
