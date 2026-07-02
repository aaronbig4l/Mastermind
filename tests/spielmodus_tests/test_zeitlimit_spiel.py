import unittest
from unittest.mock import MagicMock

from domain.spielmodus.ZeitlimitSpiel import ZeitlimitSpiel
from domain.SpielZustand import SpielZustand


def make_mocks(anzahl_schwarz, anzahl_versuche, aktuelle_versuche):
    """Hilfsfunktion zur Erzeugung von Test-Mocks.

    Args:
        anzahl_schwarz: Zu simulierende schwarze Pins für den aktuellen Zug.
        anzahl_versuche: Maximale Versuchsanzahl für das Brett.
        aktuelle_versuche: Anzahl der bereits getätigten Züge im Verlauf.

    Returns:
        Ein Tuple bestehend aus (Brett-Mock, Codierer-Mock, Rater-Mock).
    """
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
    """Testet die Ablaufsteuerung und das Zustandsverhalten im Zeitlimit-Spielmodus."""

    def test_gewonnen(self):
        """Prüft ob GEWONNEN zurückgegeben wird, wenn alle Positionen korrekt sind."""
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
        """Prüft ob das Erreichen des Versuchslimits während des Zuges zu VERLOREN führt."""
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
        """Prüft ob IMSPIEL zurückgegeben wird, wenn noch Zeit und Versuche verbleiben."""
        brett, codierer, rater = make_mocks(
            anzahl_schwarz=2, anzahl_versuche=10, aktuelle_versuche=3
        )

        def versuch_hinzufuegen(v):
            brett.rate_versuche = [MagicMock()] * 4

        brett.versuch_hinzufuegen.side_effect = versuch_hinzufuegen

        spiel = ZeitlimitSpiel(zeitlimit=5.0)
        zustand = spiel.spielzug(brett, codierer, rater)
        self.assertEqual(zustand, SpielZustand.IMSPIEL)

    def test_verloren_keine_versuche_mehr_sofort(self):
        """Prüft direkten Abbruch mit VERLOREN, wenn Brett vor dem Zug bereits voll ist."""
        brett, codierer, rater = make_mocks(
            anzahl_schwarz=0, anzahl_versuche=10, aktuelle_versuche=10
        )

        spiel = ZeitlimitSpiel(zeitlimit=5.0)
        zustand = spiel.spielzug(brett, codierer, rater)
        self.assertEqual(zustand, SpielZustand.VERLOREN)
        rater.raten.assert_not_called()


if __name__ == "__main__":
    unittest.main()
