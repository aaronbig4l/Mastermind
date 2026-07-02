from application.exceptions.inkonsistente_bewertung_fehler import (
    InkonsistenteBewertungFehler,
)
from domain.SpielZustand import SpielZustand
from domain.spielmodus.Spielmodus import Spielmodus
from domain.spielbrett.Rateversuch import Rateversuch


class NormalesSpiel(Spielmodus):
    """Stellt den Modus Normal von Superhirn da ohne extra Modifakationen"""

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
