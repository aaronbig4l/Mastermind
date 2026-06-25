from abc import abstractmethod, ABC


class SpielAusgabePort(ABC):
    @abstractmethod
    def menu_zeigen(self) -> None:
        pass

    @abstractmethod
    def spielfeld_zeigen(self, brett, spieler_rolle: str) -> None:
        pass

    @abstractmethod
    def pause_zeigen(self) -> None:
        pass

    @abstractmethod
    def ende_zeigen(self) -> None:
        pass