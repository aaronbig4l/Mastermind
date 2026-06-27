from domain.spielbrett.Farbe import Farbe


class Bewertung():
    def __init__(self, liste_von_farbe: list[Farbe], anzahl_positionen: int):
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
        return "".join(str(farbe.value) for farbe in self.farbcode)

    @classmethod
    def from_string(cls, text: str, anzahl_positionen: int) -> "Bewertung":
        if not text:
            return cls([], anzahl_positionen)
        farben = [Farbe(int(x)) for x in text]
        return cls(farben, anzahl_positionen)

    @classmethod
    def bewerten(cls, rat: list[Farbe], code: list[Farbe]) -> "Bewertung":
        """Erstellt eine Bewertung basierend auf dem Vergleich von Rateversuch und Code."""
        schwarz = 0
        rest_rat = []
        rest_code = []

        for geratene_farbe, echte_farbe in zip(rat, code):
            if geratene_farbe == echte_farbe:
                schwarz += 1
            else:
                rest_rat.append(geratene_farbe)
                rest_code.append(echte_farbe)

        weiss = 0
        for farbe in rest_rat:
            if farbe in rest_code:
                weiss += 1
                rest_code.remove(farbe)

        stifte_liste = [Farbe.SCHWARZ] * schwarz + [Farbe.WEISS] * weiss
        return cls(stifte_liste, anzahl_positionen=len(code))

    # --- Wichtig für den Counter in RaterKI ---

    def __eq__(self, other):
        """Zwei Bewertungen sind gleich, wenn sie dieselbe Anzahl schwarz und weiß haben."""
        if not isinstance(other, Bewertung):
            return False
        return (self.anzahl_schwarz == other.anzahl_schwarz and
                self.anzahl_weiss == other.anzahl_weiss)

    def __hash__(self):
        """Erlaubt es, das Objekt in Sets und Countern zu verwenden."""
        return hash((self.anzahl_schwarz, self.anzahl_weiss))