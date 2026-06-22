from domain.spielbrett.Farbe import Farbe

class Code():

    def __init__(self, liste_von_farbe: list[Farbe], anzahl_positionen: int):
        if not (len(liste_von_farbe) == anzahl_positionen):
            raise ValueError("Der Code muss genauso lang wie die Positionen sein")
        self._farbcode = liste_von_farbe

    def get_farbcode(self) -> list[Farbe]:
        return self._farbcode

    def to_string(self) -> str:
        return ",".join(str(farbe.value) for farbe in self._farbcode)

    @classmethod
    def from_string(cls, text: str, anzahl_positionen: int) -> "Code":
        farben = [Farbe(int(x)) for x in text.split(",")]
        return cls(farben, anzahl_positionen)