from domain.SpielZustand import SpielZustand
from domain.Zuschauer import Zuschauer
from domain.spielbrett.Brett import Brett
from domain.spielmodus.Spielmodus import Spielmodus
from ports.CodiererPort import CodiererPort
from ports.RaterPort import RaterPort
from ports.SpielSteuerungPort import SpielSteuerungPort


class Spiel(SpielSteuerungPort):
    """Orchestriert den Spielablauf und implementiert den SpielSteuerungPort.

    Spiel ist die zentrale Domain-Klasse. Sie kennt nur Ports, keine
    konkreten Adapter (CodiererKI, RaterMensch etc.).
    """

    def __init__(
        self,
        spielmodus: Spielmodus,
        rater: RaterPort,
        codierer: CodiererPort,
        brett: Brett,
    ):
        self.spielmodus = spielmodus
        self.rater = rater
        self.codierer = codierer
        self.brett = brett
        self.spielzustand = SpielZustand.HAUPTMENU
        self.zuschauer: Zuschauer | None = None

    def starten(self) -> None:
        """Startet das Spiel: Geheimcode erstellen und setzt Zustand auf "IMSPIEL"."""
        if self.spielzustand != SpielZustand.HAUPTMENU:
            raise RuntimeError("Spiel kann nur aus dem Hauptmenü gestartet werden.")
        self.brett.geheimcode = self.codierer.geheim_erstellen()
        self.spielzustand = SpielZustand.IMSPIEL

    def fortsetzen(self) -> None:
        """Setzt ein pausiertes Spiel fort."""
        if self.spielzustand != SpielZustand.PAUSE:
            raise RuntimeError("Nur pausierte Spiele können fortgesetzt werden.")
        self.spielzustand = SpielZustand.IMSPIEL

    def abbrechen(self) -> None:
        """Bricht das laufende Spiel ab."""
        self.spielzustand = SpielZustand.ABGEBROCHEN

    def pausieren(self) -> None:
        """Pausiert das laufende Spiel."""
        if self.spielzustand != SpielZustand.IMSPIEL:
            raise RuntimeError("Nur laufende Spiele können pausiert werden.")
        self.spielzustand = SpielZustand.PAUSE

    def spielzug_ausfuehren(self) -> SpielZustand:
        """Führt einen Spielzug aus und gibt den neuen Zustand zurück.

        Die Spielmodus-Klassen: NormalesSpiel, ZeitlimitSpiel und VerzoegertesFeedback enthalten
        die konkrete Spielzug-Logik (raten, vergleichen, Versuch speichern).
        """
        if self.spielzustand != SpielZustand.IMSPIEL:
            raise RuntimeError("Spielzüge nur im Zustand IMSPIEL möglich.")
        self.spielzustand = self.spielmodus.spielzug(
            self.brett, self.codierer, self.rater,
        )
        return self.spielzustand

    def zuschauer_anmelden(self, zuschauer: Zuschauer) -> Zuschauer:
        """Meldet einen Zuschauer für den KI-gegen-KI-Modus an."""
        self.zuschauer = zuschauer
        return self.zuschauer
