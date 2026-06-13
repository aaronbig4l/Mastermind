from abc import ABC

from domain.Zuschauer import Zuschauer
from domain.SpielZustand import SpielZustand
from domain.spielmodus.Spielmodus import Spielmodus
from ports.RaterPort import RaterPort
from ports.CodiererPort import CodiererPort
from domain.spielbrett.Brett import Brett

# TODO - Doc schreiben
class Spiel(ABC):
    # TODO - DOc schreiben
    def __init__(self, spielmodus: Spielmodus, spielzustand: SpielZustand, zuschauer: Zuschauer, rater: RaterPort, codierer: CodiererPort, brett: Brett):
        self.spielzustand = spielzustand
        self.rater = rater
        self.codierer = codierer
        self.zuschauer = zuschauer
        self.spielmodus = spielmodus
        self.brett = brett

    # TODO - Doc schreiben
    def starten(self):
        if self.spielmodus == self.spielzustand.HAUPTMENU:
            self.brett.geheimcode = self.codierer.geheimcode_erstellen()
            self.spielzustand = self.spielzustand.IMSPIEL
        else:
            raise Exception("Spiel kann nur gestartet werden, wenn sich Spiel im Zustand 'Hauptmenu' befindet.")

    # TODO - Doc schreiben
    def spielzug_ausfuehren(self):
        if self.spielzustand == self.spielzustand.IMSPIEL:
            self.spielzustand = self.spielmodus.spielzug(self.brett, self.codierer, self.rater)
        else:
            raise Exception("Spielzug kann nicht ausgeführt werden, wenn sich Spiel nicht im Zustand 'IMSPIEL' befindet.")




