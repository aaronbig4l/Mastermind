from adapter.repository.SpielRepository import SpielRepository
from adapter.ui.SpielStartHandler import SpielStartHandler
from adapter.ui.SpielzugHandler import SpielzugHandler
from adapter.ui.TimerHandler import TimerHandler
from adapter.ui.UIView import UIView
from application.SpielConfig import SpielConfig
from application.services.SpielService import SpielService
from domain.spielbrett.Brett import Brett
from domain.spielbrett.Farbe import Farbe


class UIController:
    """Adapter: Reines Screen-Routing und Event-Binding.

    Zuständigkeiten:
    - Screen-Routing (welcher Bildschirm wird wann angezeigt)
    - UI-Events an die passenden Handler delegieren
    - Spielkonfiguration aus UI-Eingaben zusammenstellen

    Nicht zuständig für:
    - Spiellogik → SpielService
    - Spielerstellung → SpielStartHandler
    - Spielzug-Verarbeitung → SpielzugHandler
    - Timer-Verwaltung → TimerHandler
    """

    def __init__(self):
        self.view = UIView()

        # Application Layer
        self._service = SpielService(SpielRepository())

        # Handler (Adapter Layer)
        self._start_handler = SpielStartHandler(self._service)
        self._spielzug_handler = SpielzugHandler(
            view=self.view,
            service=self._service,
            on_gewonnen=self._zeige_win_screen,
            on_verloren=self._zeige_lose_screen,
            on_geschummelt=self._zeige_schummel_screen
        )
        self._timer = TimerHandler(self.view)

        # Spielkonfiguration (UI-seitig)
        self._anzahl_positionen: int = 5
        self._anzahl_farben: int = 8
        self._spielername: str = "Spieler"
        self._anzahl_versuche: int = 10
        self._zeitlimit: float = 0

        # Netzwerk
        self._ist_entfernt: bool = False
        self._ip: str | None = None
        self._port: int | None = None

        # UI-State
        self._geheimcode: list[str] = []
        self._is_multiplayer: bool = False

        self._aktuelle_rolle: str = "Rater"
        self._aktuelle_modus: str = "Standard"

    # --- Konfiguration ---

    def _get_config(self) -> SpielConfig:
        """Erstellt eine SpielConfig aus den aktuellen UI-Einstellungen."""
        return SpielConfig(
            anzahl_positionen=self._anzahl_positionen,
            anzahl_farben=self._anzahl_farben,
            anzahl_versuche=self._anzahl_versuche,
            spielername=self._spielername,
            ist_entfernt=self._ist_entfernt,
            ip=self._ip,
            port=self._port,
        )

    def _netzwerk_konfiguration(self, ip: str, port: int) -> None:
        """Setzt die Netzwerkkonfiguration für Remote-Spiele."""
        self._ip = ip
        self._port = port
        self._ist_entfernt = True

    # --- Screen-Routing: Hauptmenü ---

    def zeige_hauptmenue(self) -> None:
        """Zeigt das Hauptmenü an."""
        from adapter.repository.SpielRepository import SpielRepository
        hat_speicherstand = bool(SpielRepository().laden())
        self.view.render_hauptmenue(
            on_rater_click_callback=self._zeige_modus_auswahl_rater,
            on_codierer_click_callback=self._zeige_modus_auswahl_codierer,
            on_zuschauer_click_callback=self._zeige_modus_auswahl_zuschauer,
            on_spiel_forsetzen_click_callback=self._zeige_spiel_fortsetzen,
            on_toggle_mode_callback=self._toggle_game_mode,
            on_anleitung_click_callback=self._zeige_anleitung_screen,
            on_create_game_callback=self._zeige_join_game_screen_zuschauer,
            on_join_game_callback=self._zeige_join_game_screen_rater,
            is_multiplayer=self._is_multiplayer,
            hat_speicherstand=hat_speicherstand,
        )

    # --- Multiplayer Screens ---

    def _zeige_join_game_screen_rater(self) -> None:
        self.view.render_multiplayer_join_screen(
            on_back_click_callback=self.zeige_hauptmenue,
            on_join_click_callback=self._join_game_als_rater,
        )

    def _zeige_join_game_screen_zuschauer(self) -> None:
        self.view.render_multiplayer_join_screen(
            on_back_click_callback=self.zeige_hauptmenue,
            on_join_click_callback=self._join_game_als_zuschauer,
        )

    def _join_game_als_rater(self, name: str, ip: str, port: str, positionen: int, farben: int) -> None:
        self._spielername = name
        self._anzahl_positionen = positionen
        self._anzahl_farben = farben
        self._netzwerk_konfiguration(ip, int(port))
        self._zeige_modus_auswahl_rater()

    def _join_game_als_zuschauer(self, name: str, ip: str, port: str, positionen: int, farben: int) -> None:
        self._spielername = name
        self._anzahl_positionen = positionen
        self._anzahl_farben = farben
        self._netzwerk_konfiguration(ip, int(port))
        self._zeige_modus_auswahl_zuschauer()


    # --- Screen-Routing: Modusauswahl ---

    def _zeige_modus_auswahl_rater(self) -> None:
        """Zeigt die Modusauswahl für den Rater an."""
        self.view.render_modus_auswahl_rater(
            on_back_click_callback=self.zeige_hauptmenue,
            on_standard_modus_click_callback=self._starte_rater_standard,
            on_zeitlimit_modus_click_callback=self._zeige_zeitlimit_screen_rater,
            on_feedback_modus_click_callback=self._starte_rater_feedback,
        )

    def _zeige_modus_auswahl_codierer(self) -> None:
        """Zeigt die Modusauswahl für den Codierer an."""
        self.view.render_modus_auswahl_codierer(
            on_back_click_callback=self.zeige_hauptmenue,
            on_standard_modus_click_callback=self._starte_codierer_standard,
            on_zeitlimit_modus_click_callback=self._zeige_zeitlimit_screen_codierer,
            on_feedback_modus_click_callback=self._starte_codierer_feedback,
        )

    def _zeige_modus_auswahl_zuschauer(self) -> None:
        """Zeigt die Modusauswahl für den Zuschauer an."""
        self.view.render_modus_auswahl_zuschauer(
            on_back_click_callback=self.zeige_hauptmenue,
            on_standard_modus_click_callback=self._starte_zuschauer_standard,
            on_zeitlimit_modus_click_callback=self._zeige_zeitlimit_screen_zuschauer,
            on_feedback_modus_click_callback=self._starte_zuschauer_feedback,
        )

    # --- Screen-Routing: Zeitlimit ---

    def _zeige_zeitlimit_screen_rater(self) -> None:
        """Zeigt den Zeitlimit-Screen für Rater."""
        self.view.render_zeitlimit_screen(
            rolle_text="Rater",
            on_back_click_callback=self._zeige_modus_auswahl_rater,
            on_spielen_click_callback=self._starte_rater_zeitlimit,
        )

    def _zeige_zeitlimit_screen_codierer(self) -> None:
        """Zeigt den Zeitlimit-Screen für Codierer."""
        self.view.render_zeitlimit_screen(
            rolle_text="Codierer",
            on_back_click_callback=self._zeige_modus_auswahl_codierer,
            on_spielen_click_callback=self._starte_codierer_zeitlimit,
        )

    def _zeige_zeitlimit_screen_zuschauer(self) -> None:
        self.view.render_zeitlimit_screen(
            rolle_text="Zuschauer",
            on_back_click_callback=self._zeige_modus_auswahl_zuschauer,
            on_spielen_click_callback=self._starte_zuschauer_zeitlimit,
        )

    # --- Screen-Routing: Spielfeld ---

    def _zeige_spielfeld_rater(self, modus: str) -> None:
        """Zeigt das Spielfeld für den Rater-Modus."""
        self._spielzug_handler.reset()
        self.view.render_spielfeld_rater(
            modus=modus,
            on_back_zum_menu_click_callback=self._zeige_confirm_screen,
            on_color_click_callback=lambda c: self._spielzug_handler.farbe_gewaehlt(c, self._anzahl_positionen),
            on_confirm_click_callback=lambda: self._spielzug_handler.spielzug_bestaetigen(self._anzahl_positionen),
            on_delete_click_callback=self._spielzug_handler.letzte_farbe_loeschen,
            initial_time=self._timer.remaining_time if modus == "Zeitlimit" else None,
        )

    def _zeige_spielfeld_codierer(self, modus: str) -> None:
        """Zeigt das Spielfeld für den Codierer-Modus."""
        self.view.render_spielfeld_codierer(
            modus=modus,
            geheimcode=self._geheimcode,
            on_back_zum_menu_click_callback=self._zeige_confirm_screen,
            on_confirm_click_callback=self._bewertung_bestaetigen,
            initial_time=self._zeitlimit
        )

    def _zeige_spielfeld_zuschauer(self, modus):
        """Zeigt das Spielfeld für den Zuschauer-Modus."""
        self.view.render_spielfeld_zuschauer(
            modus=modus,
            geheimcode=self._service.get_geheimcode_hex(),
            on_back_zum_menu_click_callback=self._zeige_confirm_screen,
        )

    def _bewertung_bestaetigen(self) -> None:
        self._spielzug_handler.feedback_bestaetigen()

    def _zeige_geheimcode_setting_screen(self, modus: str) -> None:
        """Zeigt den Screen zur Geheimcode-Eingabe."""
        self.view.render_set_geheimcode_screen(
            modus=modus,
            on_back_click_callback=self._zeige_modus_auswahl_codierer,
            on_ok_click_callback=lambda code: self._geheimcode_bestaetigen(code, modus),
        )

    # --- Screen-Routing: Ergebnis ---

    def _zeige_win_screen(self) -> None:
        """Zeigt den Gewonnen-Screen."""
        self._timer.stop()
        self.view.render_result_screen(
            title="YOU WIN!",
            subtitle="Gut gemacht!\nDu hast den Code geknackt.",
            color="#2dbf13",
            geheimcode=self._service.get_geheimcode_hex(),
            on_back_click_callback=self.zeige_hauptmenue,
            on_restart_click_callback=self._restart,
        )

    def _zeige_lose_screen(self) -> None:
        """Zeigt den Verloren-Screen."""
        self._timer.stop()
        self.view.render_result_screen(
            title="YOU LOSE!",
            subtitle="Verloren!\nWillst du nochmal spielen?",
            color="#b91c1c",
            geheimcode=self._service.get_geheimcode_hex(),
            on_back_click_callback=self.zeige_hauptmenue,
            on_restart_click_callback=self._restart,
        )

    def _zeige_schummel_screen(self) -> None:
        """Zeigt den Geschummelt-Screen."""
        self._timer.stop()
        self.view.render_result_screen(
            title="BUSTED!",
            subtitle="Du hast geschummelt!\nWillst du nochmal spielen?",
            color="#b91c1c",
            geheimcode=self._service.get_geheimcode_hex(),
            on_back_click_callback=self.zeige_hauptmenue,
            on_restart_click_callback=self._restart,
        )

    def _zeige_confirm_screen(self) -> None:
        """Zeigt den Bestätigungsdialog zum Spiel verlassen."""
        self.view.render_confirm_screen(
            on_nein_click_callback=lambda: None,
            on_ja_click_callback=self.zeige_hauptmenue,
            on_speichern_click_callback=self._speichern_und_zurueck,
        )

    def _speichern_und_zurueck(self) -> None:
        from adapter.repository.SpielRepository import SpielRepository
        if not self._service.hat_aktives_spiel():
            self.zeige_hauptmenue()
            return

        repository = SpielRepository()
        repository.speichern(
            brett=self._service.spiel.brett,
            rolle=self._aktuelle_rolle,
            modus=self._aktuelle_modus,
            zeitlimit=int(self._zeitlimit) if self._zeitlimit > 0 else None,
        )
        print(f"💾 Spielstand gespeichert: {self._aktuelle_rolle} / {self._aktuelle_modus}")
        self.zeige_hauptmenue()

    def _zeige_spiel_fortsetzen(self) -> None:
        from adapter.repository.SpielRepository import SpielRepository
        from application.factories.RaterFactory import RaterFactory
        from application.factories.CodiererFactory import CodiererFactory

        repository = SpielRepository()
        daten = repository.laden()

        if not daten:
            print("⚠️ Kein Spielstand gefunden.")
            return

        brett: Brett = daten["brett"]
        rolle: str = daten["rolle"]
        modus: str = daten["modus"]
        einstellungen: dict = daten["einstellungen"]
        zeitlimit = einstellungen.get("zeitlimit_sekunden", 0)

        spielmodus = SpielStartHandler.SPIELMODI[modus](zeitlimit)

        config = SpielConfig(
            anzahl_positionen=brett.anzahl_positionen,
            anzahl_farben=brett.anzahl_farben,
            anzahl_versuche=brett.anzahl_versuche,
            spielername=self._spielername,
            ist_entfernt=False,
            ip=None,
            port=None,
        )

        if rolle == "Rater":
            rater = RaterFactory.erstellen(config, ist_mensch=True)
            codierer = CodiererFactory.erstellen(config, ist_mensch=False)
        elif rolle == "Codierer":
            rater = RaterFactory.erstellen(config, ist_mensch=False)
            codierer = CodiererFactory.erstellen(
                config, ist_mensch=True, geheimcode=brett.geheimcode
            )
        else:
            print("⚠️ Zuschauer-Fortsetzen nicht unterstützt.")
            return

        self._cleanup()
        self._service.spiel_laden_und_fortsetzen(spielmodus, rater, codierer, brett)

        if zeitlimit > 0:
            self._zeitlimit = zeitlimit

        if rolle == "Rater":
            self._zeige_spielfeld_rater(modus)
            self._spielzug_handler.board_wiederherstellen(brett.rate_versuche)
            if zeitlimit > 0:
                self._timer.starten(int(zeitlimit), on_abgelaufen=self._zeige_lose_screen)

        elif rolle == "Codierer":
            self._geheimcode = Farbe.enum_to_hex_farben(brett.geheimcode.get_farbcode())
            self._zeige_spielfeld_codierer(modus)
            self._spielzug_handler.board_wiederherstellen(brett.rate_versuche)
            self._spielzug_handler.ki_spielzug_schleife()
            if zeitlimit > 0:
                self._timer.starten(int(zeitlimit), on_abgelaufen=self._zeige_lose_screen)

    # --- Anleitung Screen ---

    def _zeige_anleitung_screen(self) -> None:
        self.view.render_anleitung_screen(
            on_back_click_callback=self.zeige_hauptmenue
        )

    # --- Spielstart (delegiert an Handler) ---

    def _starte_rater_standard(self) -> None:
        """Startet ein Standardspiel als Rater."""
        self._aktuelle_rolle = "Rater"
        self._aktuelle_modus = "Standard"
        self._cleanup()
        self._start_handler.starte_rater("Standard", self._get_config())
        self._zeige_spielfeld_rater("Standard")

    def _starte_rater_feedback(self) -> None:
        """Startet ein Feedbackspiel als Rater."""
        self._aktuelle_rolle = "Rater"
        self._aktuelle_modus = "Feedback"
        self._cleanup()
        self._start_handler.starte_rater("Feedback", self._get_config())
        self._zeige_spielfeld_rater("Feedback")

    def _starte_rater_zeitlimit(self, zeitlimit: float) -> None:
        """Startet ein Zeitlimitspiel als Rater."""
        self._aktuelle_rolle = "Rater"
        self._aktuelle_modus = "Zeitlimit"
        self._cleanup()
        self._zeitlimit = zeitlimit
        self._start_handler.starte_rater("Zeitlimit", self._get_config(), zeitlimit)
        self._zeige_spielfeld_rater("Zeitlimit")
        self._timer.starten(int(zeitlimit), on_abgelaufen=self._zeige_lose_screen)

    def _starte_codierer_standard(self) -> None:
        """Öffnet den Geheimcode-Screen für Standardspiel als Codierer."""
        self._aktuelle_rolle = "Codierer"
        self._aktuelle_modus = "Standard"
        self._cleanup()
        self._zeige_geheimcode_setting_screen(modus="Standard")

    def _starte_codierer_feedback(self) -> None:
        """Öffnet den Geheimcode-Screen für Feedbackspiel als Codierer."""
        self._aktuelle_rolle = "Codierer"
        self._aktuelle_modus = "Feedback"
        self._cleanup()
        self._zeige_geheimcode_setting_screen(modus="Feedback")

    def _starte_codierer_zeitlimit(self, zeitlimit: float) -> None:
        """Öffnet den Geheimcode-Screen für Zeitlimitspiel als Codierer."""
        self._aktuelle_rolle = "Codierer"
        self._aktuelle_modus = "Zeitlimit"
        self._cleanup()
        self._zeitlimit = zeitlimit
        self._zeige_geheimcode_setting_screen(modus="Zeitlimit")

    def _starte_zuschauer_standard(self):
        self._cleanup()
        self._start_handler.starte_zuschauer("Standard", self._get_config())
        self._zeige_spielfeld_zuschauer("Standard")
        self._spielzug_handler.zuschauer_spielzug_schleife()

    def _starte_zuschauer_feedback(self):
        self._cleanup()
        self._start_handler.starte_zuschauer("Feedback", self._get_config())
        self._zeige_spielfeld_zuschauer("Feedback")
        self._spielzug_handler.zuschauer_spielzug_schleife()

    def _starte_zuschauer_zeitlimit(self, zeitlimit: float):
        self._cleanup()
        self._zeitlimit = zeitlimit
        self._start_handler.starte_zuschauer("Zeitlimit", self._get_config(), zeitlimit)
        self._zeige_spielfeld_zuschauer("Zeitlimit")
        self._timer.starten(int(zeitlimit), on_abgelaufen=self._zeige_lose_screen)
        self._spielzug_handler.zuschauer_spielzug_schleife()

    def _geheimcode_bestaetigen(self, code: list[str], modus: str) -> None:
        """Verarbeitet den gewählten Geheimcode und startet das Spiel."""
        self._geheimcode = code.copy()
        self._start_handler.starte_codierer(modus, self._get_config(), self._geheimcode, self._zeitlimit,
                                            self._spielzug_handler.on_ratecode_erhalten, )
        self._zeige_spielfeld_codierer(modus)
        self._spielzug_handler.ki_spielzug_schleife()

    # --- Multiplayer Events ---

    def _toggle_game_mode(self) -> None:
        """Wechselt zwischen Singleplayer und Multiplayer."""
        self._is_multiplayer = not self._is_multiplayer
        self._ist_entfernt = self._is_multiplayer
        self.zeige_hauptmenue()

    # --- Cleanup ---

    def _cleanup(self) -> None:
        """Räumt den State für ein neues Spiel auf."""
        self._timer.reset()
        self._service.spiel_abbrechen()
        self._spielzug_handler.reset()
        self._geheimcode = []
        self._zeitlimit = 0

    def _restart(self) -> None:
        """Startet über das Hauptmenü neu."""
        self._cleanup()
        self.zeige_hauptmenue()

    # --- App starten ---

    def starten(self) -> None:
        """Startet die Applikation."""
        self.zeige_hauptmenue()
        self.view.root.mainloop()
