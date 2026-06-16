import random
from ports.RaterPort import RaterPort
from domain.spielbrett.Ratecode import Ratecode
from domain.spielbrett.Farbe import Farbe


class RaterKI(RaterPort):
    def raten(self):
        alle_farben = list(Farbe)
        zufaellige_farben = random.choices(alle_farben, k=5)
        return Ratecode(zufaellige_farben)
