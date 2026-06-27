"""Entropie-basierte KI-Implementierung des Raters."""
# pylint: disable=invalid-name
import itertools
import math
from collections import Counter
from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Ratecode import Ratecode
from ports.RaterPort import RaterPort


class RaterKI(RaterPort):
    """Entropy-basierte KI-Implementierung von RaterPort."""

    def __init__(self, farben, code_laenge):
        self._farben = list(farben)
        self._code_laenge = code_laenge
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
        simulierte_bewertung = Bewertung.bewerten(self._aktueller_rat, code)
        return (
                simulierte_bewertung.anzahl_schwarz == self._letzte_bewertung.anzahl_schwarz
                and simulierte_bewertung.anzahl_weiss == self._letzte_bewertung.anzahl_weiss
        )

    def _besten_rat_zurueckgeben(self):
        """Wählt den Kandidaten mit der höchsten Entropie."""
        if len(self._noch_moegliche_codes) == len(self._alle_moeglichen_codes):

            f1, f2, f3 = (self._farben * 3)[:3]
            if self._code_laenge == 5:
                self._aktueller_rat = [f1, f1, f2, f2, f3]
            else:
                self._aktueller_rat = self._alle_moeglichen_codes[0]  # Fallback
            return Ratecode(self._aktueller_rat, anzahl_positionen=self._code_laenge)


        self._aktueller_rat = max(
            self._noch_moegliche_codes, key=self._entropie_berechnen
        )
        return Ratecode(self._aktueller_rat, anzahl_positionen=self._code_laenge)

    def _entropie_berechnen(self, kandidat):
        """Berechnet die Entropie, höher bedeutet informativer Zug."""
        gesamt = len(self._noch_moegliche_codes)
        if gesamt == 0:
            return 0.0

        verteilung = Counter(
            (b.anzahl_schwarz, b.anzahl_weiss)
            for code in self._noch_moegliche_codes
            if (b := Bewertung.bewerten(kandidat, code)) is not None
        )

        entropie = 0.0
        for n in verteilung.values():
            p = n / gesamt
            entropie -= p * math.log2(p)

        return entropie