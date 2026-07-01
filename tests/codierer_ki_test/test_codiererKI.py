import unittest

from adapter.codierer.CodiererKI import CodiererKI
from domain.spielbrett.Farbe import Farbe
from domain.spielbrett.Geheimcode import Geheimcode
from domain.spielbrett.Ratecode import Ratecode


class TestCodiererKI(unittest.TestCase):
    """Testet die Logik der CodiererKI-Klasse."""

    def test_geheim_erstellen_laenge_und_typ(self):
        """Prueft ob der generierte Geheimcode die richtige Laenge und den richtigen Typ hat."""
        anzahl_positionen = 5
        ki = CodiererKI(anzahl_positionen=anzahl_positionen)

        geheimcode = ki.geheim_erstellen()

        self.assertIsInstance(geheimcode, Geheimcode)
        self.assertEqual(len(geheimcode.get_farbcode()), anzahl_positionen)

    def test_vergleichen_alle_korrekt_fuenf_schwarze(self):
        """Prueft ob vier exakte Treffer zu fuenf schwarzen Pins fuehren."""
        ki = CodiererKI(anzahl_positionen=5)
        geheim = Geheimcode([Farbe.ROT] * 5, anzahl_positionen=5)
        rate = Ratecode([Farbe.ROT] * 5, anzahl_positionen=5)

        bewertung = ki.vergleichen(rate, geheim)

        self.assertEqual(bewertung.anzahl_schwarz, 5)
        self.assertEqual(bewertung.anzahl_weiss, 0)
        self.assertEqual(bewertung.farbcode, [Farbe.SCHWARZ] * 5)

    def test_vergleichen_alle_falsch_null_pins(self):
        """Prueft ob komplett falsche Farben null Pins ergeben."""
        ki = CodiererKI(anzahl_positionen=5)
        geheim = Geheimcode([Farbe.ROT] * 5, anzahl_positionen=5)
        rate = Ratecode([Farbe.BLAU] * 5, anzahl_positionen=5)

        bewertung = ki.vergleichen(rate, geheim)

        self.assertEqual(bewertung.anzahl_schwarz, 0)
        self.assertEqual(bewertung.anzahl_weiss, 0)
        self.assertEqual(bewertung.farbcode, [])

    def test_vergleichen_falsche_positionen_funf_weisse(self):
        """Prueft ob korrekte Farben an falschen Positionen zu fuenf weissen Pins fuehren."""
        ki = CodiererKI(anzahl_positionen=5)
        geheim = Geheimcode(
            [Farbe.ROT, Farbe.GRUEN, Farbe.GELB, Farbe.BLAU, Farbe.SCHWARZ],
            anzahl_positionen=5,
        )
        rate = Ratecode(
            [Farbe.SCHWARZ, Farbe.BLAU, Farbe.GRUEN, Farbe.GELB, Farbe.ROT],
            anzahl_positionen=5,
        )

        bewertung = ki.vergleichen(rate, geheim)

        self.assertEqual(bewertung.anzahl_schwarz, 0)
        self.assertEqual(bewertung.anzahl_weiss, 5)
        self.assertEqual(bewertung.farbcode, [Farbe.WEISS] * 5)

    def test_vergleichen_gemischt_kompliziert_schwarz_und_weiss(self):
        """Prueft ein gemischtes Szenario mit einem Code von laenge 5."""
        ki = CodiererKI(anzahl_positionen=5)
        geheim = Geheimcode(
            [Farbe.ROT, Farbe.ROT, Farbe.BLAU, Farbe.BLAU, Farbe.WEISS],
            anzahl_positionen=5,
        )
        rate = Ratecode(
            [Farbe.BLAU, Farbe.ROT, Farbe.BLAU, Farbe.BRAUN, Farbe.BLAU],
            anzahl_positionen=5,
        )

        bewertung = ki.vergleichen(rate, geheim)

        self.assertEqual(bewertung.anzahl_schwarz, 2)
        self.assertEqual(bewertung.anzahl_weiss, 1)
        self.assertEqual(
            bewertung.farbcode, [Farbe.SCHWARZ, Farbe.SCHWARZ, Farbe.WEISS]
        )

    def test_vergleichen_keine_doppelzaehlung(self):
        """Prueft dass Farben im Geheimcode nicht doppelt gezaehlt werden.

        Wenn der Ratecode eine Farbe mehrfach enthaelt, die im Geheimcode nur einmal existiert,
        darf auch nur ein Pin gesetzt werden.
        """
        ki = CodiererKI(anzahl_positionen=5)
        geheim = Geheimcode(
            [Farbe.ROT, Farbe.BLAU, Farbe.BLAU, Farbe.BLAU, Farbe.GELB],
            anzahl_positionen=5,
        )
        rate = Ratecode(
            [Farbe.ROT, Farbe.GELB, Farbe.GELB, Farbe.ROT, Farbe.ROT],
            anzahl_positionen=5,
        )

        bewertung = ki.vergleichen(rate, geheim)

        self.assertEqual(bewertung.anzahl_schwarz, 1)
        self.assertEqual(bewertung.anzahl_weiss, 1)
        self.assertEqual(bewertung.farbcode, [Farbe.SCHWARZ, Farbe.WEISS])


if __name__ == "__main__":
    unittest.main()
