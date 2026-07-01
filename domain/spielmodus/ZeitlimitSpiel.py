from domain.spielbrett.Rateversuch import Rateversuch
from domain.spielmodus.Spielmodus import Spielmodus
from domain.SpielZustand import SpielZustand
from adapter.rater.RaterKI import InkonsistenteBewertungFehler


class ZeitlimitSpiel(Spielmodus):
    """Spielmodus mit Zeitlimit, das über den UI-Timer gesteuert wird."""

    def __init__(self, zeitlimit: float):
        self.zeitlimit = zeitlimit

    def get_zeitlimit(self) -> float:
        return self.zeitlimit

    def spielzug(self, brett, codierer, rater) -> SpielZustand:
        if len(brett.rate_versuche) >= brett.anzahl_versuche:
            return SpielZustand.VERLOREN

        ratecode = rater.raten()

        try:
            bewertung = codierer.vergleichen(ratecode, brett.geheimcode)
        except InkonsistenteBewertungFehler:
            return SpielZustand.GESCHUMMELT

        rateversuch = Rateversuch(ratecode, bewertung)
        brett.versuch_hinzufuegen(rateversuch)

        try:
            rater.bewertung_setzen(bewertung)
        except InkonsistenteBewertungFehler:
            return SpielZustand.GESCHUMMELT

        if bewertung.anzahl_schwarz == brett.anzahl_positionen:
            return SpielZustand.GEWONNEN
        if len(brett.rate_versuche) == brett.anzahl_versuche:
            return SpielZustand.VERLOREN
        return SpielZustand.IMSPIEL
