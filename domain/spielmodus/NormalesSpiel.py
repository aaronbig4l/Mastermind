from domain.SpielZustand import SpielZustand
from domain.spielmodus.Spielmodus import Spielmodus
from domain.spielbrett.Rateversuch import Rateversuch


# TODO - Doc schreiben
class NormalesSpiel(Spielmodus):

    # TODO - Doc schreiben
    def spielzug(self, brett, codierer, rater) -> SpielZustand:
        if len(brett.rateversuch) < 10:
            ratecode = rater.raten()
            bewertung = codierer.vergleichen(ratecode, brett.geheimcode)
            rateversuch = Rateversuch(ratecode, bewertung)
            brett.versuch_hinzufuegen(rateversuch) # TODO versuch_hinzufuegen(rateversuch) in Brett
        else:
            return SpielZustand.VERLOREN

        if bewertung.anzahlSchwarz == 5:
            return SpielZustand.GEWONNEN
        else:
            if len(brett.rateversuch) == 10:
                return SpielZustand.VERLOREN
            else:
                return SpielZustand.IMSPIEL

