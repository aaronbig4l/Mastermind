from src.domain.spielbrett import Bewertung, Code


class Rateversuch:
    def __init__(self, rate_code: Code, bewertung: Bewertung, ):
        self.bewertung = bewertung
        self.rate_code = rate_code