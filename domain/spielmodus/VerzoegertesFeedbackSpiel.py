from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Farbe import Farbe
from domain.spielbrett.Rateversuch import Rateversuch
from domain.spielmodus.Spielmodus import Spielmodus
from domain.SpielZustand import SpielZustand


class VerzoegertesFeedbackSpiel(Spielmodus):

    def spielzug(self, brett, codierer, rater) -> SpielZustand:
        if len(brett.rate_versuche) >= brett.anzahl_versuche:
            return SpielZustand.VERLOREN

        ratecode = rater.raten()
        echte_bewertung = codierer.vergleichen(ratecode, brett.geheimcode)

        alle_richtig = echte_bewertung.anzahl_schwarz == brett.anzahl_positionen
        if alle_richtig:
            rater.bewertung_setzen(echte_bewertung)
            brett.versuch_hinzufuegen(Rateversuch(ratecode, echte_bewertung))
            return SpielZustand.GEWONNEN

        schwarze_vom_vorherigen = self._schwarze_vom_vorherigen_versuch(brett)
        weisse_vom_aktuellen = echte_bewertung.anzahl_weiss

        verzoegerte_bewertung = Bewertung(
            [Farbe.SCHWARZ] * schwarze_vom_vorherigen
            + [Farbe.WEISS] * weisse_vom_aktuellen,
            brett.anzahl_positionen,
        )

        rater.bewertung_setzen(verzoegerte_bewertung)
        brett.versuch_hinzufuegen(Rateversuch(ratecode, verzoegerte_bewertung))

        if len(brett.rate_versuche) >= brett.anzahl_versuche:
            return SpielZustand.VERLOREN

        return SpielZustand.IMSPIEL

    def _schwarze_vom_vorherigen_versuch(self, brett) -> int:
        if len(brett.rate_versuche) == 0:
            return 0
        vorheriger_versuch = brett.rate_versuche[-1]
        return vorheriger_versuch.bewertung.anzahl_schwarz
