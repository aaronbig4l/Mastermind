import os
import unittest
from unittest.mock import MagicMock, patch

from adapter.repository.SpielRepository import SpielRepository
from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Brett import Brett
from domain.spielbrett.Geheimcode import Geheimcode
from domain.spielbrett.Ratecode import Ratecode
from domain.spielbrett.Rateversuch import Rateversuch


class TestSpielRepository(unittest.TestCase):
    """Testet die Klasse SpielRepository"""

    def setUp(self):
        """Kreiert Mockups"""
        self.repository = SpielRepository()
        self.test_datei = "savegame.json"

        self.brett = Brett(anzahl_positionen=4, anzahl_farben=6, anzahl_versuche=10)

        self.mock_geheimcode = MagicMock(spec=Geheimcode)
        self.mock_geheimcode.to_string.return_value = "1234"
        self.brett.geheimcode = self.mock_geheimcode

        self.mock_ratecode = MagicMock(spec=Ratecode)
        self.mock_ratecode.to_string.return_value = "1122"

        self.mock_bewertung = MagicMock(spec=Bewertung)
        self.mock_bewertung.to_string.return_value = "88"

        self.versuch = Rateversuch(self.mock_ratecode, self.mock_bewertung)
        self.brett.versuch_hinzufuegen(self.versuch)

    def tearDown(self):
        """Loescht die eventuel erzeugte Datei nach jedem Test."""
        if os.path.exists(self.test_datei):
            os.remove(self.test_datei)

    def test_speichern_und_laden_erfolgreich(self):
        """Prueft ob die Daten korrekt schreibt und fehlerfrei wieder liest."""

        self.repository.speichern(
            brett=self.brett,
            rolle="Zuschauer",
            modus="Zeitlimit",
            verzoegerung=1.5,
            zeitlimit=60,
        )

        self.assertTrue(os.path.exists(self.test_datei))

        with (
            patch.object(Geheimcode, "from_string", return_value=self.mock_geheimcode),
            patch.object(Ratecode, "from_string", return_value=self.mock_ratecode),
            patch.object(Bewertung, "from_string", return_value=self.mock_bewertung),
        ):
            geladene_daten = self.repository.laden()

        self.assertEqual(geladene_daten["rolle"], "Zuschauer")
        self.assertEqual(geladene_daten["modus"], "Zeitlimit")
        self.assertEqual(geladene_daten["einstellungen"]["verzoegerung_sekunden"], 1.5)
        self.assertEqual(geladene_daten["einstellungen"]["zeitlimit_sekunden"], 60)

        geladenes_brett = geladene_daten["brett"]
        self.assertEqual(geladenes_brett.anzahl_positionen, 4)
        self.assertEqual(geladenes_brett.anzahl_farben, 6)
        self.assertEqual(len(geladenes_brett.rate_versuche), 1)

    def test_speichern_ohne_geheimcode_wirft_fehler(self):
        """Prueft ob ein ValueError geworfen wird, wenn der Geheimcode fehlt."""
        brett_ohne_code = Brett(
            anzahl_positionen=4, anzahl_farben=6, anzahl_versuche=10
        )
        with self.assertRaises(ValueError) as context:
            self.repository.speichern(brett_ohne_code, "Rater", "Normal")

        self.assertIn("Geheimcode", str(context.exception))

    def test_laden_wenn_datei_nicht_existiert_gibt_leeres_dict_zurueck(self):
        """Prueft ob laden() sauber ein {} zurückgibt, wenn kein Savegame existiert."""
        ergebnis = self.repository.laden()
        self.assertEqual(ergebnis, {})

    def test_laden_wenn_json_korrupt_ist_gibt_leeres_dict_zurueck(self):
        """Prueft ob laden() ein {} zurückgibt, wenn die Datei falsch ist."""
        with open(self.test_datei, "w", encoding="utf-8") as f:
            f.write("das ist kein gültiges json")
        ergebnis = self.repository.laden()
        self.assertEqual(ergebnis, {})


if __name__ == "__main__":
    unittest.main()
