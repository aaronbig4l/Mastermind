"""
Tests für EntfernterCodierer – Mock-Server basiert, keine echte Netzwerkverbindung nötig.
"""

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import unittest

# --- Mock Server Setup ---

GEHEIMCODE = "12345"
POSITIONEN = 5
FARBEN = 8
GAME_ID = 42
MOCK_PORT = 19999


def _bewerten(ratecode: str, geheimcode: str) -> str:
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
                "value": "",
            }
        else:
            bewertung = _bewerten(value, GEHEIMCODE)
            response = {
                "gameid": GAME_ID,
                "gamerid": daten["gamerid"],
                "positions": POSITIONEN,
                "colors": FARBEN,
                "value": bewertung,
            }
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(response).encode())

    def log_message(self, format, *args):
        pass


def starte_mock_server(port=MOCK_PORT):
    server = HTTPServer(("localhost", port), MockServerHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


# --- Tests ---

from adapter.codierer.EntfernterCodierer import EntfernterCodierer
from adapter.rater.RaterMensch import RaterMensch
from domain.spielbrett.Brett import Brett
from domain.spielbrett.Ratecode import Ratecode
from domain.spielbrett.Farbe import Farbe
from domain.spielmodus.NormalesSpiel import NormalesSpiel
from domain.Spiel import Spiel
from domain.SpielZustand import SpielZustand


class TestEntfernterCodiererVergleichen(unittest.TestCase):
    """Testet vergleichen() gegen Mock-Server."""

    @classmethod
    def setUpClass(cls):
        cls.server = starte_mock_server()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def _make_codierer(self):
        codierer = EntfernterCodierer(
            "localhost", MOCK_PORT, FARBEN, "TestSpieler", POSITIONEN
        )
        codierer.geheim_erstellen()
        return codierer

    def test_vergleichen_gibt_bewertung_zurueck(self):
        codierer = self._make_codierer()
        code = Ratecode([Farbe(1), Farbe(2), Farbe(3), Farbe(4), Farbe(5)], POSITIONEN)
        bewertung = codierer.vergleichen(code, None)
        self.assertIsNotNone(bewertung)

    def test_vergleichen_richtiger_code_gibt_5_schwarz(self):
        codierer = self._make_codierer()
        # Geheimcode ist "12345"
        code = Ratecode([Farbe(1), Farbe(2), Farbe(3), Farbe(4), Farbe(5)], POSITIONEN)
        bewertung = codierer.vergleichen(code, None)
        self.assertEqual(bewertung.anzahl_schwarz, 5)
        self.assertEqual(bewertung.anzahl_weiss, 0)

    def test_vergleichen_falscher_code_gibt_0_schwarz(self):
        codierer = self._make_codierer()
        code = Ratecode([Farbe(6), Farbe(6), Farbe(6), Farbe(6), Farbe(6)], POSITIONEN)
        bewertung = codierer.vergleichen(code, None)
        self.assertEqual(bewertung.anzahl_schwarz, 0)
        self.assertEqual(bewertung.anzahl_weiss, 0)

    def test_vergleichen_teilweise_richtig(self):
        codierer = self._make_codierer()
        # Pos 1 richtig (1), Rest falsch
        code = Ratecode([Farbe(1), Farbe(6), Farbe(6), Farbe(6), Farbe(6)], POSITIONEN)
        bewertung = codierer.vergleichen(code, None)
        self.assertEqual(bewertung.anzahl_schwarz, 1)
        self.assertEqual(bewertung.anzahl_weiss, 0)

    def test_vergleichen_unbekannter_server_wert_wirft_fehler(self):
        """Testet ob ein unbekannter Server-Wert korrekt als Fehler behandelt wird."""
        server = starte_mock_server()

        # Mock-Server schickt ungültigen Wert
        class UngueltigerHandler(BaseHTTPRequestHandler):
            def do_POST(self):
                response = json.dumps(
                    {
                        "gameid": 1,
                        "gamerid": "test",
                        "positions": 5,
                        "colors": 8,
                        "value": "GEWONNEN",  # ungültiger Wert statt "88888"
                    }
                ).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(response)

            def log_message(self, format, *args):
                pass

        server2 = HTTPServer(("localhost", 19997), UngueltigerHandler)
        thread = threading.Thread(target=server2.serve_forever, daemon=True)
        thread.start()

        codierer = EntfernterCodierer("localhost", 19997, FARBEN, "Test", POSITIONEN)
        codierer.geheim_erstellen()
        code = Ratecode([Farbe(1)] * POSITIONEN, POSITIONEN)

        from application.exceptions.netzwerk_verbindungs_fehler import (
            NetzwerkVerbindungsFehler,
        )

        with self.assertRaises(NetzwerkVerbindungsFehler):
            codierer.vergleichen(code, None)

        server2.shutdown()


class TestEntfernterCodiererWinLose(unittest.TestCase):
    """Testet ob GEWONNEN/VERLOREN korrekt erkannt werden."""

    @classmethod
    def setUpClass(cls):
        cls.server = starte_mock_server()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def _make_spiel(self, anzahl_versuche=10):
        codierer = EntfernterCodierer(
            "localhost", MOCK_PORT, FARBEN, "TestSpieler", POSITIONEN
        )
        rater = RaterMensch()
        brett = Brett(POSITIONEN, FARBEN, anzahl_versuche)
        spiel = Spiel(NormalesSpiel(), rater, codierer, brett)
        spiel.starten()
        return spiel, rater

    def test_gewonnen_wird_erkannt(self):
        spiel, rater = self._make_spiel()
        ratecodes = [
            [Farbe(1), Farbe(1), Farbe(1), Farbe(1), Farbe(1)],
            [Farbe(1), Farbe(2), Farbe(1), Farbe(1), Farbe(1)],
            [Farbe(1), Farbe(2), Farbe(3), Farbe(1), Farbe(1)],
            [Farbe(1), Farbe(2), Farbe(3), Farbe(4), Farbe(1)],
            [Farbe(1), Farbe(2), Farbe(3), Farbe(4), Farbe(5)],
        ]
        zustand = SpielZustand.IMSPIEL
        for farben in ratecodes:
            rater.farbe_hinzufuegen(farben)
            zustand = spiel.spielzug_ausfuehren()
            if zustand != SpielZustand.IMSPIEL:
                break
        self.assertEqual(zustand, SpielZustand.GEWONNEN)

    def test_verloren_wird_erkannt(self):
        spiel, rater = self._make_spiel(anzahl_versuche=10)
        zustand = SpielZustand.IMSPIEL
        for _ in range(10):
            rater.farbe_hinzufuegen([Farbe(6)] * POSITIONEN)
            zustand = spiel.spielzug_ausfuehren()
        self.assertEqual(zustand, SpielZustand.VERLOREN)


if __name__ == "__main__":
    unittest.main()
