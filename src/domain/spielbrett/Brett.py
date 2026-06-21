from src.domain.spielbrett.Rateversuch import Rateversuch


class Brett:
    def __init__(self):
        self.rate_versuche: list[Rateversuch] = []

    def versuch_hinzufuegen(self,rateversuch:Rateversuch) -> None:
        self.rate_versuche.append(rateversuch)