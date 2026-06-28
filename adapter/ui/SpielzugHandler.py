import threading
from typing import Callable

from adapter.ui.UIView import UIView
from application.services.SpielService import SpielService
from domain.SpielZustand import SpielZustand
from domain.spielbrett.Farbe import Farbe


class SpielzugHandler:

    def __init__(self, view: UIView, service: SpielService,
                 on_gewonnen: Callable, on_verloren: Callable):
        self._view = view
        self._service = service
        self._on_gewonnen = on_gewonnen
        self._on_verloren = on_verloren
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

        self._verarbeite_spielzustand(zustand)

    def letzte_farbe_loeschen(self):
        if not self.current_guess:
            return
        self.current_guess.pop()
        canvas, circle = self._view.active_slots[len(self.current_guess)]
        canvas.itemconfig(circle, fill="#cbd5e1")
        self._view.set_confirm_button_enabled(False)

    # --- KI-Rater (Codierer-Modus) ---

    def ki_spielzug_schleife(self) -> None:
        print("🚀 ki_spielzug_schleife() angefangen!")
        if not self._service.hat_aktives_spiel():
            return
        if self._service.spiel.spielzustand != SpielZustand.IMSPIEL:
            self._verarbeite_spielzustand(self._service.spiel.spielzustand)
            return

        from adapter.codierer.CodiererMensch import CodiererMensch
        codierer = self._service.spiel.codierer
        if isinstance(codierer, CodiererMensch):
            codierer.set_on_ratecode_erhalten(self._on_ratecode_erhalten)

        self._warte_auf_feedback = True

        def _zug_in_thread():
            zustand = self._service.spielzug()
            # spielzug done (feedback given, NormalesSpiel ende)
            self._view.root.after(0, lambda: self._nach_ki_spielzug(zustand))

        threading.Thread(target=_zug_in_thread, daemon=True).start()

    def zuschauer_spielzug_schleife(self) -> None:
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
                    self._view.add_guess_to_board(r)
                    self._zeige_feedback(b)
                    if z == SpielZustand.IMSPIEL:
                        self._view.root.after(2000, self.zuschauer_spielzug_schleife)
                    else:
                        self._view.root.after(2000, lambda: self._verarbeite_spielzustand(z))

                self._view.root.after(0, _zeige_und_weiter)
            else:
                self._view.root.after(0, lambda: self._verarbeite_spielzustand(zustand))

        threading.Thread(target=_zug_in_thread, daemon=True).start()

    def _on_ratecode_erhalten(self, rat) -> None:
        ratecode_hex = Farbe.enum_to_hex_farben(rat.get_farbcode())
        self._view.root.after(0, lambda: self._view.add_guess_to_board(ratecode_hex))

    def _nach_ki_spielzug(self, zustand: SpielZustand) -> None:
        print(f"📋 _nach_ki_spielzug() → zustand: {zustand}")
        self._warte_auf_feedback = False
        if zustand == SpielZustand.IMSPIEL:
            self.ki_spielzug_schleife()
        else:
            self._verarbeite_spielzustand(zustand)

    def feedback_bestaetigen(self) -> None:
        """CALL WHEN OK IS CLICKED IN FEEDBACK SCREEN."""
        if not self._warte_auf_feedback:
            print("⚠️ Warte auf Feedback ist nicht aktiv!")
            return

        from adapter.codierer.CodiererMensch import CodiererMensch
        from domain.spielbrett.Bewertung import Bewertung

        print("🖱️ feedback_bestaetigen() angerufen")

        row_index = len(self._view.feedback_rows) - 1 - self._view.current_feedback_row
        row_dots = self._view.feedback_rows[row_index]

        farben = []
        for dot in row_dots:
            fg = dot["fg"]
            if fg == "#000000":
                farben.append(Farbe.SCHWARZ)
            elif fg.lower() == "#ffffff":
                farben.append(Farbe.WEISS)

        bewertung = Bewertung(farben, self._service.spiel.brett.anzahl_positionen)
        print(f"✅ feedback: S={bewertung.anzahl_schwarz} W={bewertung.anzahl_weiss}")

        self._view.current_feedback_pin = 0
        self._view.current_feedback_row += 1

        codierer = self._service.spiel.codierer
        if isinstance(codierer, CodiererMensch):
            codierer.feedback_setzen(bewertung)

    def _zeige_feedback(self, bewertung):
        for farbe in bewertung.farbcode:
            if farbe == Farbe.SCHWARZ:
                self._view.add_feedback_pin("#000000")
            elif farbe == Farbe.WEISS:
                self._view.add_feedback_pin("#FFFFFF")
        self._view.current_feedback_pin = 0
        self._view.current_feedback_row += 1

    def _verarbeite_spielzustand(self, zustand: SpielZustand) -> None:
        if zustand == SpielZustand.GEWONNEN:
            self._on_gewonnen()
        elif zustand == SpielZustand.VERLOREN:
            self._on_verloren()

    def reset(self) -> None:
        self.current_guess = []
        self._warte_auf_feedback = False

    def board_wiederherstellen(self, rate_versuche: list) -> None:
        """Stellt das Board aus gespeicherten Rateversuchen wieder her."""
        for versuch in rate_versuche:
            ratecode_hex = Farbe.enum_to_hex_farben(versuch.rate_code.get_farbcode())
            self._view.add_guess_to_board(ratecode_hex)
            self._zeige_feedback(versuch.bewertung)