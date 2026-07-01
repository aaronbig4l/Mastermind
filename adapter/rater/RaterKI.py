"""Entropie-basierte KI-Implementierung des Raters (Koyama & Lai)."""

import itertools
import math
from collections import Counter
import random

from application.exceptions.inkonsistente_bewertung_fehler import (
    InkonsistenteBewertungFehler,
)
from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Ratecode import Ratecode
from ports.RaterPort import RaterPort


class RaterKI(RaterPort):
    """Entropie-basierte KI-Implementierung von RaterPort."""

    def __init__(self, farben, code_laenge: int):
        self._farben = list(farben)
        self._code_laenge = code_laenge

        self._alle_codes = [
            tuple(code) for code in itertools.product(self._farben, repeat=code_laenge)
        ]
        self._noch_moegliche_codes = self._alle_codes.copy()
        self._aktueller_rat: tuple | None = None
        self._vorheriger_rat: tuple | None = None
        self._erster_zug: bool = True

    def bewertung_setzen(self, bewertung: Bewertung) -> None:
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
            code
            for code in self._noch_moegliche_codes
            if self._passt_zur_bewertung(
                self._aktueller_rat,
                code,
                bewertung.anzahl_schwarz,
                bewertung.anzahl_weiss,
            )
        ]

        if not gefiltert:
            raise InkonsistenteBewertungFehler(
                "Bewertung passt zu keinem möglichen Code."
            )

        self._noch_moegliche_codes = gefiltert

    def verzoegerte_bewertung_setzen(self, bewertung: Bewertung) -> None:
        """Filtert mit verzögerter Bewertung über zwei Züge."""
        if self._aktueller_rat is None:
            return

        # schwarze Pins = echte schwarze vom VORHERIGEN Zug (jetzt confirmed)
        # weiße Pins = alle Treffer (schwarz+weiß) vom AKTUELLEN Zug
        schwarze_confirmed = bewertung.anzahl_schwarz
        treffer_aktuell = bewertung.anzahl_weiss

        gefiltert = []
        for code in self._noch_moegliche_codes:
            # Prüfe aktuellen Zug: gesamt_treffer muss stimmen
            s_aktuell, w_aktuell = self._bewerten(self._aktueller_rat, code)
            gesamt_aktuell = s_aktuell + w_aktuell
            if gesamt_aktuell != treffer_aktuell:
                continue

            # Prüfe vorherigen Zug: schwarze müssen stimmen
            if self._vorheriger_rat is not None:
                s_vorgaenger, _ = self._bewerten(self._vorheriger_rat, code)
                if s_vorgaenger != schwarze_confirmed:
                    continue

            gefiltert.append(code)

        if gefiltert:
            self._noch_moegliche_codes = gefiltert

        self._vorheriger_rat = self._aktueller_rat

    def verlauf_einspeisen(self, ratecode, bewertung) -> None:
        """Stellt den KI-Zustand aus einem gespeicherten Zug wieder her."""
        self._vorheriger_rat = self._aktueller_rat
        self._aktueller_rat = tuple(ratecode.get_farbcode())
        self._erster_zug = False
        self.verzoegerte_bewertung_setzen(bewertung)

    def raten(self) -> Ratecode:
        if self._erster_zug:
            self._erster_zug = False
            self._aktueller_rat = self._fester_startzug()
        elif len(self._noch_moegliche_codes) == len(self._alle_codes):
            # Zweiter Zug wenn noch nichts gefiltert wurde
            self._aktueller_rat = self._fester_zweiter_zug()
        else:
            self._aktueller_rat = self._besten_rat_waehlen()
        return Ratecode(list(self._aktueller_rat), anzahl_positionen=self._code_laenge)

    # --- Feste Züge ---

    def _fester_startzug(self) -> tuple:
        """Heuristischer Startzug mit zufälliger Farbauswahl und Verteilung."""
        farben_gemischt = random.sample(self._farben, len(self._farben))
        f0 = farben_gemischt[0]
        f1 = farben_gemischt[1] if len(farben_gemischt) > 1 else f0
        haelfte = self._code_laenge // 2

        if random.random() < 0.5:
            return tuple([f0] * haelfte + [f1] * (self._code_laenge - haelfte))
        else:
            return tuple([f1] * (self._code_laenge - haelfte) + [f0] * haelfte)

    def _fester_zweiter_zug(self) -> tuple:
        """Zweiter heuristischer Zug für maximale Differenzierung."""
        verwendete = set(self._aktueller_rat) if self._aktueller_rat else set()
        verfuegbare = [f for f in self._farben if f not in verwendete]

        if len(verfuegbare) >= 2:
            f2, f3 = verfuegbare[0], verfuegbare[1]
        elif len(verfuegbare) == 1:
            f2 = verfuegbare[0]
            f3 = random.choice(self._farben)
        else:
            f2, f3 = random.sample(self._farben, 2)

        haelfte = self._code_laenge // 2
        if random.random() < 0.5:
            return tuple([f2] * haelfte + [f3] * (self._code_laenge - haelfte))
        else:
            return tuple([f3] * (self._code_laenge - haelfte) + [f2] * haelfte)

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
        return random.sample(
            self._noch_moegliche_codes, self.MAX_KANDIDATEN_FUER_ENTROPIE
        )

    def _entropie_berechnen(self, kandidat: tuple) -> float:
        """Berechnet die Shannon-Entropie eines Kandidaten.

        Höhere Entropie → der Zug teilt die verbleibenden Codes
        gleichmäßiger auf → mehr Information.
        """
        gesamt = len(self._noch_moegliche_codes)
        if gesamt == 0:
            return 0.0

        verteilung = Counter(
            self._bewerten(kandidat, code) for code in self._noch_moegliche_codes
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
