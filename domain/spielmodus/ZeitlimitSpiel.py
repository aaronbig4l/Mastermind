import threading

from domain.spielbrett.Rateversuch import Rateversuch
from domain.spielmodus.Spielmodus import Spielmodus
from domain.SpielZustand import SpielZustand


class ZeitlimitSpiel(Spielmodus):

    def __init__(self, zeitlimit: float):
        self.zeitlimit = zeitlimit

    def get_zeitlimit(self) -> float:
        return self.zeitlimit

    def spielzug(self, brett, codierer, rater) -> SpielZustand:
        if len(brett.rate_versuche) >= brett.anzahl_versuche:
            return SpielZustand.VERLOREN

        ergebnis = [None]

        def zug_ausfuehren():
            ratecode = rater.raten()

            bewertung = codierer.vergleichen(ratecode, brett.geheimcode)

            rater.bewertung_setzen(bewertung)
            brett.versuch_hinzufuegen(Rateversuch(ratecode, bewertung))

            ergebnis[0] = bewertung

        zug_thread = threading.Thread(target=zug_ausfuehren)
        zug_thread.start()
        zug_thread.join(timeout=self.zeitlimit)

        zeit_abgelaufen = zug_thread.is_alive()
        if zeit_abgelaufen:
            return SpielZustand.VERLOREN

        bewertung = ergebnis[0]
        alle_richtig = bewertung.anzahl_schwarz == brett.anzahl_positionen
        keine_versuche_mehr = len(brett.rate_versuche) >= brett.anzahl_versuche

        if alle_richtig:
            return SpielZustand.GEWONNEN
        elif keine_versuche_mehr:
            return SpielZustand.VERLOREN
        else:
            return SpielZustand.IMSPIEL
