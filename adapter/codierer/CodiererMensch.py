import threading
from typing import Callable

from application.exceptions.inkonsistente_bewertung_fehler import InkonsistenteBewertungFehler
from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Code import Code
from domain.spielbrett.Geheimcode import Geheimcode
from ports.CodiererPort import CodiererPort


class CodiererMensch(CodiererPort):
    """Menschlicher Codierer: wartet auf manuelle Bewertung über die UI.

    vergleichen() blockiert den Thread bis der Mensch über die UI
    seine Bewertung (schwarze/weiße Pins) abgegeben und bestätigt hat.
    Die Kommunikation läuft über ein threading.Event.
    """

    def __init__(self, anzahl_positionen: int, geheimcode: Geheimcode):
        self._geheimcode = geheimcode
        self._anzahl_positionen = anzahl_positionen
        self._feedback_event = threading.Event()
        self._bewertung: Bewertung | None = None
        self._on_ratecode_erhalten: Callable | None = None

    def geheim_erstellen(self) -> Geheimcode:
        """Gibt den manuell gesetzten Geheimcode zurück."""
        return self._geheimcode

    def set_on_ratecode_erhalten(self, callback: Callable) -> None:
        """Setzt den Callback der aufgerufen wird wenn die KI einen Ratecode abgibt.

        Args:
            callback: Funktion die den Ratecode entgegennimmt (für UI-Anzeige).
        """
        self._on_ratecode_erhalten = callback

    def vergleichen(self, rat: Code, geheim: Code) -> Bewertung:
        """Wartet bis der Mensch die Bewertung über die UI gesetzt hat.

        1. Benachrichtigt die UI über den neuen Ratecode (Callback).
        2. Blockiert den Thread bis feedback_setzen() aufgerufen wird.
        3. Gibt die vom Mensch gesetzte Bewertung zurück.
        """
        if self._on_ratecode_erhalten is not None:
            self._on_ratecode_erhalten(rat)
        self._feedback_event.clear()
        self._feedback_event.wait()
        
        korrekte = Bewertung.bewerten(rat.get_farbcode(), self._geheimcode.get_farbcode())
        if (self._bewertung.anzahl_schwarz != korrekte.anzahl_schwarz
                or self._bewertung.anzahl_weiss != korrekte.anzahl_weiss):
            raise InkonsistenteBewertungFehler("Bewertung stimmt nicht mit Geheimcode überein.")

        return self._bewertung

    def feedback_setzen(self, bewertung: Bewertung) -> None:
        """Wird vom UI-Handler aufgerufen wenn der Mensch OK klickt.

        Entblockt vergleichen() und übergibt die Bewertung.
        """
        self._bewertung = bewertung
        self._feedback_event.set()