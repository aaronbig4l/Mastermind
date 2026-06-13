from abc import ABC, abstractmethod

from ports.CodiererPort import CodiererPort
from ports.RaterPort import RaterPort
from domain.spielbrett.Brett import Brett

class Spielmodus(ABC):

    @abstractmethod
    def spielzug(self, brett: Brett, codierer: CodiererPort, rater: RaterPort):
        pass


    def get_zeitlimit(self) -> float:
        return 0

    def ist_verzoegert(self) -> bool:
        return False

