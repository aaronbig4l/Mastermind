from src.domain.spielmodus.Spielmodus import Spielmodus

# TODO - Doc schreiben
class ZeitlimitSpiel(Spielmodus):

    # TODO - Doc schreiben
    def __init__(self, zeitlimit: float):
        self.zeitlimit = zeitlimit

    # TODO - Doc schreiben
    def spielzug(self, brett, codierer, rater):
        pass