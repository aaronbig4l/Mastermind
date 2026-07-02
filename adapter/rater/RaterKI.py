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
        """Initalisiert die KI des Raters

        Args:
            farben: Welche Farben es gibt
            code_laenge: Wie lang ein Ratecode sein darf
        """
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

    def verzoegerte_bewertung_setzen(
        self,
        bewertung: Bewertung,
        echte_treffer: int = -1,
        schwarze_vorheriger_zug: int = -1,
    ) -> None:
        """Sagt wie eine Bewertung gesetzt werden soll im Verzoegerten Modus

        Args:
            bewertung: Die Bewertung
            echte_treffer: Wie viele treffer gefunden wurden
            schwarze_vorheriger_zug: Wie viele schwarze Pins es im vorherigen Rateversuch gab
        """
        if self._aktueller_rat is None:
            return

        schwarze_confirmed = (
            schwarze_vorheriger_zug
            if schwarze_vorheriger_zug >= 0
            else bewertung.anzahl_schwarz
        )
        treffer_aktuell = (
            echte_treffer if echte_treffer >= 0 else bewertung.anzahl_weiss
        )
        print(
            f"KI filtert: schwarze_confirmed={schwarze_confirmed}, treffer_aktuell={treffer_aktuell}, pool={len(self._noch_moegliche_codes)}"
        )

        gefiltert = []
        for code in self._noch_moegliche_codes:
            s_aktuell, w_aktuell = self._bewerten(self._aktueller_rat, code)
            gesamt_aktuell = s_aktuell + w_aktuell
            if gesamt_aktuell != treffer_aktuell:
                continue
            if self._vorheriger_rat is not None:
                s_vorgaenger, _ = self._bewerten(self._vorheriger_rat, code)
                if s_vorgaenger != schwarze_confirmed:
                    continue
            gefiltert.append(code)

        if gefiltert:
            self._noch_moegliche_codes = gefiltert
        self._vorheriger_rat = self._aktueller_rat

    def verlauf_einspeisen(
        self, ratecode, bewertung, ist_verzoegert: bool = False
    ) -> None:
        """Stellt den KI-Zustand aus einem gespeicherten Zug wieder her.

        Args:
            ratecode: Der Ratecode des gespeocherten Zuges
            bewertung: Die Bewertung des gespeicherten Zuges
            ist_verzoegert: Gibt an ob es der verzoegerte Modus ist

        """
        self._vorheriger_rat = self._aktueller_rat
        self._aktueller_rat = tuple(ratecode.get_farbcode())
        self._erster_zug = False
        if ist_verzoegert:
            self.verzoegerte_bewertung_setzen(bewertung)
        else:
            self.bewertung_setzen(bewertung)

    def raten(self) -> Ratecode:
        """Generiert den naechsten Ratecode für das Spiel

        Returns:
            Ratecode für den aktuellen Zug
        """
        if self._erster_zug:
            self._erster_zug = False
            self._aktueller_rat = self._fester_startzug()
        else:
            self._aktueller_rat = self._besten_rat_waehlen()
        return Ratecode(list(self._aktueller_rat), anzahl_positionen=self._code_laenge)

    # --- Feste Züge ---

    def _fester_startzug(self) -> tuple:
        """Heuristischer Startzug mit zufälliger Farbauswahl und Verteilung.

        Returns:
            Tupel mit dem ersten Ratecode
        """
        farben_gemischt = random.sample(self._farben, len(self._farben))
        f0 = farben_gemischt[0]
        f1 = farben_gemischt[1] if len(farben_gemischt) > 1 else f0
        haelfte = self._code_laenge // 2

        if random.random() < 0.5:
            return tuple([f0] * haelfte + [f1] * (self._code_laenge - haelfte))
        else:
            return tuple([f1] * (self._code_laenge - haelfte) + [f0] * haelfte)

    # --- Entropie ---

    def _besten_rat_waehlen(self) -> tuple:
        """Wählt einen guten Kandidaten mit hoher Entropie.

        Prüft nur eine Stichprobe der möglichen Codes als Rate-Vorschlag,
        statt alle, um die Laufzeit zu verbessern.

        Returns:
            Tupel mit dem optimalen Ratecode

        """
        if len(self._noch_moegliche_codes) == 1:
            return self._noch_moegliche_codes[0]

        kandidaten = self._stichprobe_kandidaten()
        return max(kandidaten, key=self._entropie_berechnen)

    MAX_KANDIDATEN_FUER_ENTROPIE = 750

    def _stichprobe_kandidaten(self) -> list[tuple]:
        """Wählt eine Stichprobe der Kandidaten für die Entropie-Bewertung.

        Returns:
            Eine Liste an Code Tupeln die als Stichprobe dienen
        """
        if len(self._noch_moegliche_codes) <= self.MAX_KANDIDATEN_FUER_ENTROPIE:
            return self._noch_moegliche_codes
        return random.sample(
            self._noch_moegliche_codes, self.MAX_KANDIDATEN_FUER_ENTROPIE
        )

    def _entropie_berechnen(self, kandidat: tuple) -> float:
        """Berechnet die Shannon-Entropie eines Kandidaten.

        Höhere Entropie → der Zug teilt die verbleibenden Codes
        gleichmäßiger auf → mehr Information.

        Args:
            kandidat: Das zu prüfende Code Tupel

        Returns:
            Berechnete Entropiewert als float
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
        """Berechnet (schwarz, weiss) für einen Rat gegen einen Code.

        Args:
            rat: Der abgegebene Rat als Tuple.
            code: Der geheime oder zu vergleichende Code als Tuple.

        Returns:
            Ein Tuple bestehend aus (Anzahl Schwarz, Anzahl Weiß).
        """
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
        """Prueft ob ein Code zur erhaltenen Bewertung konsistent ist.

        Args:
            rat: Der gespielte Rat.
            code: Der Code, mit dem überprueft wird.
            schwarz_soll: Die erwartete Anzahl schwarzer Pins.
            weiss_soll: Die erwartete Anzahl weißer Pins.

        Returns:
            True, wenn die errechnete Bewertung exakt mit den Soll-Werten übereinstimmt, sonst False.
        """
        schwarz, weiss = self._bewerten(rat, code)
        return schwarz == schwarz_soll and weiss == weiss_soll
