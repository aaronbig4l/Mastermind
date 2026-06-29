
class Zuschauer:
    """ Zuschauer Klasse"""

    def __init__(self, verzoegerung_in_sekunden: float = 0.0):
        self.verzoegerung_in_sekunden = verzoegerung_in_sekunden

    def verzoegerung_setzen(self, verzoegerung_sekunden: float):
        """ Setzt eine Verzoegerung für die Spielzuege der Computer """
        self.verzoegerung_in_sekunden = verzoegerung_sekunden