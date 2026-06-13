from domain.spielmodus.Spielmodus import Spielmodus


class VerzoegertesFeedbackSpiel(Spielmodus):

    def __init__(self, is_verzoegert: bool):
        self.is_verzoegert = is_verzoegert

    def spielzug(self, brett, codierer, rater):
        pass