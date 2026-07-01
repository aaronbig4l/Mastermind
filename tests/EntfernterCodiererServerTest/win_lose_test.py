"""
Test: EntfernterCodierer Win/Lose Erkennung

Läuft den kompletten Spielablauf durch und prüft ob GEWONNEN/VERLOREN erkannt wird.
"""

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer


# --- Mock Server ---

GEHEIMCODE = "12345"
POSITIONEN = 5
FARBEN = 8
GAME_ID = 42


def bewerten(ratecode: str, geheimcode: str) -> str:
    schwarz = 0
    rest_rat = []
    rest_code = []

    for r, c in zip(ratecode, geheimcode):
        if r == c:
            schwarz += 1
        else:
            rest_rat.append(r)
            rest_code.append(c)

    weiss = 0
    for farbe in rest_rat:
        if farbe in rest_code:
            weiss += 1
            rest_code.remove(farbe)

    return "8" * schwarz + "7" * weiss


class MockServerHandler(BaseHTTPRequestHandler):

    def do_POST(self):
        content_length = int(self.headers["Content-Length"])
        body = self.rfile.read(content_length)
        daten = json.loads(body)

        value = daten.get("value", "")

        if value == "":
            response = {
                "gameid": GAME_ID,
                "gamerid": daten["gamerid"],
                "positions": POSITIONEN,
                "colors": FARBEN,
                "value": ""
            }
        else:
            bewertung = bewerten(value, GEHEIMCODE)
            response = {
                "gameid": GAME_ID,
                "gamerid": daten["gamerid"],
                "positions": POSITIONEN,
                "colors": FARBEN,
                "value": bewertung
            }

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(response).encode())

    def log_message(self, format, *args):
        pass


def starte_mock_server():
    server = HTTPServer(("localhost", 9999), MockServerHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


# --- Test ---

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

from adapter.codierer.EntfernterCodierer import EntfernterCodierer
from adapter.rater.RaterMensch import RaterMensch
from domain.spielbrett.Brett import Brett
from domain.spielbrett.Farbe import Farbe
from domain.spielmodus.NormalesSpiel import NormalesSpiel
from domain.Spiel import Spiel
from domain.SpielZustand import SpielZustand


def test_gewonnen():
    print("=== Test: GEWONNEN Erkennung ===")
    server = starte_mock_server()

    codierer = EntfernterCodierer(
        ip="localhost",
        port=9999,
        anzahl_farben=FARBEN,
        spieler_id="TestSpieler",
        anzahl_positionen=POSITIONEN,
    )
    rater = RaterMensch()
    brett = Brett(POSITIONEN, FARBEN, 10)
    spiel = Spiel(NormalesSpiel(), rater, codierer, brett)
    spiel.starten()

    ratecodes = [
        [Farbe(1), Farbe(1), Farbe(1), Farbe(1), Farbe(1)],
        [Farbe(1), Farbe(2), Farbe(1), Farbe(1), Farbe(1)],
        [Farbe(1), Farbe(2), Farbe(3), Farbe(1), Farbe(1)],
        [Farbe(1), Farbe(2), Farbe(3), Farbe(4), Farbe(1)],
        [Farbe(1), Farbe(2), Farbe(3), Farbe(4), Farbe(5)],
    ]

    for i, farben in enumerate(ratecodes):
        rater.farbe_hinzufuegen(farben)
        zustand = spiel.spielzug_ausfuehren()
        print(f"Zug {i+1}: {[f.value for f in farben]} → {zustand}")
        if zustand == SpielZustand.GEWONNEN:
            print("GEWONNEN korrekt erkannt!")
            server.shutdown()
            return True
        elif zustand == SpielZustand.VERLOREN:
            print("Fälschlicherweise VERLOREN")
            server.shutdown()
            return False

    print("GEWONNEN nie erkannt nach 5 Zügen")
    server.shutdown()
    return False


def test_verloren():
    print("\n=== Test: VERLOREN Erkennung ===")
    server = starte_mock_server()

    codierer = EntfernterCodierer(
        ip="localhost",
        port=9999,
        anzahl_farben=FARBEN,
        spieler_id="TestSpieler",
        anzahl_positionen=POSITIONEN,
    )
    rater = RaterMensch()
    brett = Brett(POSITIONEN, FARBEN, 10)
    spiel = Spiel(NormalesSpiel(), rater, codierer, brett)
    spiel.starten()

    for i in range(10):
        rater.farbe_hinzufuegen([Farbe(6)] * POSITIONEN)
        zustand = spiel.spielzug_ausfuehren()
        print(f"Zug {i+1}: [8,8,8,8,8] → {zustand}")

    if zustand == SpielZustand.VERLOREN:
        print("VERLOREN korrekt erkannt!")
        server.shutdown()
        return True
    else:
        print(f"Erwartet VERLOREN aber: {zustand}")
        server.shutdown()
        return False


if __name__ == "__main__":
    gewonnen_ok = test_gewonnen()
    verloren_ok = test_verloren()

    print("\n=== Ergebnis ===")
    print(f"GEWONNEN: {'true' if gewonnen_ok else 'false'}")
    print(f"VERLOREN: {'true' if verloren_ok else 'false'}")