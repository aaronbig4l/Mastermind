"""Entropie-basierte KI-Implementierung des Raters."""
# pylint: disable=invalid-name
import itertools
import math
from collections import Counter
from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Code import Code
from domain.spielbrett.Farbe import Farbe
from ports.RaterPort import RaterPort


class RaterKI(RaterPort):
    """Entropy-basierte KI-Implementierung von RaterPort."""

    def __init__(self, farben, code_laenge):
        """Generiert alle möglichen Codes aus den gegebenen
        Farben und der Codelänge."""
        self._alle_moeglichen_codes = [
            list(code)
            for code in itertools.product(farben, repeat=code_laenge)
        ]
        self._noch_moegliche_codes = self._alle_moeglichen_codes.copy()
        self._aktueller_rat = None
        self._letzte_bewertung = None

    def bewertung_setzen(self, bewertung):
        """Speichert die Bewertung des letzten Zugs."""
        self._letzte_bewertung = bewertung

    def raten(self):
        """Filtert nicht mehr mögliche Codes heraus und gibt
        den besten nächsten Zug zurück."""
        if self._letzte_bewertung is not None:
            self._noch_moegliche_codes = [
                code for code in self._noch_moegliche_codes
                if self._stimmt_mit_letzter_bewertung_ueberein(code)
            ]
        return self._besten_rat_zurueckgeben()

    def _stimmt_mit_letzter_bewertung_ueberein(self, code):
        """Prüft, ob ein Code mit der letzten Bewertung vereinbar ist."""
        # Ruft nun die ausgelagerte Logik aus der Bewertung-Klasse auf
        simulierte_bewertung = Bewertung.aus_rat_und_code(
            self._aktueller_rat, code
        )
        return (
            simulierte_bewertung.anzahl_schwarz
            == self._letzte_bewertung.anzahl_schwarz
            and simulierte_bewertung.anzahl_weiss
            == self._letzte_bewertung.anzahl_weiss
        )

    def _besten_rat_zurueckgeben(self):
        """Wählt den Kandidaten mit der höchsten Entropie."""
        self._aktueller_rat = max(
            self._alle_moeglichen_codes, key=self._entropie_berechnen
        )
        return Code(self._aktueller_rat)

    def _entropie_berechnen(self, kandidat):
        """Berechnet die Entropie, höher bedeutet informativer Zug."""
        if not self._noch_moegliche_codes:
            return 0.0

        # Feature Envy behoben: Berechnung delegiert an Bewertung.py
        # Da Counter Objekte anhand ihres Hash-Werts zählt, stelle sicher,
        # dass deine Bewertung-Klasse __eq__ und __hash__ implementiert,
        # oder verwende stattdessen ein Tupel (anzahl_schwarz, anzahl_weiss) als Key.
        bewertungen = [
            (b.anzahl_schwarz, b.anzahl_weiss)
            for b in (Bewertung.aus_rat_und_code(kandidat, code) for code in self._noch_moegliche_codes)
        ]

        verteilung = Counter(bewertungen)
        gesamt = len(self._noch_moegliche_codes)
        return -sum(
            (n / gesamt) * math.log2(n / gesamt)
            for n in verteilung.values()
        )