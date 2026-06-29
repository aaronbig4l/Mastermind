from dataclasses import dataclass


@dataclass
class SpielConfig:
    """Konfigurationsdaten für ein neues Spiel.

    Wird vom Controller befüllt und an den SpielService übergeben.
    Bündelt alle Parameter, die zur Spielerstellung nötig sind.
    """

    anzahl_positionen: int = 5
    anzahl_farben: int = 8
    anzahl_versuche: int = 10
    spielername: str = "Spieler"
    ist_entfernt: bool = False
    ip: str | None = None
    port: int | None = None
