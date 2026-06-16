from abc import ABC, abstractmethod

class SpielAusgabePort(ABC):

    # TODO - Abstract class documentation

    @abstractmethod
    def zeige_hauptmenue(self) -> None:
        pass

    # --- Mod Select Screens depending on the Role ---

    @abstractmethod
    def zeige_modus_auswahl_rater(self) -> None:
        pass

    @abstractmethod
    def zeige_modus_auswahl_codierer(self) -> None:
        pass

    @abstractmethod
    def zeige_modus_auswahl_zuschauer(self) -> None:
        pass

    @abstractmethod
    def zeige_spiel_forsetzen(self) -> None:
        pass

    # --- Playing Screens depending on the Role ---

    @abstractmethod
    def zeige_spielfeld_rater(self) -> None:
        pass

    @abstractmethod
    def zeige_spielfeld_codierer(self) -> None:
        pass

    @abstractmethod
    def zeige_spielfeld_zuschauer(self) -> None:
        pass

    # --- End Screens ---

    @abstractmethod
    def zeige_winscreen(self) -> None:
        pass

    @abstractmethod
    def zeige_losescreen(self) -> None:
        pass
