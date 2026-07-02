import unittest
from unittest.mock import MagicMock

from domain.spielmodus.VerzoegertesFeedbackSpiel import VerzoegertesFeedbackSpiel
from domain.SpielZustand import SpielZustand
from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Farbe import Farbe
from domain.spielbrett.Rateversuch import Rateversuch


class FakeBrett:
    """Minimales Test-Double für das Spielbrett."""

    def __init__(self, anzahl_versuche, rate_versuche=None):
        """Initialisiert das Fake-Brett mit den Mindestanforderungen für den Modus.

        Args:
            anzahl_versuche: Die maximale Anzahl erlaubter Versuche.
            rate_versuche: Eine optionale, bereits vorhandene Liste von Versuchen.
        """
        self.anzahl_versuche = anzahl_versuche
        self.anzahl_positionen = 5
        self.rate_versuche = rate_versuche if rate_versuche is not None else []
        self.geheimcode = MagicMock()

    def versuch_hinzufuegen(self, versuch):
        """Fügt dem Verlauf des Fake-Bretts einen neuen Versuch hinzu.

        Args:
            versuch: Der hinzuzufügende Rateversuch.
        """
        self.rate_versuche.append(versuch)


def make_mocks(
    anzahl_schwarz_aktuell, anzahl_weiss_aktuell, anzahl_versuche, rate_versuche=None
):
    """Hilfsfunktion zur Erzeugung von Test-Mocks.

    Args:
        anzahl_schwarz_aktuell: Zu simulierende schwarze Pins für den aktuellen Zug.
        anzahl_weiss_aktuell: Zu simulierende weiße Pins für den aktuellen Zug.
        anzahl_versuche: Maximale Versuchsanzahl für das Brett.
        rate_versuche: Optionaler bisheriger Spielverlauf.

    Returns:
        Ein Tuple bestehend aus (FakeBrett, Codierer-Mock, Rater-Mock).
    """
    brett = FakeBrett(anzahl_versuche, rate_versuche)

    echte_bewertung = MagicMock()
    echte_bewertung.anzahl_schwarz = anzahl_schwarz_aktuell
    echte_bewertung.anzahl_weiss = anzahl_weiss_aktuell

    rater = MagicMock()
    rater.raten.return_value = MagicMock()

    codierer = MagicMock()
    codierer.vergleichen.return_value = echte_bewertung

    return brett, codierer, rater


def make_vorheriger_versuch(anzahl_schwarz, anzahl_weiss=0):
    """Hilfsfunktion zum Erzeugen eines historischen Rateversuchs mit einer bestimmten Bewertung.

    Args:
        anzahl_schwarz: Anzahl schwarzer Pins.
        anzahl_weiss: Anzahl weißer Pins.

    Returns:
        Ein voll initialisiertes Rateversuch-Objekt.
    """
    bewertung = Bewertung(
        [Farbe.SCHWARZ] * anzahl_schwarz + [Farbe.WEISS] * anzahl_weiss
    )
    ratecode = MagicMock()
    return Rateversuch(ratecode, bewertung)


class TestVerzoegertesFeedbackSpiel(unittest.TestCase):
    """Testet die Logik von verzögerten Feedback Spielmodus."""

    def test_erster_zug_nur_weiss(self):
        """Prüft ob im ersten Zug die Bewertung unverändert bleibt."""
        brett, codierer, rater = make_mocks(
            anzahl_schwarz_aktuell=0, anzahl_weiss_aktuell=2, anzahl_versuche=10
        )
        spiel = VerzoegertesFeedbackSpiel()
        spiel.spielzug(brett, codierer, rater)

        verzoegerte_bewertung = rater.verzoegerte_bewertung_setzen.call_args[0][0]
        self.assertEqual(verzoegerte_bewertung.anzahl_schwarz, 0)
        self.assertEqual(verzoegerte_bewertung.anzahl_weiss, 2)

    def test_erster_zug_keine_weiss_leere_bewertung(self):
        """Prüft ob eine komplett leere Bewertung im ersten Zug korrekt durchgereicht wird."""
        brett, codierer, rater = make_mocks(
            anzahl_schwarz_aktuell=0, anzahl_weiss_aktuell=0, anzahl_versuche=10
        )
        spiel = VerzoegertesFeedbackSpiel()
        spiel.spielzug(brett, codierer, rater)

        verzoegerte_bewertung = rater.verzoegerte_bewertung_setzen.call_args[0][0]
        self.assertEqual(verzoegerte_bewertung.anzahl_schwarz, 0)
        self.assertEqual(verzoegerte_bewertung.anzahl_weiss, 0)

    def test_zweiter_zug_schwarz_vom_vorherigen(self):
        """Prüft ob die schwarzen Pins des Vorgängerzuges erst im Folgezug aufgedeckt werden."""
        vorheriger_versuch = make_vorheriger_versuch(anzahl_schwarz=0, anzahl_weiss=3)
        brett, codierer, rater = make_mocks(
            anzahl_schwarz_aktuell=1,
            anzahl_weiss_aktuell=2,
            anzahl_versuche=10,
            rate_versuche=[vorheriger_versuch],
        )
        spiel = VerzoegertesFeedbackSpiel()
        spiel._letzte_schwarze = 3
        spiel.spielzug(brett, codierer, rater)

        self.assertEqual(vorheriger_versuch.bewertung.anzahl_schwarz, 3)
        verzoegerte_bewertung = rater.verzoegerte_bewertung_setzen.call_args[0][0]
        self.assertEqual(verzoegerte_bewertung.anzahl_schwarz, 0)
        self.assertEqual(verzoegerte_bewertung.anzahl_weiss, 3)

    def test_gewonnen_echte_bewertung_sofort(self):
        """Prüft ob wenn der Geheimcode erraten wurde das Spiel ohne Verzögerung sofort als GEWONNEN endet."""
        brett, codierer, rater = make_mocks(
            anzahl_schwarz_aktuell=5, anzahl_weiss_aktuell=0, anzahl_versuche=10
        )
        spiel = VerzoegertesFeedbackSpiel()
        zustand = spiel.spielzug(brett, codierer, rater)

        echte_bewertung = codierer.vergleichen.return_value
        rater.bewertung_setzen.assert_called_once_with(echte_bewertung)
        self.assertEqual(zustand, SpielZustand.GEWONNEN)

    def test_imspiel(self):
        """Prüft ob IMSPIEL zurückgegeben wird, wenn das Spiel regulär fortgesetzt werden kann."""
        brett, codierer, rater = make_mocks(
            anzahl_schwarz_aktuell=2, anzahl_weiss_aktuell=1, anzahl_versuche=10
        )
        spiel = VerzoegertesFeedbackSpiel()
        zustand = spiel.spielzug(brett, codierer, rater)
        self.assertEqual(zustand, SpielZustand.IMSPIEL)

    def test_verloren_keine_versuche_mehr(self):
        """Prüft ob das Spiel nach dem überschreiten der maximalen Rateversuchen auf VERLOREN springt."""
        vorherige = [make_vorheriger_versuch(0) for _ in range(9)]
        brett, codierer, rater = make_mocks(
            anzahl_schwarz_aktuell=2,
            anzahl_weiss_aktuell=1,
            anzahl_versuche=10,
            rate_versuche=vorherige,
        )
        spiel = VerzoegertesFeedbackSpiel()
        spiel.spielzug(brett, codierer, rater)
        zustand = spiel.spielzug(brett, codierer, rater)
        self.assertEqual(zustand, SpielZustand.VERLOREN)

    def test_verloren_keine_versuche_mehr_sofort(self):
        """Prüft ob bei bereits vollständig belegtem Brett sofort abgebrochen und VERLOREN geliefert wird."""
        vorherige = [make_vorheriger_versuch(0) for _ in range(10)]
        brett, codierer, rater = make_mocks(
            anzahl_schwarz_aktuell=0,
            anzahl_weiss_aktuell=0,
            anzahl_versuche=10,
            rate_versuche=vorherige,
        )
        spiel = VerzoegertesFeedbackSpiel()
        zustand = spiel.spielzug(brett, codierer, rater)
        self.assertEqual(zustand, SpielZustand.VERLOREN)
        rater.raten.assert_not_called()


if __name__ == "__main__":
    unittest.main()
