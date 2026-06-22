import requests


class EntferntesSpielRepository:

    def __init__(self):
        self.game_id = 0

    URL = "https://htwberlin.com/ssr/superhirnserver/move_schema.json"

    def spielzug_senden(self, gamer_id: str, positions: int, colors: int, value: str) -> str:
        daten = {"gameid": self.game_id,
                 "gamerid": gamer_id,
                 "positions": positions,
                 "colors": colors,
                 "value": value
                 }
        response = requests.post(url=self.URL, json=daten)
        self.game_id = response.json()["gameid"]
        return response.json()["value"]
