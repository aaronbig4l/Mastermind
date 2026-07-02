from abc import abstractmethod, ABC

from domain.spielbrett.Brett import Brett
from domain.SpielZustand import SpielZustand


class SpielAusgabePort(ABC):
    """Driven Port: Spiel informiert die UI über Zustandsänderungen."""

    @abstractmethod
    def menu_zeigen(self) -> None:
        """Zeigt das Hauptmenu"""
        pass

    @abstractmethod
    def spielfeld_zeigen(self, brett: Brett, spieler_rolle: str) -> None:
        """Zeigt das Spielfeld
        Args
            brett: Das Brett auf dem gespielt wird
            spieler_rolle: Die Rolle des Users
        """
        pass

    @abstractmethod
    def pause_zeigen(self) -> None:
        """Zeigt eine Pause"""
        pass

    @abstractmethod
    def ende_zeigen(self, zustand: SpielZustand) -> None:
        """Zeigt das Ende eines Spiels

        Args
            zustand: Der zur zeitige Spielzustand falls man gewonnen oder verloren hat
        """
        pass
