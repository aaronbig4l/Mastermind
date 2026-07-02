from abc import ABC, abstractmethod

from domain.spielbrett.Brett import Brett


class SpielRepositoryPort(ABC):
    """Abstract Class des Spiel Repository Ports"""

    @abstractmethod
    def speichern(
        self,
        brett: Brett,
        rolle: str,
        modus: str,
        verzoegerung: float | None = None,
        zeitlimit: float | None = None,
    ) -> None:
        """Speichert ein aktives Spiel in eine JSON

        Args:
            brett: Brett welchest gespeichert werden soll.
            rolle: Die Rolle die der User einnimmt.
            modus: Der Modus in dem Gespielt wurde.
            verzoegerung: Optionale Verzögerungszeit für den Verögerungs Modus.
            zeitlimit: Optionales Zeitlimit für den Zeitlimit Modus.
        """
        pass

    @abstractmethod
    def laden(self) -> dict:
        """Lädt ein Spiel von einer JSON und wandelt es in ein dictionary

        Returns:
            Dictionary mit den Daten aus der JSON
        """
        pass
