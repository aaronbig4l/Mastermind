from domain.spielbrett.Farbe import Farbe


class Code:
    """Stellt ein Farbcode dar"""

    def __init__(self, liste_von_farbe: list[Farbe], anzahl_positionen: int):
        """Initialsiert den Code

        Args:
            liste_von_farbe: Liste an Farben die in den Code umgewandelt werden
            anzahl_positionen: Wie viele Positionen der Code haben darf

        Raises:
            ValueError wenn der Code länger ist als erlaubte anazhl von Positionen
        """
        if not (len(liste_von_farbe) == anzahl_positionen):
            raise ValueError("Der Code muss genauso lang wie die Positionen sein")
        self._farbcode = liste_von_farbe

    def get_farbcode(self) -> list[Farbe]:
        """Gibt den Farbcode wieder

        Returns:
            Den Farbcode des Codes
        """
        return self._farbcode

    def to_string(self) -> str:
        """Wandelt den Farbcode in eine String

        Returns:
            Erstellter String im Format "12345"
        """
        return "".join(str(farbe.value) for farbe in self._farbcode)

    @classmethod
    def from_string(cls, text: str, anzahl_positionen: int) -> "Code":
        """Erstellt einen Code aus einem String

        Args:
            text: Der zu erstellende Code
            anzahl_positionen: Wie viele maximale Positionen der Code haben darf

        Returns:
            Ein produzierter Code
        """
        farben = [Farbe(int(x)) for x in text]
        return cls(farben, anzahl_positionen)
