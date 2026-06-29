import time
import unittest
from unittest.mock import MagicMock

from domain.spielmodus.ZeitlimitSpiel import ZeitlimitSpiel
from domain.SpielZustand import SpielZustand


def make_mocks(anzahl_schwarz, anzahl_versuche, aktuelle_versuche):
    brett = MagicMock()
    brett.anzahl_versuche = anzahl_versuche
    brett.anzahl_positionen = 5
    brett.rate_versuche = [MagicMock()] * aktuelle_versuche

    bewertung = MagicMock()
    bewertung.anzahl_schwarz = anzahl_schwarz

    rater = MagicMock()
    rater.raten.return_value = MagicMock()

    codierer = MagicMock()
    codierer.vergleichen.return_value = bewertung

    return brett, codierer, rater


class TestZeitlimitSpiel(unittest.TestCase):

    def test_gewonnen(self):
        brett, codierer, rater = make_mocks(
            anzahl_schwarz=5, anzahl_versuche=10, aktuelle_versuche=3
        )

        def versuch_hinzufuegen(v):
            brett.rate_versuche = [MagicMock()] * 4

        brett.versuch_hinzufuegen.side_effect = versuch_hinzufuegen

        spiel = ZeitlimitSpiel(zeitlimit=5.0)

        zustand = spiel.spielzug(brett, codierer, rater)
        self.assertEqual(zustand, SpielZustand.GEWONNEN)

    def test_verloren_keine_versuche_mehr(self):
        brett, codierer, rater = make_mocks(
            anzahl_schwarz=2, anzahl_versuche=10, aktuelle_versuche=9
        )

        def versuch_hinzufuegen(v):
            brett.rate_versuche = [MagicMock()] * 10

        brett.versuch_hinzufuegen.side_effect = versuch_hinzufuegen

        spiel = ZeitlimitSpiel(zeitlimit=5.0)
        zustand = spiel.spielzug(brett, codierer, rater)
        self.assertEqual(zustand, SpielZustand.VERLOREN)

    def test_imspiel(self):
        brett, codierer, rater = make_mocks(
            anzahl_schwarz=2, anzahl_versuche=10, aktuelle_versuche=3
        )

        def versuch_hinzufuegen(v):
            brett.rate_versuche = [MagicMock()] * 4

        brett.versuch_hinzufuegen.side_effect = versuch_hinzufuegen

        spiel = ZeitlimitSpiel(zeitlimit=5.0)
        zustand = spiel.spielzug(brett, codierer, rater)
        self.assertEqual(zustand, SpielZustand.IMSPIEL)

    def test_verloren_zeitlimit_ueberschritten(self):
        brett, codierer, rater = make_mocks(
            anzahl_schwarz=5, anzahl_versuche=10, aktuelle_versuche=3
        )

        def langsames_raten():
            time.sleep(5)
            return MagicMock()

        rater.raten.side_effect = langsames_raten

        spiel = ZeitlimitSpiel(zeitlimit=0.1)
        zustand = spiel.spielzug(brett, codierer, rater)
        self.assertEqual(zustand, SpielZustand.VERLOREN)

    def test_verloren_keine_versuche_mehr_sofort(self):
        brett, codierer, rater = make_mocks(
            anzahl_schwarz=0, anzahl_versuche=10, aktuelle_versuche=10
        )

        spiel = ZeitlimitSpiel(zeitlimit=5.0)
        zustand = spiel.spielzug(brett, codierer, rater)
        self.assertEqual(zustand, SpielZustand.VERLOREN)
        rater.raten.assert_not_called()


if __name__ == "__main__":
    unittest.main()
