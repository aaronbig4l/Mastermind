from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Geheimcode import Geheimcode
from domain.spielbrett.Ratecode import Ratecode
from ports.CodiererPort import CodiererPort
from domain.spielbrett.Farbe import Farbe

import random


class CodiererKI(CodiererPort):
    def __init__(self, anzahl_positionen: int):
        self.anzahl_positionen = anzahl_positionen

    def geheim_erstellen(self) -> Geheimcode:
        alle_farben = list(Farbe)
        return Geheimcode(
            random.choices(alle_farben, k=self.anzahl_positionen),
            self.anzahl_positionen,
        )

    def vergleichen(self, ratecode: Ratecode, geheimcode: Geheimcode) -> Bewertung:
        bewertung = []
        geheim_temp = list(geheimcode.get_farbcode())
        rate_temp = list(ratecode.get_farbcode())

        # Erster Durchgang: Prüft für exakte Treffer und setzt eventuelle schwarze pins
        for idx, farbe in enumerate(rate_temp):
            if farbe == geheim_temp[idx]:
                bewertung.append(Farbe.SCHWARZ)
                rate_temp[idx] = None
                geheim_temp[idx] = None

        # Zweiter Durchgang: Prüft für nicht exakte Treffer und setzt eventuelle weiße pins
        for idx, farbe in enumerate(rate_temp):
            if farbe is None:
                continue

            if farbe in geheim_temp:
                bewertung.append(Farbe.WEISS)

                # Deine innere Schleife sucht das Gegenstück...
                for idx2, farbe2 in enumerate(geheim_temp):
                    if farbe2 == farbe:
                        geheim_temp[idx2] = None
                        break

        print("ROHBEWERTUNG:", bewertung)
        return Bewertung(bewertung)
