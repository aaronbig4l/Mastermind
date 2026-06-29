import unittest
from unittest.mock import MagicMock

from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Farbe import Farbe
from domain.spielmodus.VerzoegertesFeedbackSpiel import VerzoegertesFeedbackSpiel
from domain.SpielZustand import SpielZustand


def make_mocks(
    anzahl_schwarz_aktuell, anzahl_weiss_aktuell, anzahl_versuche, rate_versuche=None
):
    brett = MagicMock()
    brett.anzahl_versuche = anzahl_versuche
    brett.anzahl_positionen = 5
    brett.rate_versuche = rate_versuche if rate_versuche is not None else []

    echte_bewertung = MagicMock()
    echte_bewertung.anzahl_schwarz = anzahl_schwarz_aktuell
    echte_bewertung.anzahl_weiss = anzahl_weiss_aktuell

    rater = MagicMock()
    rater.raten.return_value = MagicMock()

    codierer = MagicMock()
    codierer.vergleichen.return_value = echte_bewertung

    return brett, codierer, rater


def make_vorheriger_versuch(anzahl_schwarz):
    vorheriger = MagicMock()
    vorheriger.bewertung.anzahl_schwarz = anzahl_schwarz
    return vorheriger


class TestVerzoegertesFeedbackSpiel(unittest.TestCase):

    def test_erster_zug_nur_weiss(self):
        brett, codierer, rater = make_mocks(
            anzahl_schwarz_aktuell=0, anzahl_weiss_aktuell=2, anzahl_versuche=10
        )

        spiel = VerzoegertesFeedbackSpiel()
        spiel.spielzug(brett, codierer, rater)

        verzoegerte_bewertung = rater.bewertung_setzen.call_args[0][0]
        self.assertEqual(verzoegerte_bewertung.anzahl_schwarz, 0)
        self.assertEqual(verzoegerte_bewertung.anzahl_weiss, 2)

    def test_erster_zug_keine_weiss_leere_bewertung(self):
        brett, codierer, rater = make_mocks(
            anzahl_schwarz_aktuell=0, anzahl_weiss_aktuell=0, anzahl_versuche=10
        )

        spiel = VerzoegertesFeedbackSpiel()
        spiel.spielzug(brett, codierer, rater)

        verzoegerte_bewertung = rater.bewertung_setzen.call_args[0][0]
        self.assertEqual(verzoegerte_bewertung.anzahl_schwarz, 0)
        self.assertEqual(verzoegerte_bewertung.anzahl_weiss, 0)

    def test_zweiter_zug_schwarz_vom_vorherigen(self):
        vorheriger_versuch = make_vorheriger_versuch(anzahl_schwarz=3)
        brett, codierer, rater = make_mocks(
            anzahl_schwarz_aktuell=1,
            anzahl_weiss_aktuell=2,
            anzahl_versuche=10,
            rate_versuche=[vorheriger_versuch],
        )

        spiel = VerzoegertesFeedbackSpiel()
        spiel.spielzug(brett, codierer, rater)

        verzoegerte_bewertung = rater.bewertung_setzen.call_args[0][0]
        self.assertEqual(verzoegerte_bewertung.anzahl_schwarz, 3)
        self.assertEqual(verzoegerte_bewertung.anzahl_weiss, 2)

    def test_gewonnen_echte_bewertung_sofort(self):
        brett, codierer, rater = make_mocks(
            anzahl_schwarz_aktuell=5, anzahl_weiss_aktuell=0, anzahl_versuche=10
        )

        spiel = VerzoegertesFeedbackSpiel()
        zustand = spiel.spielzug(brett, codierer, rater)

        echte_bewertung = codierer.vergleichen.return_value
        rater.bewertung_setzen.assert_called_once_with(echte_bewertung)
        self.assertEqual(zustand, SpielZustand.GEWONNEN)

    def test_imspiel(self):
        brett, codierer, rater = make_mocks(
            anzahl_schwarz_aktuell=2, anzahl_weiss_aktuell=1, anzahl_versuche=10
        )

        def versuch_hinzufuegen(v):
            brett.rate_versuche = [MagicMock()]

        brett.versuch_hinzufuegen.side_effect = versuch_hinzufuegen

        spiel = VerzoegertesFeedbackSpiel()
        zustand = spiel.spielzug(brett, codierer, rater)
        self.assertEqual(zustand, SpielZustand.IMSPIEL)

    def test_verloren_keine_versuche_mehr(self):
        brett, codierer, rater = make_mocks(
            anzahl_schwarz_aktuell=2,
            anzahl_weiss_aktuell=1,
            anzahl_versuche=10,
            rate_versuche=[MagicMock()] * 9,
        )

        def versuch_hinzufuegen(v):
            brett.rate_versuche = [MagicMock()] * 10

        brett.versuch_hinzufuegen.side_effect = versuch_hinzufuegen

        spiel = VerzoegertesFeedbackSpiel()
        zustand = spiel.spielzug(brett, codierer, rater)
        self.assertEqual(zustand, SpielZustand.VERLOREN)

    def test_verloren_keine_versuche_mehr_sofort(self):
        brett, codierer, rater = make_mocks(
            anzahl_schwarz_aktuell=0,
            anzahl_weiss_aktuell=0,
            anzahl_versuche=10,
            rate_versuche=[MagicMock()] * 10,
        )

        spiel = VerzoegertesFeedbackSpiel()
        zustand = spiel.spielzug(brett, codierer, rater)
        self.assertEqual(zustand, SpielZustand.VERLOREN)
        rater.raten.assert_not_called()


if __name__ == "__main__":
    unittest.main()
