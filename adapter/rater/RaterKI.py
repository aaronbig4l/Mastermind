"""Entropie-basierte KI-Implementierung des Raters (Koyama & Lai)."""

import itertools
import math
from collections import Counter
import random


from application.exceptions.inkonsistente_bewertung_fehler import InkonsistenteBewertungFehler
from domain.spielbrett.Ratecode import Ratecode
from ports.RaterPort import RaterPort

class RaterKI(RaterPort):
    """Entropie-basierte KI-Implementierung von RaterPort."""

    def __init__(self, farben, code_laenge: int):
        self._farben = list(farben)
        self._code_laenge = code_laenge

        self._alle_codes = [
            tuple(code)
            for code in itertools.product(self._farben, repeat=code_laenge)
        ]
        self._noch_moegliche_codes = self._alle_codes.copy()
        self._aktueller_rat: tuple | None = None
        self._erster_zug: bool = True

    def bewertung_setzen(self, bewertung) -> None:
        """Schränkt die möglichen Codes anhand der letzten Bewertung ein.

          Entfernt alle Codes die nicht zur erhaltenen Bewertung passen.
          Bleibt kein Code übrig, ist die Bewertung inkonsistent → Codierer hat hoechstwahrscheinlich
          eine inkonsistente Bewertung abgegeben.

          Args:
              bewertung: Die Bewertung des letzten Rateversuchs.

          Raises:
              InkonsistenteBewertungFehler: Wenn kein möglicher Code mehr übrig bleibt.
          """
        if self._aktueller_rat is None:
            return

        gefiltert = [
            code for code in self._noch_moegliche_codes
            if self._passt_zur_bewertung(self._aktueller_rat, code,
                                         bewertung.anzahl_schwarz, bewertung.anzahl_weiss)
        ]

        if not gefiltert:
            raise InkonsistenteBewertungFehler("Bewertung passt zu keinem möglichen Code.")

        self._noch_moegliche_codes = gefiltert

    def raten(self) -> Ratecode:
        """Gibt den besten nächsten Zug zurück."""
        if self._erster_zug:
            self._erster_zug = False
            self._aktueller_rat = self._fester_startzug()
        else:
            self._aktueller_rat = self._besten_rat_waehlen()

        return Ratecode(list(self._aktueller_rat), anzahl_positionen=self._code_laenge)

    # --- Startzug ---

    def _fester_startzug(self) -> tuple:
        """Heuristischer Startzug ohne Berechnung."""
        f0 = self._farben[0]
        f1 = self._farben[1] if len(self._farben) > 1 else f0
        haelfte = self._code_laenge // 2
        startzug = [f0] * haelfte + [f1] * (self._code_laenge - haelfte)
        return tuple(startzug)

    # --- Entropie ---

    def _besten_rat_waehlen(self) -> tuple:
        """Wählt einen guten Kandidaten mit hoher Entropie.

        Prüft nur eine Stichprobe der möglichen Codes als Rate-Vorschlag,
        statt alle, um die Laufzeit zu verbessern.
        """
        if len(self._noch_moegliche_codes) == 1:
            return self._noch_moegliche_codes[0]

        kandidaten = self._stichprobe_kandidaten()
        return max(kandidaten, key=self._entropie_berechnen)

    MAX_KANDIDATEN_FUER_ENTROPIE = 500

    def _stichprobe_kandidaten(self) -> list[tuple]:
        """Wählt eine Stichprobe der Kandidaten für die Entropie-Bewertung."""
        if len(self._noch_moegliche_codes) <= self.MAX_KANDIDATEN_FUER_ENTROPIE:
            return self._noch_moegliche_codes
        return random.sample(self._noch_moegliche_codes, self.MAX_KANDIDATEN_FUER_ENTROPIE)

    def _entropie_berechnen(self, kandidat: tuple) -> float:
        """Berechnet die Shannon-Entropie eines Kandidaten.

        Höhere Entropie → der Zug teilt die verbleibenden Codes
        gleichmäßiger auf → mehr Information.
        """
        gesamt = len(self._noch_moegliche_codes)
        if gesamt == 0:
            return 0.0

        verteilung = Counter(
            self._bewerten(kandidat, code)
            for code in self._noch_moegliche_codes
        )

        entropie = 0.0
        for anzahl in verteilung.values():
            p = anzahl / gesamt
            entropie -= p * math.log2(p)
        return entropie

    # --- Bewertung (Tuple statt Objekt) ---

    @staticmethod
    def _bewerten(rat: tuple, code: tuple) -> tuple[int, int]:
        """Berechnet (schwarz, weiss) für einen Rat gegen einen Code."""
        schwarz = 0
        rest_rat = []
        rest_code = []

        for r, c in zip(rat, code):
            if r == c:
                schwarz += 1
            else:
                rest_rat.append(r)
                rest_code.append(c)

        weiss = 0
        for farbe in rest_rat:
            if farbe in rest_code:
                weiss += 1
                rest_code.remove(farbe)

        return schwarz, weiss

    def _passt_zur_bewertung(self, rat, code, schwarz_soll, weiss_soll) -> bool:
        """Prüft ob ein Code zur erhaltenen Bewertung konsistent ist."""
        schwarz, weiss = self._bewerten(rat, code)
        return schwarz == schwarz_soll and weiss == weiss_soll
