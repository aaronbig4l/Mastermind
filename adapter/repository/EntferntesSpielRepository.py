import requests


class EntferntesSpielRepository:

    def __init__(self):
        self.game_id = 0

    URL = "https://htwberlin.com/ssr/superhirnserver/move_schema.json"

    def spielzug_senden(self, gamerid, positions, colors, value):
        daten = {"gameid": self.game_id,
                 "gamerid": gamerid,
                 "positions": positions,
                 "colors": colors,
                 "value": value
                 }
        response = requests.post(url=self.URL, json=daten)
        self.game_id = response.json()["gameid"]
