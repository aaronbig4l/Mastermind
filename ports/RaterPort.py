# pylint: disable=invalid-name, missing-function-docstring, missing-module-docstring, missing-class-docstring
from abc import ABC, abstractmethod


class RaterPort(ABC):
    @abstractmethod
    def bewertung_setzen(self, bewertung):
        pass

    @abstractmethod
    def raten(self):
        pass
