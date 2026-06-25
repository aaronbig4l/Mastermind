import time

from domain.Zuschauer import Zuschauer
from domain.SpielZustand import SpielZustand
from domain.spielmodus.Spielmodus import Spielmodus
from ports import RaterPort
from ports import CodiererPort
from domain.spielbrett.Brett import Brett

# TODO - Doc schreiben
class Spiel:

    # Spiel Konstruktor
    def __init__(self, spielmodus: Spielmodus, spielzustand: SpielZustand, rater: RaterPort, codierer: CodiererPort, brett: Brett, zuschauer: Zuschauer = None):
        self.spielzustand = spielzustand
        self.rater = rater
        self.codierer = codierer
        self.zuschauer = zuschauer
        self.spielmodus = spielmodus
        self.brett = brett


    # wechselt den Spielzustand von Hauptmenu → Im Spiel. Außerdem wird beim Spiel Start auch ein Geheimcode vom Codierer
    # generiert
    def starten(self):
        if self.spielzustand == self.spielzustand.HAUPTMENU:
            self.brett.geheimcode = self.codierer.geheim_erstellen()
            self.spielzustand = self.spielzustand.IMSPIEL
        else:
            raise Exception("Spiel kann nur gestartet werden, wenn sich Spiel im Zustand 'Hauptmenu' befindet.")

    def fortsetzen(self):
        if self.spielzustand == SpielZustand.PAUSE:
            self.spielzustand = SpielZustand.IMSPIEL

    def abbrechen(self):
        self.spielzustand = SpielZustand.ABGEBROCHEN

    # ruft die entsprechende Spielzug Methode auf je nach Spielmodus
    def spielzug_ausfuehren(self):
        # ein Spielzug kann ausgefuehrt werden, wenn sich das Spiel im Zustand "IMSPIEL" befindet
        if self.spielzustand == self.spielzustand.IMSPIEL:
            self.spielzustand = self.spielmodus.spielzug(self.brett, self.codierer, self.rater)
            # Bei Zuschauermodus eingestellte Verzögerung abwarten
            if self.zuschauer is not None:
                time.sleep(self.zuschauer.verzoegerung_in_sekunden)
        else:
            raise Exception("Spielzug kann nicht ausgeführt werden, wenn sich Spiel nicht im Zustand 'IMSPIEL' befindet.")

    # methode zum Anmelden eines Zuschauers, wird genutzt für den Fall, dass beide Spieler der Computer ist
    def zuschauer_anmelden(self, zuschauer: Zuschauer) -> Zuschauer:
        self.zuschauer = zuschauer
        return self.zuschauer




