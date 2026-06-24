from abc import ABC

import requests

from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Code import Code
from ports.CodiererPort import CodiererPort


class EntfernterCodierer(CodiererPort):

    def __init__(self, ip: str, port: int, anzahl_farben: int, spieler_id: str, anzahl_positionen: int):
        self.url = f"http://{ip}:{port}"
        self.game_id = 0
        self.spieler_id = spieler_id
        self.anzahl_farben = anzahl_farben
        self.anzahl_positionen = anzahl_positionen

    def geheim_erstellen(self):
        self._spiel_init(self.anzahl_positionen)
        return None

    def vergleichen(self, ratecode: Code, geheimcode: Code) -> Bewertung:
        daten = {
            "gameid": self.game_id,
            "gamerid": self.spieler_id,
            "positions": self.anzahl_positionen,
            "colors": self.anzahl_farben,
            "value": ratecode.to_string()
        }
        response = requests.post(url=self.url, json=daten)
        return Bewertung.from_string(response.json()["value"], response.json()["positions"])

    def _spiel_init(self, positions: int):
        daten = {
            "gameid": 0,
            "gamerid": self.spieler_id,
            "positions": positions,
            "colors": self.anzahl_farben,
            "value": ""
        }
        response = requests.post(url=self.url, json=daten)
        self.game_id = response.json()["gameid"]