from application.exceptions.inkonsistente_bewertung_fehler import (
    InkonsistenteBewertungFehler,
)
from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Farbe import Farbe
from domain.spielbrett.Rateversuch import Rateversuch
from domain.spielmodus.Spielmodus import Spielmodus
from domain.SpielZustand import SpielZustand


class VerzoegertesFeedbackSpiel(Spielmodus):
    def __init__(self):
        self._letzte_schwarze: int = 0

    def spielzug(self, brett, codierer, rater) -> SpielZustand:
        """

        :rtype: SpielZustand
        """
        if len(brett.rate_versuche) >= brett.anzahl_versuche:
            return SpielZustand.VERLOREN

        ratecode = rater.raten()

        try:
            echte_bewertung = codierer.vergleichen(ratecode, brett.geheimcode)
        except InkonsistenteBewertungFehler:
            return SpielZustand.GESCHUMMELT

        if echte_bewertung.anzahl_schwarz == brett.anzahl_positionen:
            rater.bewertung_setzen(echte_bewertung)
            brett.versuch_hinzufuegen(Rateversuch(ratecode, echte_bewertung))
            return SpielZustand.GEWONNEN

        schwarze_vom_vorherigen = self._letzte_schwarze
        echte_treffer = echte_bewertung.anzahl_schwarz + echte_bewertung.anzahl_weiss

        # Vorherigen Rateversuch mit finaler Bewertung aktualisieren
        if len(brett.rate_versuche) > 0:
            letzter_versuch = brett.rate_versuche[-1]
            alte_weisse = letzter_versuch.bewertung.anzahl_weiss
            # Finale Bewertung: schwarze_vom_vorherigen + weiße die noch übrig bleiben
            finale_weisse = max(0, alte_weisse - schwarze_vom_vorherigen)
            letzter_versuch.bewertung = Bewertung(
                [Farbe.SCHWARZ] * schwarze_vom_vorherigen
                + [Farbe.WEISS] * finale_weisse
            )

        # Aktuelle Bewertung: nur weiße (noch keine schwarzen bekannt)
        verzoegerte_bewertung = Bewertung([Farbe.WEISS] * echte_treffer)

        self._letzte_schwarze = echte_bewertung.anzahl_schwarz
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
