from domain.spielmodus.NormalesSpiel import NormalesSpiel
from domain.spielmodus.Spielmodus import Spielmodus
from domain.spielmodus.VerzoegertesFeedbackSpiel import VerzoegertesFeedbackSpiel
from domain.spielmodus.ZeitlimitSpiel import ZeitlimitSpiel


class SpielmodusFactory:
    """Erstellt Spielmodus-Instanzen anhand eines Modus-Namens.

    Zentrale Stelle für die Modus-Erstellung, genutzt von SpielStartHandler
    (neues Spiel) und SpielService (Spiel fortsetzen).
    """

    SPIELMODI = {
        "Standard": lambda _: NormalesSpiel(),
        "Feedback": lambda _: VerzoegertesFeedbackSpiel(),
        "Zeitlimit": lambda zeitlimit: ZeitlimitSpiel(zeitlimit),
    }

    @classmethod
    def erstellen(cls, modus_name: str, zeitlimit: float = 0) -> Spielmodus:
        """Erstellt den passenden Spielmodus.

        Args:
            modus_name: "Standard", "Feedback" oder "Zeitlimit".
            zeitlimit: Zeitlimit in Sekunden (nur für Zeitlimit-Modus relevant).

        Returns:
            Die passende Spielmodus-Instanz.

        Raises:
            ValueError: Wenn der Modus-Name unbekannt ist.
        """
        if modus_name not in cls.SPIELMODI:
            raise ValueError(f"Unbekannter Spielmodus: {modus_name}")
        return cls.SPIELMODI[modus_name](zeitlimit)
