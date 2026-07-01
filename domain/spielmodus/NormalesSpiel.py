from application.exceptions.inkonsistente_bewertung_fehler import (
    InkonsistenteBewertungFehler,
)
from domain.SpielZustand import SpielZustand
from domain.spielmodus.Spielmodus import Spielmodus
from domain.spielbrett.Rateversuch import Rateversuch


# Spielmodus - Normales Spiel → Ohne Zeitlimit und ohne Verzoegertes Feedback
class NormalesSpiel(Spielmodus):
    # ueberprueft die Spielzuege auf Korrektheit, der Spieler hat maximal 10 Rateversuche, wenn er die 5 Farben korrekt
    # erraet hat er gewonnen. Gewinnen bedeutet, dass der Spielzug mit 5 schwarzen Pins bewertet wurde. Wenn er innerhalb
    # von 10 Spielzuegen den Farbcode nicht erraet hat er verloren.
    def spielzug(self, brett, codierer, rater) -> SpielZustand:
        if len(brett.rate_versuche) >= brett.anzahl_versuche:
            return SpielZustand.VERLOREN

        ratecode = rater.raten()
        print("Ratecode:", ratecode.to_string())

        try:
            bewertung = codierer.vergleichen(ratecode, brett.geheimcode)
        except InkonsistenteBewertungFehler:
            return SpielZustand.GESCHUMMELT

        print("Bewertung:", bewertung.to_string())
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
        else:
            return SpielZustand.IMSPIEL
