from domain.spielbrett.Ratecode import Ratecode
from domain.spielbrett.Bewertung import Bewertung


class Rateversuch:
    def __init__(
        self,
        rate_code: Ratecode,
        bewertung: Bewertung,
    ):
        self.bewertung = bewertung
        self.rate_code = rate_code
