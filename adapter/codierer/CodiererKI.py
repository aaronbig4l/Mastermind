from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Code import Code
from ports.CodiererPort import CodiererPort
from domain.spielbrett.Farbe import Farbe

import random


class CodiererKI(CodiererPort):
    def geheim_erstellen(self) -> Code:
        alle_farben = list(Farbe)
        return Code(random.choices(alle_farben, k=5))

    def vergleichen(self, rat: Code, geheim: Code) -> Bewertung:
        bewertung = []
        geheim_temp = list(geheim.get_farbcode())
        rat_temp = list(rat.get_farbcode())

        # Erster Durchgang: Prüft für exakte Treffer und setzt eventuelle schwarze pins
        for idx, farbe in enumerate(rat_temp):
            if farbe == geheim_temp[idx]:
                bewertung.append(Farbe.SCHWARZ)
                rat_temp[idx] = None
                geheim_temp[idx] = None

        # Zweiter Durchgang: Prüft für nicht exakte Treffer und setzt eventuelle weiße pins
        for idx, farbe in enumerate(rat_temp):
            if farbe is None:
                continue

            if farbe in geheim_temp:
                bewertung.append(Farbe.WEIß)

                # Deine innere Schleife sucht das Gegenstück...
                for idx2, farbe2 in enumerate(geheim_temp):
                    if farbe2 == farbe:
                        geheim_temp[idx2] = None
                        break

        return Bewertung(bewertung)