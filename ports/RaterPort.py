# pylint: disable=invalid-name, missing-function-docstring, missing-module-docstring, missing-class-docstring
from abc import ABC, abstractmethod


class RaterPort(ABC):
    @property
    def ist_mensch(self) -> bool:
        return False

    @abstractmethod
    def bewertung_setzen(self, bewertung):
        pass

    @abstractmethod
    def raten(self):
        pass
