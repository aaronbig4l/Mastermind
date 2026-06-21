from src.domain.spielbrett.Farbe import Farbe

class Bewertung():
    def __init__(self, liste_von_farbe:list[Farbe]):
        if not (0 <= len(liste_von_farbe) <= 5):
            raise ValueError("Die Bewertung muss zwischen 0 und 5 Farben haben")

        for farbe in liste_von_farbe:
            if farbe not in [Farbe.SCHWARZ, Farbe.WEIß]:
                raise ValueError("Nur schwarze oder weiße Farben sind erlaubt")

        self.farbcode = liste_von_farbe
        self.anzahl_schwarz = liste_von_farbe.count(Farbe.SCHWARZ)
        self.anzahl_weiss = liste_von_farbe.count(Farbe.WEIß)

    def set_farbcode(self, neue_liste_von_farben: list[Farbe]) -> None:
        if not (0 <= len(neue_liste_von_farben) <= 5):
            raise ValueError("Die Bewertung muss zwischen 0 und 5 Farben haben")

        for farbe in neue_liste_von_farben:
            if farbe not in [Farbe.SCHWARZ, Farbe.WEIß]:
                raise ValueError("Nur schwarze oder weiße Farben sind erlaubt")

        self.farbcode = neue_liste_von_farben
        self.anzahl_schwarz = neue_liste_von_farben.count(Farbe.SCHWARZ)
        self.anzahl_weiss = neue_liste_von_farben.count(Farbe.WEIß)

