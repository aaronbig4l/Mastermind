import unittest
from domain.spielbrett.Farbe import Farbe
from domain.spielbrett.Code import Code


class TestCode(unittest.TestCase):
    """Testet die Klasse Code."""

    def test_code_erstellung_erfolgreich(self):
        """Prueft ob ein Code mit korrekter Laenge erfolgreich erstellt wird."""
        farben = [Farbe.ROT, Farbe.ROT, Farbe.ROT, Farbe.ROT]
        code = Code(farben, anzahl_positionen=4)

        self.assertEqual(code.get_farbcode(), farben)

    def test_code_wirft_fehler_bei_zu_kurzer_farbliste(self):
        """Prueft ob bei zu wenigen Farben ValueError gegeben wird."""
        farben = [Farbe.ROT, Farbe.ROT]
        with self.assertRaises(ValueError):
            Code(farben, anzahl_positionen=3)

    def test_code_wirft_fehler_bei_zu_langer_farbliste(self):
        """Prueft ob bei zu vielen Farben ValueError gegeben wird."""
        farben = [Farbe.ROT, Farbe.ROT, Farbe.ROT]
        with self.assertRaises(ValueError):
            Code(farben, anzahl_positionen=2)

    def test_to_string(self):
        """Prueft ob der Farbcode korrekt in einen String konvertiert wird."""
        farben = [Farbe.ROT, Farbe.GRUEN, Farbe.GELB]
        code = Code(farben, anzahl_positionen=3)
        self.assertEqual(code.to_string(), "1,2,3")

    def test_from_string(self):
        """Prueft ob der String ein Code Objekt korrekt erzeugen kann."""
        code = Code.from_string("1,2", anzahl_positionen=2)

        erwartete_farben = [Farbe.ROT, Farbe.GRUEN]
        self.assertEqual(code.get_farbcode(), erwartete_farben)


if __name__ == "__main__":
    unittest.main()
