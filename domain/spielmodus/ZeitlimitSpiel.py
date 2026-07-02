from domain.spielbrett.Rateversuch import Rateversuch
from domain.spielmodus.Spielmodus import Spielmodus
from domain.SpielZustand import SpielZustand
from adapter.rater.RaterKI import InkonsistenteBewertungFehler


class ZeitlimitSpiel(Spielmodus):
    """Stellt den Modus Zeitlimit von Superhirn da.

    In diesem Modus muss der Rater gegen die Zeit raten.
    Sobald die Zeit abläuft und der Rater nicht geraten hat, hat dieser verloren.
    Die Zeit setzt sich auf die ursprungs Zeit zurück wenn der Rater wieder ratet
    Spielmodus mit Zeitlimit, das über den UI-Timer gesteuert wird.
    """

    def __init__(self, zeitlimit: float):
        """Initalisierung

        Args:
            zeitlimit: Das Zeitlimt gegen welchen der Rater ratet
        """
        self.zeitlimit = zeitlimit

    def get_zeitlimit(self) -> float:
        """Gibt das Zeitlimit zurück

        Returns:
            Das Zeitlimit dieses Spiels
        """
        return self.zeitlimit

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
