import threading
from typing import Callable

from adapter.ui.UIView import UIView
from application.services.SpielService import SpielService
from domain.SpielZustand import SpielZustand
from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Farbe import Farbe


class SpielzugHandler:
    """Verarbeitet Spielzüge für alle drei Modi.

    Rater-Modus: Mensch wählt Farben, bestätigt Spielzug.
    Codierer-Modus: KI rät, Mensch setzt Bewertungs-Pins.
    Zuschauer-Modus: Automatische KI-vs-KI-Schleife.
    """

    def __init__(
        self,
        view: UIView,
        service: SpielService,
        on_gewonnen: Callable,
        on_verloren: Callable,
        on_geschummelt: Callable,
        on_zug_erfolgreich: Callable,
        on_feedback_abgegeben: Callable | None = None,
    ):
        """Initialisiert den Handler mit UI-Komponenten und Callbacks.

        Args:
            view: Die Benutzeroberfläche zur Darstellung des Spiels.
            service: Der Service zur Steuerung der Kern-Spiellogik.
            on_gewonnen: Callback bei Spielgewinn.
            on_verloren: Callback bei Spielverlust.
            on_geschummelt: Callback falls ein Spieler/eine KI schummelt.
            on_zug_erfolgreich: Callback nach einem erfolgreich ausgeführten Zug.
            on_feedback_abgegeben: Optionaler Callback nach abgegebenem Feedback.
        """
        self._aktiv: bool = False
        self._after_id = None
        self._view = view
        self._service = service
        self._on_gewonnen = on_gewonnen
        self._on_verloren = on_verloren
        self._on_geschummelt = on_geschummelt
        self._on_zug_erfolgreich = on_zug_erfolgreich
        self._on_feedback_abgegeben = on_feedback_abgegeben
        self.current_guess: list[str] = []
        self._warte_auf_feedback: bool = False
        self._ist_verzoegert: bool = False
        self._verzoegerung_rundenzahl: int = 0
        self._anzahl_bestaetigter_schwarz: int = 0
        self._weisse_in_vorheriger: int = 0
        self._feedback_phase: str = "WEISS"
        self._zugverzoegerung_ms = 1500

    # --- Modus ---

    def modus_setzen(self, ist_verzoegert: bool) -> None:
        """Setzt fest ob das Spiel im verzögerten Feedback-Modus läuft.

        Args:
            ist_verzoegert: True, wenn verzögertes Feedback aktiv ist.

        """
        self._ist_verzoegert = ist_verzoegert
        self._verzoegerung_rundenzahl = 0
        self._feedback_phase = "WEISS"
        self._anzahl_bestaetigter_schwarz = 0

    # --- Mensch-Spielzug (Rater-Modus) ---

    def farbe_gewaehlt(self, color: str, anzahl_positionen: int) -> None:
        """Verarbeitet die Farbauswahl des menschlichen Raters.

        Args:
            color: Der Hex-Wert der gewählten Farbe.
            anzahl_positionen: Die maximale Code-Laenge auf dem Brett.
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
            anzahl_positionen: Die maximale Code-Länge auf dem Brett.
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

    def letzte_farbe_loeschen(self) -> None:
        """Entfernt die letzte gewählte Farbe."""
        if not self.current_guess:
            return
        self.current_guess.pop()
        canvas, circle = self._view.active_slots[len(self.current_guess)]
        canvas.itemconfig(circle, fill="#cbd5e1")
        self._view.set_confirm_button_enabled(False)

    # --- KI-Rater (Codierer-Modus) ---

    def ki_spielzug_schleife_starten(self) -> None:
        """Startet die KI-Schleife (expliziter Einstiegspunkt)."""
        self._aktiv = True
        self._ki_spielzug_schleife()

    def _ki_spielzug_schleife(self) -> None:
        """Interner Schleifendurchlauf – setzt _aktiv NICHT."""
        if not self._service.hat_aktives_spiel():
            return
        if self._service.spiel.spielzustand != SpielZustand.IMSPIEL:
            self._verarbeite_spielzustand(self._service.spiel.spielzustand)
            return

        self._warte_auf_feedback = False
        self._view.set_feedback_eingabe_aktiv(False)

        def _zug_in_thread():
            zustand = self._service.spielzug()
            self._view.root.after(0, lambda: self._nach_ki_spielzug(zustand))

        threading.Thread(target=_zug_in_thread, daemon=True).start()

    def on_ratecode_erhalten(self, rat) -> None:
        """Callback-Event: KI hat einen Ratecode berechnet.

        Args:
            rat: Der berechnete Ratecode der KI.
        """
        ratecode_hex = Farbe.enum_to_hex_farben(rat.get_farbcode())
        self._view.root.after(0, lambda: self._zeige_ratecode(ratecode_hex))

    def _zeige_ratecode(self, ratecode_hex: list[str]) -> None:
        """Zeigt den Ratecode auf dem Board an und gibt Feedback-Eingabe frei

        Args:
            ratecode_hex: Der anzuzeigende Code als Liste von Hex-Strings.
        """
        if not self._aktiv:
            return
        self._view.add_guess_to_board(ratecode_hex)
        self._aktuelle_feedback_row = self._view.current_feedback_row
        self._warte_auf_feedback = True

        if self._ist_verzoegert and self._verzoegerung_rundenzahl > 0:
            self._feedback_phase = "SCHWARZ"
            self._anzahl_bestaetigter_schwarz = 0
            vorherige_row = self._aktuelle_feedback_row - 1
            self._weisse_in_vorheriger = (
                len(self._view.get_feedback_farben(vorherige_row))
                if vorherige_row >= 0
                else 0
            )
            self._view.set_feedback_eingabe_aktiv(True, nur_schwarz=True)  # beide aktiv
            self._view.set_feedback_phase_hinweis(
                f"2/2 — SCHWARZ DER VORHERIGEN\nRUNDE ({self._verzoegerung_rundenzahl}) BESTÄTIGEN"
            )
        else:
            self._feedback_phase = "WEISS"
            if self._ist_verzoegert:
                self._view.set_feedback_eingabe_aktiv(
                    True, nur_weiss=True
                )  # SCHWARZ mit X
                self._view.set_feedback_phase_hinweis(
                    f"1/{'1' if self._verzoegerung_rundenzahl == 0 else '2'} — WEISS DER JETZIGEN\n"
                    f"RUNDE ({self._verzoegerung_rundenzahl + 1}) SETZEN"
                )
            else:
                self._view.set_feedback_phase_hinweis("")

        if self._on_feedback_abgegeben:
            self._view.root.after(0, self._on_feedback_abgegeben)

    def _nach_ki_spielzug(self, zustand: SpielZustand) -> None:
        """Verarbeitet das Ergebnis nach einem KI-Spielzugs.

        Args:
            zustand: Der aktuelle Zustand des Spiels nach dem Zug.
        """
        if not self._aktiv:
            return
        self._warte_auf_feedback = False

        if zustand == SpielZustand.IMSPIEL:
            self._ki_spielzug_schleife()
        else:
            self._verarbeite_spielzustand(zustand)

    def on_feedback_pin_klick(self, color: str) -> None:
        if not self._warte_auf_feedback:
            return

        if self._ist_verzoegert and self._feedback_phase == "SCHWARZ":
            if color != "#000000":
                return
            vorherige_row = self._aktuelle_feedback_row - 1
            if vorherige_row < 0:
                return
            _weisse_in_vorheriger = len(self._view.get_feedback_farben(vorherige_row))
            maximal_moeglich = self._weisse_in_vorheriger
            if self._anzahl_bestaetigter_schwarz >= maximal_moeglich:
                return
            self._anzahl_bestaetigter_schwarz += 1
            self._view.feedback_pin_an_index_setzen(
                vorherige_row,
                self._anzahl_bestaetigter_schwarz - 1,  # Index 0, 1, 2...
                "#000000",
            )
            return

        self._view.add_feedback_pin(color)

    def feedback_bestaetigen(self) -> None:
        """Bestaetigt die eingegebene Bewertung und leitet sie an den Service weiter."""
        if not self._warte_auf_feedback:
            return

        if self._ist_verzoegert and self._feedback_phase == "SCHWARZ":
            self._feedback_phase = "WEISS"
            self._view.set_feedback_eingabe_aktiv(
                True, nur_weiss=True
            )  # ← SCHWARZ mit X
            self._view.set_feedback_phase_hinweis(
                f"2/2 — WEISS DER JETZIGEN\nRUNDE ({self._verzoegerung_rundenzahl + 1}) SETZEN"
            )
            return

        self._warte_auf_feedback = False
        self._view.set_feedback_eingabe_aktiv(False)
        self._view.set_feedback_phase_hinweis("")

        hex_farben = self._view.get_feedback_farben(self._aktuelle_feedback_row)
        farben = Farbe.hex_to_enum_farben(hex_farben)

        schwarze_farben = [Farbe.SCHWARZ] * self._anzahl_bestaetigter_schwarz
        bewertung = Bewertung(schwarze_farben + farben)

        self._view.feedback_zuruecksetzen()
        if self._ist_verzoegert:
            self._verzoegerung_rundenzahl += 1

        if self._on_zug_erfolgreich:
            self._view.root.after(0, self._on_zug_erfolgreich)
        self._service.feedback_setzen(bewertung)

    def letzten_feedback_pin_loeschen(self) -> None:
        if not self._warte_auf_feedback:
            return
        print(
            f"letzten_feedback_pin_loeschen: phase={self._feedback_phase}, anzahl_schwarz={self._anzahl_bestaetigter_schwarz}, current_feedback_pin={self._view.current_feedback_pin}"
        )

        if self._ist_verzoegert and self._feedback_phase == "SCHWARZ":
            if self._anzahl_bestaetigter_schwarz <= 0:
                return
            vorherige_row = self._aktuelle_feedback_row - 1
            if vorherige_row < 0:
                return
            weisse_in_vorheriger = (
                len(self._view.get_feedback_farben(vorherige_row))
                - self._anzahl_bestaetigter_schwarz
            )
            self._view.feedback_pin_an_index_setzen(
                vorherige_row,
                self._anzahl_bestaetigter_schwarz - 1,  # letzten schwarzen löschen
                "#cbd5e1"
                if self._anzahl_bestaetigter_schwarz > self._weisse_in_vorheriger
                else "#ffffff",  # war vorher weiß
            )
            self._anzahl_bestaetigter_schwarz -= 1
            return

        # Standard: letzten Pin aus aktueller Reihe löschen
        self._view.remove_last_feedback_pin(self._aktuelle_feedback_row)

    # --- Zuschauer-Modus (KI vs KI, automatisch) ---

    def zuschauer_spielzug_schleife_starten(self) -> None:
        """Startet die Zuschauer-Schleife (expliziter Einstiegspunkt)."""
        self._aktiv = True
        self._zuschauer_spielzug_schleife()

    def _zuschauer_spielzug_schleife(self) -> None:
        """Automatische Spielzug-Schleife für Zuschauer-Modus."""
        if not self._aktiv:
            return
        if not self._service.hat_aktives_spiel():
            return
        if self._service.spiel.spielzustand != SpielZustand.IMSPIEL:
            self._verarbeite_spielzustand(self._service.spiel.spielzustand)
            return

        def _zug_in_thread():
            zustand = self._service.spielzug()
            letzter = self._service.get_letzter_versuch()
            if letzter is not None:
                ratecode_hex = Farbe.enum_to_hex_farben(
                    letzter.rate_code.get_farbcode()
                )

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
                        self._after_id = self._view.root.after(
                            self._zugverzoegerung_ms, self._zuschauer_spielzug_schleife
                        )
                    else:
                        self._after_id = self._view.root.after(
                            self._zugverzoegerung_ms,
                            lambda: self._verarbeite_spielzustand(z),
                        )

                self._view.root.after(0, _zeige_und_weiter)
            else:
                self._view.root.after(0, lambda: self._verarbeite_spielzustand(zustand))

        threading.Thread(target=_zug_in_thread, daemon=True).start()

    # --- Hilfsmethoden ---

    def _zeige_feedback(self, bewertung) -> None:
        """Visualisiert die übergebene Bewertung auf dem Spielbrett.

        Args:
            bewertung: Die anzuzeigende Bewertung.
        """
        if self._ist_verzoegert:
            # Vorherige Reihe mit schwarzen Pins aktualisieren
            versuche = self._service.spiel.brett.rate_versuche
            if len(versuche) >= 2:
                vorheriger_versuch = versuche[-2]
                schwarze = vorheriger_versuch.bewertung.anzahl_schwarz
                if schwarze > 0:
                    vorherige_row = self._view.current_feedback_row - 1
                    if vorherige_row >= 0:
                        self._view.feedback_pins_aktualisieren(
                            vorherige_row,
                            ["#000000"] * schwarze,
                        )

            # Aktuelle Reihe: weiße Pins
            for _ in range(bewertung.anzahl_weiss):
                self._view.add_feedback_pin("#ffffff")
        else:
            hex_farben = Farbe.enum_to_hex_farben(bewertung.farbcode)
            for farbe in hex_farben:
                self._view.add_feedback_pin(farbe)

        self._view.feedback_zuruecksetzen()

    def _verarbeite_spielzustand(self, zustand: SpielZustand) -> None:
        """Löst basierend auf dem geänderten Zustand die passenden Callbacks aus.

        Args:
            zustand: Der aktuelle Status des Spiels.
        """
        if zustand == SpielZustand.GEWONNEN:
            self._on_gewonnen()
        elif zustand == SpielZustand.VERLOREN:
            self._on_verloren()
        elif zustand == SpielZustand.GESCHUMMELT:
            self._on_geschummelt()

    def board_wiederherstellen(self, rate_versuche: list) -> None:
        """Stellt das Board anhand einer Liste vergangener Versuche wieder her.

        Args:
            rate_versuche: Eine Liste von gespeicherten Rateversuchen.
        """
        for versuch in rate_versuche:
            ratecode_hex = Farbe.enum_to_hex_farben(versuch.rate_code.get_farbcode())
            self._view.add_guess_to_board(ratecode_hex)
            self._zeige_feedback(versuch.bewertung)

    def reset(self) -> None:
        """Setzt sämtliche internen States und Loops des Handlers komplett zurück."""
        self.current_guess = []
        self._warte_auf_feedback = False
        self._aktiv = False
        self._ist_verzoegert = False
        self._verzoegerung_rundenzahl = 0
        self._feedback_phase = "WEISS"
        self._anzahl_bestaetigter_schwarz = 0
        self._weisse_in_vorheriger = 0
        if self._after_id is not None:
            self._view.root.after_cancel(self._after_id)
            self._after_id = None

    def pausieren(self) -> None:
        """Pausiert die KI-Schleife ohne State zu löschen."""
        self._aktiv = False
        if self._after_id is not None:
            self._view.root.after_cancel(self._after_id)
            self._after_id = None

    def zugverzoegerung_setzen(self, sekunden: float) -> None:
        """Setzt die Zugverzoegerung.

        Args:
            sekunden: Die Verzoegerungszeit in Sekunden.
        """
        self._zugverzoegerung_ms = int(sekunden * 1000)
