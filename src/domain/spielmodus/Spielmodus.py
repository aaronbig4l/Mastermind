from abc import ABC, abstractmethod

from src.ports import CodiererPort
from src.ports import RaterPort
from src.domain.spielbrett.Brett import Brett

class Spielmodus(ABC):

    @abstractmethod
    def spielzug(self, brett: Brett, codierer: CodiererPort, rater: RaterPort):
        pass


    def get_zeitlimit(self) -> float:
        return 0
