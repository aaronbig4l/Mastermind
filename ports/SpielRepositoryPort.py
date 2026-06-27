from abc import ABC, abstractmethod

from domain.spielbrett.Brett import Brett

class SpielRepositoryPort(ABC):
    @abstractmethod
    def speichern(
            self,
            brett: Brett,
            rolle: str,
            modus: str,
            verzoegerung: float | None = None,
            zeitlimit: float | None = None,
    ) -> None:
        pass

    @abstractmethod
    def laden(self) -> dict:
        pass

