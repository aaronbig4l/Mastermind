from domain.spielbrett.Ratecode import Ratecode
from domain.spielbrett.Bewertung import Bewertung


class Rateversuch:
    """Stellt einen gesammten Rateversuch da.
        Dieser besteht aus einem Ratecode und einer Bewertung
    """
    def __init__(
        self,
        rate_code: Ratecode,
        bewertung: Bewertung,
    ):
        """Initalisiert den Rateversuch

        Args:
            rate_code: Der gegebende Ratecode
            bewertung: Die gegebende Bewertung zum Ratecode
        """
        self.bewertung = bewertung
        self.rate_code = rate_code
