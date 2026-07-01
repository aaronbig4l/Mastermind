import unittest
from unittest.mock import MagicMock
from domain.SpielZustand import SpielZustand
from domain.spielmodus.NormalesSpiel import NormalesSpiel


class TestNormalesSpiel(unittest.TestCase):
    def setUp(self):
        self.spielmodus = NormalesSpiel()
        self.brett = MagicMock()
        self.brett.anzahl_versuche = 10
        self.brett.anzahl_positionen = 5
        self.brett.rate_versuche = []
        self.brett.geheimcode = MagicMock()

        self.rater = MagicMock()
        self.codierer = MagicMock()

    def test_spielzug_im_spiel(self):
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
        self.brett.rate_versuche = [MagicMock()] * 10

        ergebnis = self.spielmodus.spielzug(self.brett, self.codierer, self.rater)
        self.assertEqual(ergebnis, SpielZustand.VERLOREN)


if __name__ == "__main__":
    unittest.main()
