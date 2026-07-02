import unittest
from unittest.mock import MagicMock
from domain.SpielZustand import SpielZustand
from domain.spielmodus.NormalesSpiel import NormalesSpiel


class TestNormalesSpiel(unittest.TestCase):
    """Testet das Normale Spiel"""

    def setUp(self):
        """Set UP"""
        self.spielmodus = NormalesSpiel()
        self.brett = MagicMock()
        self.brett.anzahl_versuche = 10
        self.brett.anzahl_positionen = 5
        self.brett.rate_versuche = []
        self.brett.geheimcode = MagicMock()

        self.rater = MagicMock()
        self.codierer = MagicMock()

    def test_spielzug_im_spiel(self):
        """Prüft ob das Spiel weiterläuft, wenn Versuche noch offen sind."""
        ratecode = MagicMock()
        bewertung = MagicMock()
        bewertung.anzahl_schwarz = 2

        self.rater.raten.return_value = ratecode
        self.codierer.vergleichen.return_value = bewertung
        self.brett.versuch_hinzufuegen.side_effect = lambda v: (
            self.brett.rate_versuche.append(v)
        )

        ergebnis = self.spielmodus.spielzug(self.brett, self.codierer, self.rater)
        self.assertEqual(ergebnis, SpielZustand.IMSPIEL)

    def test_spielzug_gewonnen(self):
        """Prüft ob GEWONNEN zurückgegeben wird, wenn alle Positionen korrekt sind."""
        ratecode = MagicMock()
        bewertung = MagicMock()
        bewertung.anzahl_schwarz = 5

        self.rater.raten.return_value = ratecode
        self.codierer.vergleichen.return_value = bewertung
        self.brett.versuch_hinzufuegen.side_effect = lambda v: (
            self.brett.rate_versuche.append(v)
        )

        ergebnis = self.spielmodus.spielzug(self.brett, self.codierer, self.rater)
        self.assertEqual(ergebnis, SpielZustand.GEWONNEN)

    def test_spielzug_verloren_letzter_versuch(self):
        """Prüft ob nach dem Verbrauch des allerletzten Versuchs VERLOREN zurückgegeben wird."""
        ratecode = MagicMock()
        bewertung = MagicMock()
        bewertung.anzahl_schwarz = 2

        self.rater.raten.return_value = ratecode
        self.codierer.vergleichen.return_value = bewertung
        self.brett.rate_versuche = [MagicMock()] * 9  # 9 schon drin
        self.brett.versuch_hinzufuegen.side_effect = lambda v: (
            self.brett.rate_versuche.append(v)
        )

        ergebnis = self.spielmodus.spielzug(self.brett, self.codierer, self.rater)
        self.assertEqual(ergebnis, SpielZustand.VERLOREN)

    def test_spielzug_verloren_max_versuche(self):
        """Prüft den direkten Abbruch mit VERLOREN, wenn das Limit bereits voll ist."""
        self.brett.rate_versuche = [MagicMock()] * 10

        ergebnis = self.spielmodus.spielzug(self.brett, self.codierer, self.rater)
        self.assertEqual(ergebnis, SpielZustand.VERLOREN)


if __name__ == "__main__":
    unittest.main()
