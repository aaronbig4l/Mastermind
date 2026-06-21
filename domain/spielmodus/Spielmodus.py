from abc import ABC, abstractmethod

from domain.spielbrett.Brett import Brett
from ports.CodiererPort import CodiererPort
from ports.RaterPort import RaterPort


class Spielmodus(ABC):

    @abstractmethod
    def spielzug(self, brett: Brett, codierer: CodiererPort, rater: RaterPort):
        pass


    def get_zeitlimit(self) -> float:
        return 0
