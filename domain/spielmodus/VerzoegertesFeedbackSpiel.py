from application.exceptions.inkonsistente_bewertung_fehler import (
    InkonsistenteBewertungFehler,
)
from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Farbe import Farbe
from domain.spielbrett.Rateversuch import Rateversuch
from domain.spielmodus.Spielmodus import Spielmodus
from domain.SpielZustand import SpielZustand


class VerzoegertesFeedbackSpiel(Spielmodus):
    """Stellt den Modus Verzögertes Feedback von Superhirn da.

    In diesem Modus können die neusten Rateversuche nur mit weißen Pins bewertet werden
    Und nur die zweitneusten Rateversuche können mit eventuellen schwarzen Pins bewertet weden
    """

    def __init__(self, codierer_ist_mensch: bool = False):
        """Initialisierung"""
        self._letzte_schwarze: int = 0
        self._codierer_ist_mensch = codierer_ist_mensch

    def spielzug(self, brett, codierer, rater) -> SpielZustand:
        """Überprueft die Spielzuege auf Korrektheit.

            Überschreitet der Rater die maximalen Rateversuche hat dieser verloren.
            Bekommt der Rater auf sein Rateversuch maximale Anzahl an schwarzen Pins gewinnt er

        Args:
            brett: Das Brett auf dem gespielt wird
            codierer: Der Codierer der spielen soll
            rater: Der Rater der raten soll

        Returns:
            Gibt den Spielzustand aus der nach dem spielzug entsteht
        """
        if len(brett.rate_versuche) >= brett.anzahl_versuche:
            return SpielZustand.VERLOREN

        ratecode = rater.raten()

        try:
            echte_bewertung = codierer.vergleichen(ratecode, brett.geheimcode)
        except InkonsistenteBewertungFehler:
            return SpielZustand.GESCHUMMELT

        if self._codierer_ist_mensch:
            schwarze_vom_vorherigen = echte_bewertung.anzahl_schwarz
            echte_treffer = echte_bewertung.anzahl_weiss

            if schwarze_vom_vorherigen == brett.anzahl_positionen:
                brett.versuch_hinzufuegen(Rateversuch(ratecode, echte_bewertung))
                return SpielZustand.GEWONNEN
        else:
            if echte_bewertung.anzahl_schwarz == brett.anzahl_positionen:
                rater.bewertung_setzen(echte_bewertung)
                brett.versuch_hinzufuegen(Rateversuch(ratecode, echte_bewertung))
                return SpielZustand.GEWONNEN

            schwarze_vom_vorherigen = self._letzte_schwarze
            echte_treffer = (
                echte_bewertung.anzahl_schwarz + echte_bewertung.anzahl_weiss
            )
            self._letzte_schwarze = echte_bewertung.anzahl_schwarz

        if len(brett.rate_versuche) > 0:
            letzter_versuch = brett.rate_versuche[-1]
            alte_weisse = letzter_versuch.bewertung.anzahl_weiss
            finale_weisse = max(0, alte_weisse - schwarze_vom_vorherigen)
            letzter_versuch.bewertung = Bewertung(
                [Farbe.SCHWARZ] * schwarze_vom_vorherigen
                + [Farbe.WEISS] * finale_weisse
            )

        verzoegerte_bewertung = Bewertung([Farbe.WEISS] * echte_treffer)

        brett.versuch_hinzufuegen(Rateversuch(ratecode, verzoegerte_bewertung))

        try:
            rater.verzoegerte_bewertung_setzen(
                verzoegerte_bewertung,
                echte_treffer=echte_treffer,
                schwarze_vorheriger_zug=schwarze_vom_vorherigen,
            )
        except InkonsistenteBewertungFehler:
            return SpielZustand.GESCHUMMELT

        if len(brett.rate_versuche) >= brett.anzahl_versuche:
            return SpielZustand.VERLOREN

        return SpielZustand.IMSPIEL
