from domain.spielbrett.Farbe import Farbe

class Bewertung():
    def __init__(self, liste_von_farbe:list[Farbe], anzahl_positionen: int):
        self.anzahl_weiss = None
        self.anzahl_schwarz = None
        self.farbcode = None
        self.anzahl_positionen = anzahl_positionen
        self.set_farbcode(liste_von_farbe)

    def set_farbcode(self, neue_liste_von_farben: list[Farbe]) -> None:
        if not (0 <= len(neue_liste_von_farben) <= self.anzahl_positionen):
            raise ValueError("Die Bewertung muss zwischen 0 und anzahl_positionen Farben haben")

        for farbe in neue_liste_von_farben:
            if farbe not in [Farbe.SCHWARZ, Farbe.WEISS]:
                raise ValueError("Nur schwarze oder weiße Farben sind erlaubt")

        self.farbcode = neue_liste_von_farben
        self.anzahl_schwarz = neue_liste_von_farben.count(Farbe.SCHWARZ)
        self.anzahl_weiss = neue_liste_von_farben.count(Farbe.WEISS)


    def to_string(self) -> str:
        return ",".join(str(farbe.value) for farbe in self.farbcode)

    @classmethod
    def from_string(cls, text: str, anzahl_positionen: int) -> "Bewertung":
        if not text:
            return cls([], anzahl_positionen)
        farben = [Farbe(int(x)) for x in text.split(",")]
        return cls(farben, anzahl_positionen)