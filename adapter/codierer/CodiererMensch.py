import threading
from typing import Callable

from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Geheimcode import Geheimcode
from domain.spielbrett.Ratecode import Ratecode
from ports.CodiererPort import CodiererPort


class CodiererMensch(CodiererPort):
    """Menschlicher Codierer: wartet auf manuelle Bewertung über die UI.

    vergleichen() blockiert den Thread bis der Mensch über die UI
    seine Bewertung (schwarze/weiße Pins) abgegeben und bestätigt hat.
    Die Kommunikation läuft über ein threading.Event.
    """

    def __init__(self, anzahl_positionen: int, geheimcode: Geheimcode):
        """Inizialisiert den Codierer Mensch mit dem Geheimcode und der Anzahl der Positionen.

        Args:
            anzahl_positionen: Die Anzahl Positionen, die die Bewertung haben kann
            geheimcode: Der Geheimcode der zu erraten ist
        """
        self._geheimcode = geheimcode
        self._anzahl_positionen = anzahl_positionen
        self._feedback_event = threading.Event()
        self._bewertung: Bewertung | None = None
        self._on_ratecode_erhalten: Callable | None = None

    def geheim_erstellen(self) -> Geheimcode:
        """Gibt den manuell gesetzten Geheimcode zurück.

        Returns:
            Den manuell gesetzten Geheimcode.
        """
        return self._geheimcode

    def set_on_ratecode_erhalten(self, callback: Callable) -> None:
        """Setzt den Callback der aufgerufen wird wenn die KI einen Ratecode abgibt.

        Args:
            callback: Funktion die den Ratecode entgegennimmt (für UI-Anzeige).
        """
        self._on_ratecode_erhalten = callback

    def vergleichen(self, rat: Ratecode, geheim: Geheimcode) -> Bewertung:
        """Wartet bis der Mensch die Bewertung über die UI gesetzt hat.

        1. Benachrichtigt die UI über den neuen Ratecode (Callback).
        2. Blockiert den Thread bis feedback_setzen() aufgerufen wird.
        3. Gibt die vom Mensch gesetzte Bewertung zurück.

        Args:
            rat: Der Ratecode vom Rater der zu bewerten
            geheim: Der Geheimcode, der vom Rater zu erraten ist

        Returns:
            Die Bewertung des Ratecodes
        """
        if self._on_ratecode_erhalten is not None:
            self._on_ratecode_erhalten(rat)
        self._feedback_event.clear()
        self._feedback_event.wait()
        return self._bewertung

    def feedback_setzen(self, bewertung: Bewertung) -> None:
        """Wird vom UI-Handler aufgerufen wenn der Mensch OK klickt.

        Entblockt vergleichen() und übergibt die Bewertung.

        Args:
            bewertung: Die Bewertung vom Codierer

        """
        self._bewertung = bewertung
        self._feedback_event.set()
