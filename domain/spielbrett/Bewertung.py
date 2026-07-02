from domain.spielbrett.Farbe import Farbe


class Bewertung:
    """Bewertung eines Rateversuchs mit schwarzen und weißen Pins."""

    def __init__(self, liste_von_farbe: list[Farbe]):
        """Initialisiert die Bewertung mit einer Liste von Farben

        Args:
            liste_von_farbe: Die Liste an Farben die übergeben wird um die Bewertung zu erstellen
        """
        self.anzahl_weiss: int = 0
        self.anzahl_schwarz: int = 0
        self.farbcode: list[Farbe] = []
        self._set_farbcode(liste_von_farbe)

    def _set_farbcode(self, farben: list[Farbe]) -> None:
        """Setzt den Farbcode dieser Bewertung

        Args:
            farben: Die Liste an Farben die übergeben wird, um die Bewertung zu setzen

        Raises:
            ValueError: Wenn der Farbcode eine andere Farbe hat als schwarz oder weiss
        """
        for farbe in farben:
            if farbe not in (Farbe.SCHWARZ, Farbe.WEISS):
                raise ValueError("Nur SCHWARZ oder WEISS erlaubt.")
        self.farbcode = farben
        self.anzahl_schwarz = farben.count(Farbe.SCHWARZ)
        self.anzahl_weiss = farben.count(Farbe.WEISS)

    def to_string(self) -> str:
        """Wandelt den Farbcode der Bewertung in einen String

        Returns:
            String im format "123"
        """
        return "".join(str(farbe.value) for farbe in self.farbcode)

    @classmethod
    def from_string(cls, text: str) -> "Bewertung":
        """Erstellt eine Bewertung aus einem String

        Args:
            text: String mit dem Inhalt für eine Bewertung

        Returns:
            Bewertung erzeugt aus dem String
        """
        if not text:
            return cls([])
        farben = [Farbe(int(x)) for x in text]
        return cls(farben)

    @classmethod
    def bewerten(cls, rat: list[Farbe], code: list[Farbe]) -> "Bewertung":
        """Bewertet einen Rateversuch

        Args:
            rat: Der geratene Code
            code: Der Geheimcode

        Returns:
            Eine Bewertung basierend den Codes
        """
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
        return cls(stifte_liste)

    def __eq__(self, other):
        if not isinstance(other, Bewertung):
            return False
        return (
            self.anzahl_schwarz == other.anzahl_schwarz
            and self.anzahl_weiss == other.anzahl_weiss
        )

    def __hash__(self):
        return hash((self.anzahl_schwarz, self.anzahl_weiss))
