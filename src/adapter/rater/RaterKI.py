import math
import itertools
from collections import Counter
from src.ports.RaterPort import RaterPort


class RaterKI(RaterPort):

    def __init__(self, farben, code_laenge, ratecode_klasse, bewertung_klasse):
        
        self._alle_moeglichen_codes = [*itertools.product(farben, repeat=code_laenge)]
        self._noch_moegliche_codes = self._alle_moeglichen_codes.copy()
        
        self._ratecode_klasse = ratecode_klasse
        self._bewertung_klasse = bewertung_klasse

        self._aktueller_rat = None
        self._letzte_bewertung = None

    def raten(self):
        self._kandidaten_eingrenzen()
        self._naechsten_rat_waehlen()
        return self._rat_zurueckgeben()

    def _kandidaten_eingrenzen(self):
        if self._letzte_bewertung is None:
            return
        self._noch_moegliche_codes = [
            code for code in self._noch_moegliche_codes
            if self._bewertung(self._aktueller_rat, code) == self._letzte_bewertung
        ]

    def _naechsten_rat_waehlen(self):
        self._aktueller_rat = max(self._alle_moeglichen_codes, key=self._entropie)

    def _rat_zurueckgeben(self):
        return self._ratecode_klasse(self._aktueller_rat)

    def _entropie(self, kandidat):
        verteilung = Counter(self._bewertung(kandidat, code) for code in self._noch_moegliche_codes)
        gesamt = len(self._noch_moegliche_codes)
        return -sum((n / gesamt) * math.log2(n / gesamt) for n in verteilung.values())

    def _bewertung(self, rat, code):
        schwarz = sum(r == c for r, c in zip(rat, code))
        rest_rat = Counter(r for r, c in zip(rat, code) if r != c)
        rest_code = Counter(c for r, c in zip(rat, code) if r != c)
        weiss = sum((rest_rat & rest_code).values())
        return self._bewertung_klasse(schwarz, weiss)