import unittest
from domain.spielbrett.Farbe import Farbe
from domain.spielbrett.Geheimcode import Geheimcode
from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Ratecode import Ratecode
from domain.spielbrett.Rateversuch import Rateversuch
from domain.spielbrett.Brett import Brett


class TestBrett(unittest.TestCase):
    """Testet die Klasse Brett."""

    def test_brett_erstellung_erfolgreich(self):
        """Prueft ob das Brett erfolgreich erstellt wird"""
        brett = Brett(anzahl_positionen=4, anzahl_farben=5, anzahl_versuche=10)

        self.assertEqual(brett.anzahl_positionen, 4)
        self.assertEqual(brett.anzahl_farben, 5)
        self.assertEqual(brett.anzahl_versuche, 10)
        self.assertEqual(len(brett.rate_versuche), 0)
        self.assertIsNone(brett.geheimcode)

    def test_versuch_hinzufuegen(self):
        """Prueft ob ein Rateversuch erfolgreich in die Liste hinzugefuegt wird."""
        brett = Brett(anzahl_positionen=4, anzahl_farben=6, anzahl_versuche=10)

        rate_code = Ratecode(
            [Farbe.ROT, Farbe.GRUEN, Farbe.GELB, Farbe.BLAU], anzahl_positionen=4
        )
        bewertung = Bewertung([Farbe.SCHWARZ, Farbe.WEISS], anzahl_positionen=4)
        versuch = Rateversuch(rate_code=rate_code, bewertung=bewertung)

        self.assertEqual(len(brett.rate_versuche), 0)

        brett.versuch_hinzufuegen(versuch)

        self.assertEqual(len(brett.rate_versuche), 1)
        self.assertEqual(brett.rate_versuche[0], versuch)

    def test_geheimcode_setzen(self):
        """Prueft ob Geheimcode auf dem Brett gesetzt werden kann."""
        brett = Brett(anzahl_positionen=4, anzahl_farben=6, anzahl_versuche=10)

        geheimcode = Geheimcode(
            [Farbe.ROT, Farbe.ROT, Farbe.BLAU, Farbe.BLAU], anzahl_positionen=4
        )

        brett.geheimcode = geheimcode

        self.assertEqual(brett.geheimcode, geheimcode)

    if __name__ == "__main__":
        unittest.main()
