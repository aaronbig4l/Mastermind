from abc import ABC, abstractmethod



class SpielRepositoryPort(ABC):
    @abstractmethod
    def speichern(self, spiel, brett, spieler_rolle: str):
        pass

    @abstractmethod
    def laden(self):
        pass