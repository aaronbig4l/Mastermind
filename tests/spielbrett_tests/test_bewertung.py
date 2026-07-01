import unittest

from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Farbe import Farbe


class TestBewertung(unittest.TestCase):
    """Testet die Klasse Bewertung."""

    def test_bewertung_zaehlt_farben_korrekt(self):
        """Prueft ob schwarze und weisse Pins korrekt gezaehlt werden."""
        pins = [Farbe.SCHWARZ, Farbe.SCHWARZ, Farbe.SCHWARZ]
        bewertung = Bewertung(pins)

        self.assertEqual(bewertung.anzahl_schwarz, 3)
        self.assertEqual(bewertung.anzahl_weiss, 0)

    def test_bewertung_wirft_error_bei_falscher_farbe(self):
        """Prueft ob bei falscher Farbe ValueError gegeben wird.
        Es sind nur weisse und schwarze Farben erlaubt
        """
        with self.assertRaises(ValueError):
            Bewertung([Farbe.ROT])

    def test_from_string_mit_korrekten_text(self):
        """Prueft das Erzeugen einer Bewertung aus einem gueltigen String."""
        bewertung = Bewertung.from_string("888")

        self.assertEqual(bewertung.anzahl_schwarz, 3)
        self.assertEqual(bewertung.anzahl_weiss, 0)

    def test_from_string_mit_leerem_text(self):
        """Prueft ob ein leerer String eine leere Bewertung erzeugt."""
        bewertung = Bewertung.from_string("")

        self.assertEqual(bewertung.anzahl_schwarz, 0)
        self.assertEqual(bewertung.anzahl_weiss, 0)
        self.assertEqual(bewertung.farbcode, [])

    def test_to_string(self):
        """Prueft die Konvertierung der Pins in einen String."""
        pins = [Farbe.WEISS, Farbe.WEISS]
        bewertung = Bewertung(pins)

        self.assertEqual(bewertung.to_string(), "77")


if __name__ == "__main__":
    unittest.main()
