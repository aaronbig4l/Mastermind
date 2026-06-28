import threading
from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Code import Code
from domain.spielbrett.Geheimcode import Geheimcode
from ports.CodiererPort import CodiererPort


class CodiererMensch(CodiererPort):
    def __init__(self, anzahl_positionen: int, geheimcode: Geheimcode):
        self._geheimcode = geheimcode
        self.anzahl_positionen = anzahl_positionen
        self._feedback_event = threading.Event()
        self._bewertung: Bewertung | None = None
        self._on_ratecode_erhalten: callable = None

    @property
    def ist_mensch(self) -> bool:
        return True

    def geheim_erstellen(self) -> Geheimcode:
        return self._geheimcode

    def set_on_ratecode_erhalten(self, callback: callable) -> None:
        self._on_ratecode_erhalten = callback

    def vergleichen(self, rat: Code, geheim: Code) -> Bewertung:
        print("🔴 vergleichen() → WAITS FOR EVENT!")
        if self._on_ratecode_erhalten:
            self._on_ratecode_erhalten(rat)
        self._feedback_event.clear()
        self._feedback_event.wait()          # wait till OK is clicked
        print("🟢 vergleichen() → EVENT READY!")
        return self._bewertung

    def feedback_setzen(self, bewertung: Bewertung) -> None:
        self._bewertung = bewertung
        self._feedback_event.set()