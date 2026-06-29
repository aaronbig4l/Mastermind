"""Entropie-basierte KI-Implementierung des Raters (Koyama & Lai, numpy-optimiert)."""

import itertools

import numpy as np

from domain.spielbrett.Ratecode import Ratecode
from ports.RaterPort import RaterPort

class RaterKI(RaterPort):
    """Entropie-basierte KI-Implementierung von RaterPort (numpy-optimiert)."""

    def __init__(self, farben, code_laenge):
        self._farben = list(farben)
        self._code_laenge = code_laenge
        self._anzahl_farben = len(farben)

        alle_codes_tupel = list(
            itertools.product(range(self._anzahl_farben), repeat=code_laenge)
        )
        self._alle_codes_np = np.array(alle_codes_tupel, dtype=np.int8)

        self._int_zu_farbliste = {
            i: [self._farben[c] for c in code]
            for i, code in enumerate(alle_codes_tupel)
        }

        self._noch_moeglich = np.ones(len(alle_codes_tupel), dtype=bool)
        self._aktueller_rat_idx = None

    def bewertung_setzen(self, bewertung):
        """Verarbeitet die Bewertung des letzten Zugs und schränkt
        die möglichen Codes ein."""
        if self._aktueller_rat_idx is not None:
            self._moegliche_codes_filtern(bewertung)

    def raten(self):
        """Gibt den besten nächsten Zug zurück."""
        idx = self._besten_rat_waehlen()
        self._aktueller_rat_idx = idx
        farbliste = self._int_zu_farbliste[idx]
        return Ratecode(farbliste, anzahl_positionen=self._code_laenge)

    def _moegliche_codes_filtern(self, bewertung):
        """Entfernt Codes, die nicht zur Bewertung passen.

        Bei einer inkonsistenten Bewertung (Schummeln) bleibt der
        bisherige Kandidatenpool unverändert – die KI rät dann auf
        Basis der vorhandenen Information weiter.
        """
        indices = np.where(self._noch_moeglich)[0]
        schwarz, weiss = self._bewertungen_batch(self._aktueller_rat_idx, indices)

        passt = (
                (schwarz == bewertung.anzahl_schwarz)
                & (weiss == bewertung.anzahl_weiss)
        )
        neue_maske = np.zeros_like(self._noch_moeglich)
        neue_maske[indices[passt]] = True

        if np.any(neue_maske):
            self._noch_moeglich = neue_maske

    def _besten_rat_waehlen(self):
        """Wählt den Kandidaten mit der höchsten Entropie."""
        indices = np.where(self._noch_moeglich)[0]

        if len(indices) == 0:
            # Defensive: sollte durch das stille Verwerfen nie eintreten.
            indices = np.arange(len(self._alle_codes_np))

        if len(indices) == len(self._alle_codes_np):
            return self._erster_versuch_idx()
        if len(indices) == 1:
            return indices[0]
        return self._max_entropie_rat(indices)

    def _erster_versuch_idx(self):
        """Gibt den Index eines heuristischen Startzugs zurück."""
        f0, f1, f2 = 0, min(1, self._anzahl_farben - 1), min(2, self._anzahl_farben - 1)
        if self._code_laenge == 5:
            ziel = np.array([f0, f0, f1, f1, f2], dtype=np.int8)
        else:
            return 0

        treffer = np.where(np.all(self._alle_codes_np == ziel, axis=1))[0]
        return treffer[0] if len(treffer) > 0 else 0

    # ── Entropie (Koyama & Lai) ─────────────────────────────────────────

    def _max_entropie_rat(self, indices):
        """Wählt den Kandidaten mit der höchsten Shannon-Entropie."""
        best_idx = indices[0]
        best_entropie = -1.0
        n = len(indices)
        max_bew_wert = (self._code_laenge + 1) ** 2

        for kandidat_idx in indices:
            bewertungen = self._bewertungen_batch_encoded(kandidat_idx, indices)
            zaehler = np.bincount(bewertungen, minlength=max_bew_wert)
            entropie = self._berechne_entropie(zaehler, n)

            if entropie > best_entropie:
                best_entropie = entropie
                best_idx = kandidat_idx

        return best_idx

    @staticmethod
    def _berechne_entropie(zaehler, n):
        """
        Berechnet die Shannon-Entropie für eine Bewertungsverteilung.

        H = - Σ (p_i * log2(p_i)) mit p_i = n_i / n

        :param zaehler: numpy-Array mit Häufigkeiten (aus np.bincount)
        :param n: Gesamtanzahl möglicher Codes
        :return: Entropiewert
        """
        p = zaehler[zaehler > 0] / n
        return -np.sum(p * np.log2(p))

    # ── Vektorisierte Bewertung ─────────────────────────────────────────

    def _bewertungen_batch(self, kandidat_idx, code_indices):
        """
        Berechnet schwarz/weiss-Pins eines Kandidaten gegen mehrere Codes.

        :param kandidat_idx: Index des Kandidaten
        :param code_indices: Array von Indizes der Gegencodes
        :return: (schwarz, weiss) als numpy-Arrays der Länge len(code_indices)
        """
        kandidat = self._alle_codes_np[kandidat_idx]
        codes = self._alle_codes_np[code_indices]

        schwarz = np.sum(kandidat == codes, axis=1)

        total = np.zeros(len(codes), dtype=np.int32)
        for farbe in range(self._anzahl_farben):
            k_anzahl = np.sum(kandidat == farbe)
            c_anzahl = np.sum(codes == farbe, axis=1)
            total += np.minimum(k_anzahl, c_anzahl)

        weiss = total - schwarz
        return schwarz, weiss

    def _bewertungen_batch_encoded(self, kandidat_idx, code_indices):
        """
        Wie _bewertungen_batch, aber als einzelner Int-Wert kodiert
        für schnelles Zählen mit np.bincount.

        Kodierung: schwarz * (code_laenge + 1) + weiss

        :return: numpy-Array mit kodierten Bewertungen
        """
        schwarz, weiss = self._bewertungen_batch(kandidat_idx, code_indices)
        return (schwarz * (self._code_laenge + 1) + weiss).astype(np.int32)