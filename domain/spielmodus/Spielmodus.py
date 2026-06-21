from abc import ABC, abstractmethod

from ports import CodiererPort
from ports import RaterPort
from domain.spielbrett.Brett import Brett

class Spielmodus(ABC):

    @abstractmethod
    def spielzug(self, brett: Brett, codierer: CodiererPort, rater: RaterPort):
        pass


    def get_zeitlimit(self) -> float:
        return 0
