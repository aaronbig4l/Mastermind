import threading
from typing import Callable

from adapter.ui.UIView import UIView
from application.services.SpielService import SpielService
from domain.SpielZustand import SpielZustand
from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Farbe import Farbe


class SpielzugHandler:

    def __init__(self, view: UIView, service: SpielService,
                 on_gewonnen: Callable, on_verloren: Callable, on_geschummelt: Callable, on_zug_erfolgreich: Callable):
        self._aktiv: bool = False
        self._after_id = None
        self._view = view
        self._service = service
        self._on_gewonnen = on_gewonnen
        self._on_verloren = on_verloren
        self._on_geschummelt = on_geschummelt
        self._on_zug_erfolgreich = on_zug_erfolgreich
        self.current_guess: list[str] = []
        self._warte_auf_feedback: bool = False

    # --- Mensch-Spielzug (Rater-Modus) ---

    def farbe_gewaehlt(self, color: str, anzahl_positionen: int) -> None:
        """Verarbeitet die Farbauswahl des menschlichen Raters.

        Args:
            color: Hex-Farbcode der gewählten Farbe.
            anzahl_positionen: Maximale Anzahl Positionen im Ratecode.
        """
        if len(self.current_guess) >= anzahl_positionen:
            return
        self.current_guess.append(color)
        self._view.update_active_slot(len(self.current_guess) - 1, color)
        if len(self.current_guess) == anzahl_positionen:
            self._view.set_confirm_button_enabled(True)

    def spielzug_bestaetigen(self, anzahl_positionen: int) -> None:
        """Verarbeitet den bestätigten Spielzug des menschlichen Raters.

        Args:
            anzahl_positionen: Erwartete Anzahl Farben im Ratecode.
        """
        if not self._service.hat_aktives_spiel():
            return
        if len(self.current_guess) != anzahl_positionen:
            return

        self._view.add_guess_to_board(self.current_guess)
        farben = Farbe.hex_to_enum_farben(self.current_guess)
        zustand = self._service.spielzug(farben)

        letzter = self._service.get_letzter_versuch()
        if letzter is not None:
            self._zeige_feedback(letzter.bewertung)

        self.current_guess = []
        self._view.clear_active_slots()
        self._view.set_confirm_button_enabled(False)
        if self._on_zug_erfolgreich:
            self._view.root.after(0, self._on_zug_erfolgreich)
        self._verarbeite_spielzustand(zustand)

    def letzte_farbe_loeschen(self):
        if not self.current_guess:
            return
        self.current_guess.pop()
        canvas, circle = self._view.active_slots[len(self.current_guess)]
        canvas.itemconfig(circle, fill="#cbd5e1")
        self._view.set_confirm_button_enabled(False)

    # --- KI-Rater (Codierer-Modus) ---
    def ki_spielzug_schleife_starten(self) -> None:
        """Startet die KI-Schleife."""
        self._aktiv = True
        self._ki_spielzug_schleife()

    def _ki_spielzug_schleife(self) -> None:
        """Interner Schleifendurchlauf."""

        if not self._service.hat_aktives_spiel():
            return
        if self._service.spiel.spielzustand != SpielZustand.IMSPIEL:
            self._verarbeite_spielzustand(self._service.spiel.spielzustand)
            return

        self._warte_auf_feedback = False

        def _zug_in_thread():
            zustand = self._service.spielzug()
            self._view.root.after(0, lambda: self._nach_ki_spielzug(zustand))

        threading.Thread(target=_zug_in_thread, daemon=True).start()

    def on_ratecode_erhalten(self, rat) -> None:
        ratecode_hex = Farbe.enum_to_hex_farben(rat.get_farbcode())
        self._view.root.after(0, lambda: self._zeige_ratecode(ratecode_hex))

    def _zeige_ratecode(self, ratecode_hex: list[str]) -> None:
        if not self._aktiv:
            return
        self._view.add_guess_to_board(ratecode_hex)
        self._aktuelle_feedback_row = self._view.current_feedback_row
        self._warte_auf_feedback = True
        self._view.set_feedback_eingabe_aktiv(True)
        if self._on_zug_erfolgreich:
            self._view.root.after(0, self._on_zug_erfolgreich)

    def _nach_ki_spielzug(self, zustand: SpielZustand) -> None:
        if not self._aktiv:
            return
        print(f"📋 _nach_ki_spielzug() → zustand: {zustand}")

        self._warte_auf_feedback = False

        if zustand == SpielZustand.IMSPIEL:
            self._ki_spielzug_schleife()
        else:
            self._verarbeite_spielzustand(zustand)

    def feedback_bestaetigen(self) -> None:
        if not self._warte_auf_feedback:
            return

        self._warte_auf_feedback = False
        self._view.set_feedback_eingabe_aktiv(False)

        hex_farben = self._view.get_feedback_farben(self._aktuelle_feedback_row)
        farben = Farbe.hex_to_enum_farben(hex_farben)
        bewertung = Bewertung(farben)

        self._view.feedback_zuruecksetzen()
        self._service.feedback_setzen(bewertung)

    def _zeige_feedback(self, bewertung):
        """Zeigt die Bewertung als Feedback-Pins in der UI an."""
        hex_farben = Farbe.enum_to_hex_farben(bewertung.farbcode)
        print("UI:", bewertung.farbcode)
        for farbe in hex_farben:
            self._view.add_feedback_pin(farbe)
        self._view.feedback_zuruecksetzen()

    def on_feedback_pin_klick(self, color: str) -> None:
        """Setzt einen Feedback-Pin. Nur möglich, wenn auf Feedback gewartet wird."""
        if not self._warte_auf_feedback:
            return
        self._view.add_feedback_pin(color)

    def _verarbeite_spielzustand(self, zustand: SpielZustand) -> None:
        """Leitet das Spielergebnis an den Controller weiter."""
        if zustand == SpielZustand.GEWONNEN:
            self._on_gewonnen()
        elif zustand == SpielZustand.VERLOREN:
            self._on_verloren()
        elif zustand == SpielZustand.GESCHUMMELT:
            self._on_geschummelt()

    def reset(self) -> None:
        """Setzt den Handler-State für ein neues Spiel zurück."""
        self.current_guess = []
        self._warte_auf_feedback = False
        self._aktiv = False
        if self._after_id is not None:
            self._view.root.after_cancel(self._after_id)
            self._after_id = None

    def board_wiederherstellen(self, rate_versuche: list) -> None:
        """Stellt das Board aus gespeicherten Rateversuchen wieder her."""
        for versuch in rate_versuche:
            ratecode_hex = Farbe.enum_to_hex_farben(versuch.rate_code.get_farbcode())
            self._view.add_guess_to_board(ratecode_hex)
            self._zeige_feedback(versuch.bewertung)

    # --- KI-Rater vs KI-Codierer (Zuschauer-Modus) ---

    def zuschauer_spielzug_schleife_starten(self) -> None:
        self._aktiv = True
        self._zuschauer_spielzug_schleife()

    def _zuschauer_spielzug_schleife(self) -> None:
        if not self._aktiv:
            return
        print("zuschauer_spielzug_schleife() angefangen!")
        if not self._service.hat_aktives_spiel():
            return
        if self._service.spiel.spielzustand != SpielZustand.IMSPIEL:
            self._verarbeite_spielzustand(self._service.spiel.spielzustand)
            return

        def _zug_in_thread():
            zustand = self._service.spielzug()

            letzter = self._service.get_letzter_versuch()
            if letzter is not None:
                ratecode_hex = Farbe.enum_to_hex_farben(letzter.rate_code.get_farbcode())

                def _zeige_und_weiter(z=zustand, b=letzter.bewertung, r=ratecode_hex):
                    if not self._aktiv:
                        return
                    if not self._service.hat_aktives_spiel():
                        return
                    self._view.add_guess_to_board(r)
                    self._zeige_feedback(b)
                    if self._on_zug_erfolgreich:
                        self._view.root.after(0, self._on_zug_erfolgreich)
                    if z == SpielZustand.IMSPIEL:
                        self._after_id = self._view.root.after(1500, self._zuschauer_spielzug_schleife)
                    else:
                        self._after_id = self._view.root.after(1500, lambda: self._verarbeite_spielzustand(z))

                self._view.root.after(0, _zeige_und_weiter)
            else:
                self._view.root.after(0, lambda: self._verarbeite_spielzustand(zustand))

        threading.Thread(target=_zug_in_thread, daemon=True).start()

    def letzten_feedback_pin_loeschen(self) -> None:
        """Löscht den zuletzt gesetzten Feedback-Pin im Codierer-Modus."""
        if not self._warte_auf_feedback:
            return
        self._view.remove_last_feedback_pin(self._aktuelle_feedback_row)