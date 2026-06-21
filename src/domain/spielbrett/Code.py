from src.domain.spielbrett.Farbe import Farbe

class Code():
    def __init__(self, liste_von_farbe:list[Farbe]):
        if not (len(liste_von_farbe) == 5):
            raise ValueError("Der Code muss 5 Farben haben")

        self._farbcode = liste_von_farbe

    def get_farbcode(self) -> list[Farbe]:
        return self._farbcode