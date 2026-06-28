from abc import abstractmethod, ABC

from domain.spielbrett.Brett import Brett
from domain.SpielZustand import SpielZustand


class SpielAusgabePort(ABC):
    """Driven Port: Spiel informiert die UI über Zustandsänderungen."""

    @abstractmethod
    def menu_zeigen(self) -> None:
        pass

    @abstractmethod
    def spielfeld_zeigen(self, brett: Brett, spieler_rolle: str) -> None:
        pass

    @abstractmethod
    def pause_zeigen(self) -> None:
        pass

    @abstractmethod
    def ende_zeigen(self, zustand: SpielZustand) -> None:
        pass
