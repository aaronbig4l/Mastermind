class Zuschauer:
    """Zuschauer Klasse für, wenn der Codiere und der Bewerter beide vom Computer gesteuert werden"""

    def __init__(self, verzoegerung_in_sekunden: float = 0.0):
        """Initalisiert der Zuschauer Klasse"""
        self.verzoegerung_in_sekunden = verzoegerung_in_sekunden

    def verzoegerung_setzen(self, verzoegerung_sekunden: float):
        """Setzt eine Verzoegerung für die Spielzuege der Computer

        Args:
            verzoegerung_sekunden: Wie viele Sekunden vergehen müssen damit der nächste Zug passieren darf
        """
        self.verzoegerung_in_sekunden = verzoegerung_sekunden
