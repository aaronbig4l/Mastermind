from abc import ABC, abstractmethod


class RaterPort(ABC):

    @abstractmethod
    def raten(self):
        pass
