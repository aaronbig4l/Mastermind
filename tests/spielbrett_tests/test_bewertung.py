import unittest

from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Farbe import Farbe


class TestBewertung(unittest.TestCase):
    """Testet die Klasse Bewertung."""

    def test_bewertung_zaehlt_farben_korrekt(self):
        """Prueft ob schwarze und weisse Pins korrekt gezaehlt werden."""
        pins = [Farbe.SCHWARZ, Farbe.SCHWARZ, Farbe.SCHWARZ]
        bewertung = Bewertung(pins, 5)

        self.assertEqual(bewertung.anzahl_schwarz, 3)
        self.assertEqual(bewertung.anzahl_weiss, 0)

    def test_bewertung_wirft_error_bei_falscher_farbe(self):
        """Prueft ob bei falscher Farbe ValueError gegeben wird.
        Es sind nur weisse und schwarze Farben erlaubt
        """
        with self.assertRaises(ValueError):
            Bewertung([Farbe.ROT], 5)

    def test_bewertung_wirft_error_bei_zu_vielen_pins(self):
        """Prueft ob bei zu vielen Pins ValueError gegeben wird.
        Es sind nur zwischen 0 und 5 erlaubt
        """
        pins = [
            Farbe.SCHWARZ,
            Farbe.SCHWARZ,
            Farbe.WEISS,
            Farbe.WEISS,
            Farbe.WEISS,
            Farbe.WEISS,
        ]
        with self.assertRaises(ValueError):
            Bewertung(pins, 2)

    def test_from_string_mit_korrekten_text(self):
        """Prueft das Erzeugen einer Bewertung aus einem gueltigen String."""
        bewertung = Bewertung.from_string("8, 8, 8", 5)

        self.assertEqual(bewertung.anzahl_schwarz, 3)
        self.assertEqual(bewertung.anzahl_weiss, 0)
        self.assertEqual(bewertung.anzahl_positionen, 5)

    def test_from_string_mit_leerem_text(self):
        """Prueft ob ein leerer String eine leere Bewertung erzeugt."""
        bewertung = Bewertung.from_string("", 5)

        self.assertEqual(bewertung.anzahl_schwarz, 0)
        self.assertEqual(bewertung.anzahl_weiss, 0)
        self.assertEqual(bewertung.farbcode, [])

    def test_to_string(self):
        """Prueft die Konvertierung der Pins in einen String."""
        pins = [Farbe.WEISS, Farbe.WEISS]
        bewertung = Bewertung(pins, 5)

        self.assertEqual(bewertung.to_string(), "7,7")


if __name__ == "__main__":
    unittest.main()
