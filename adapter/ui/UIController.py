from adapter.repository.SpielRepository import SpielRepository
from adapter.ui.SpielStartHandler import SpielStartHandler
from adapter.ui.SpielzugHandler import SpielzugHandler
from adapter.ui.TimerHandler import TimerHandler
from adapter.ui.UIView import UIView
from application.SpielConfig import SpielConfig
from application.services.SpielService import SpielService
from domain.spielbrett.Farbe import Farbe


class UIController:
    """Adapter: Reines Screen-Routing und Event-Binding."""

    def __init__(self):
        """Initialisiert die UIView des Spiels"""
        self.view = UIView()

        # Application Layer
        self._service = SpielService(SpielRepository())

        # Handler (Adapter Layer)
        self._start_handler = SpielStartHandler(self._service)
        self._timer = TimerHandler(self.view)
        self._spielzug_handler = SpielzugHandler(
            view=self.view,
            service=self._service,
            on_gewonnen=self._zeige_win_screen,
            on_verloren=self._zeige_lose_screen,
            on_geschummelt=self._zeige_schummel_screen,
            on_zug_erfolgreich=self._handle_timer_reset,
            on_feedback_abgegeben=self._timer_reset_und_stop,
        )

        # Spielkonfiguration (UI-seitig)
        self._anzahl_positionen: int = 5
        self._anzahl_farben: int = 8
        self._spielername: str = "Spieler"
        self._anzahl_versuche: int = 10
        self._zeitlimit: float = 0
        self._zugverzoegerung = 1.5

        # Netzwerk
        self._ist_entfernt: bool = False
        self._ip: str | None = None
        self._port: int | None = None

        # UI-State
        self._geheimcode: list[str] = []
        self._is_multiplayer: bool = False
        self._aktuelle_rolle: str = "Rater"
        self._aktuelle_modus: str = "Standard"

        # Anleitung
        self._anleitung_page = 0

    # --- Konfiguration ---

    def _get_config(self) -> SpielConfig:
        """Erstellt eine SpielConfig aus den aktuellen UI-Einstellungen.

        Returns:
            Die Spielconfiguration
        """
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
        """Setzt die Netzwerkkonfiguration für Remote-Spiele.

        Args:
            ip: IP zum verbinden
            port: Dazugehoerigen Port

        """
        self._ip = ip
        self._port = port
        self._ist_entfernt = True

    # --- Screen-Routing: Hauptmenü ---

    def zeige_hauptmenue(self) -> None:
        """Zeigt das Hauptmenü an."""
        print(
            f"Spielzustand beim Hauptmenü: {self._service.spiel.spielzustand if self._service.hat_aktives_spiel() else 'kein Spiel'}"
        )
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

    def _join_game_als_rater(
        self, name: str, ip: str, port: str, positionen: int, farben: int
    ) -> None:
        """Betretet ein Spiel als Rater

        Args:
            name: der Name des Spielers
            ip: IP zum verbinden
            port: Port zum verbinden
            positionen: Wie viele positionen die Bewertungen und Ratcodes gibt
            farben: Wie viele Farben es gibt

        """
        self._spielername = name
        self._anzahl_positionen = positionen
        self._anzahl_farben = farben
        self._netzwerk_konfiguration(ip, int(port))
        self._zeige_modus_auswahl_rater()

    def _join_game_als_zuschauer(
        self, name: str, ip: str, port: str, positionen: int, farben: int
    ) -> None:
        """Betretet ein Spiel als Zuschauer

        Args:
            name: der Name des Spielers
            ip: IP zum verbinden
            port: Port zum verbinden
            positionen: Wie viele positionen die Bewertungen und Ratcodes gibt
            farben: Wie viele Farben es gibt
        """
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
            on_standard_modus_click_callback=lambda: (
                self._zeige_verzoegerung_screen_zuschauer("Standard")
            ),
            on_zeitlimit_modus_click_callback=self._zeige_zeitlimit_screen_zuschauer,
            on_feedback_modus_click_callback=lambda: (
                self._zeige_verzoegerung_screen_zuschauer("Feedback")
            ),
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
        """Zeigt den Zeitlimit-Screen für Zuschauer."""
        self.view.render_zeitlimit_screen(
            rolle_text="Zuschauer",
            on_back_click_callback=self._zeige_modus_auswahl_zuschauer,
            on_spielen_click_callback=self._zeitlimit_gewaehlt_zuschauer,
        )

    def _zeitlimit_gewaehlt_zuschauer(self, zeitlimit: float) -> None:
        """Speichert das gewählte Zeitlimit und fragt danach die Zugverzögerung ab.

        Args:
            zeitlimit: Das Zeitlimit in float
        """
        self._zeitlimit = zeitlimit
        self._zeige_verzoegerung_screen_zuschauer("Zeitlimit")

    # --- Screen-Routing: Spielfeld ---

    def _zeige_spielfeld_rater(self, modus: str) -> None:
        """Zeigt das Spielfeld für die Rater Rolle.

        Args:
            modus: Der ausgewaehlte Modus
        """
        print(
            f"Geheimcode: {Farbe.hex_to_enum_farben(self._service.get_geheimcode_hex())}"
        )  # ← hier
        self._spielzug_handler.reset()
        self.view.render_spielfeld_rater(
            modus=modus,
            on_back_zum_menu_click_callback=self._zeige_confirm_screen,
            on_color_click_callback=lambda c: self._spielzug_handler.farbe_gewaehlt(
                c, self._anzahl_positionen
            ),
            on_confirm_click_callback=lambda: (
                self._spielzug_handler.spielzug_bestaetigen(self._anzahl_positionen)
            ),
            on_delete_click_callback=self._spielzug_handler.letzte_farbe_loeschen,
            initial_time=self._zeitlimit if modus == "Zeitlimit" else None,
        )

    def _zeige_spielfeld_codierer(self, modus: str) -> None:
        """Zeigt das Spielfeld für die Codierer Rolle.

        Args:
            modus: Der ausgewaehlte Modus
        """
        self.view.render_spielfeld_codierer(
            modus=modus,
            geheimcode=self._geheimcode,
            on_back_zum_menu_click_callback=self._zeige_confirm_screen,
            on_confirm_click_callback=self._bewertung_bestaetigen,
            on_delete_click_callback=self._spielzug_handler.letzten_feedback_pin_loeschen,
            on_black_click=lambda: self._spielzug_handler.on_feedback_pin_klick(
                "#000000"
            ),
            on_white_click=lambda: self._spielzug_handler.on_feedback_pin_klick(
                "#ffffff"
            ),
            initial_time=self._zeitlimit if modus == "Zeitlimit" else None,
        )
        if self.view.btn_feedback_confirm:
            self.view.btn_feedback_confirm.config(state="normal")

    def _zeige_spielfeld_zuschauer(self, modus: str) -> None:
        """Zeigt das Spielfeld für die Zuschauer Rolle.

        Args:
            modus: Der ausgewaehlte Modus
        """
        self.view.render_spielfeld_zuschauer(
            modus=modus,
            geheimcode=self._service.get_geheimcode_hex(),
            on_back_zum_menu_click_callback=self._zeige_confirm_screen,
            initial_time=self._zeitlimit if modus == "Zeitlimit" else None,
        )

    def _bewertung_bestaetigen(self) -> None:
        """Leitet Bewertungsbestätigung an Handler weiter."""
        self._spielzug_handler.feedback_bestaetigen()
        if self.view.btn_feedback_confirm:
            self.view.btn_feedback_confirm.config(state="normal")

    def _zeige_geheimcode_setting_screen(self, modus: str) -> None:
        """Zeigt den Screen zur Geheimcode-Eingabe.

        Args:
            modus: Der ausgewaehlte Modus
        """
        self.view.render_set_geheimcode_screen(
            modus=modus,
            on_back_click_callback=self._zeige_modus_auswahl_codierer,
            on_ok_click_callback=lambda code: self._geheimcode_bestaetigen(code, modus),
        )

    # --- Screen-Routing: Ergebnis ---

    def _spiel_beenden(self) -> list[str] | None:
        """Stoppt Timer und Handler, gibt Geheimcode zurück, bricht Spiel ab.

        Returns:
            None, wenn es kein aktives Spiel gibt ansonsten Geheimcode in form einer Liste mit farbcodes
        """
        if not self._service.hat_aktives_spiel():
            return None
        self._timer.stop()
        self._spielzug_handler.reset()
        geheimcode = self._service.get_geheimcode_hex()
        self._service.spiel_abbrechen()
        return geheimcode

    def _zeige_win_screen(self) -> None:
        """Zeigt den Gewonnen-Screen."""
        geheimcode = self._spiel_beenden()
        if geheimcode is None:
            return

        if self._aktuelle_rolle == "Zuschauer":
            title, subtitle, color = (
                "SPIEL BEENDET",
                "Der Rater (KI)\nhat den Code geknackt!",
                "#3b82f6",
            )
        elif self._aktuelle_rolle == "Codierer":
            title, subtitle, color = (
                "YOU LOSE!",
                "Die KI hat\ndeinen Code geknackt!\nVersuch es nochmal.",
                "#b91c1c",
            )
        else:
            title, subtitle, color = (
                "YOU WIN!",
                "Gut gemacht!\nDu hast den Code geknackt.",
                "#2dbf13",
            )

        self.view.render_result_screen(
            title=title,
            subtitle=subtitle,
            color=color,
            geheimcode=geheimcode,
            on_back_click_callback=self.zeige_hauptmenue,
            on_restart_click_callback=self._restart,
        )

    def _zeige_lose_screen(self) -> None:
        """Zeigt den Verloren-Screen."""
        geheimcode = self._spiel_beenden()
        if geheimcode is None:
            return

        if self._aktuelle_rolle == "Zuschauer":
            title, subtitle, color = (
                "SPIEL BEENDET",
                "Der Codierer (KI)\nhat gewonnen!\nDer Rater hat\nes nicht geschafft.",
                "#3b82f6",
            )
        elif self._aktuelle_rolle == "Codierer":
            title, subtitle, color = (
                "YOU WIN!",
                "Großartig!\nDie KI konnte deinen\nCode nicht knacken.",
                "#2dbf13",
            )
        else:
            title, subtitle, color = (
                "YOU LOSE!",
                "Verloren!\nWillst du nochmal spielen?",
                "#b91c1c",
            )

        self.view.render_result_screen(
            title=title,
            subtitle=subtitle,
            color=color,
            geheimcode=geheimcode,
            on_back_click_callback=self.zeige_hauptmenue,
            on_restart_click_callback=self._restart,
        )

    def _zeige_schummel_screen(self) -> None:
        """Zeigt den Geschummelt-Screen."""
        geheimcode = self._spiel_beenden()
        if geheimcode is None:
            return
        self.view.render_result_screen(
            title="BUSTED!",
            subtitle="Du hast geschummelt!\nWillst du nochmal spielen?",
            color="#f97316",
            geheimcode=geheimcode,
            on_back_click_callback=self.zeige_hauptmenue,
            on_restart_click_callback=self._restart,
        )

    def _zeige_confirm_screen(self) -> None:
        self.view.render_confirm_screen(
            on_nein_click_callback=lambda: None,
            on_ja_click_callback=self._nicht_speichern_und_zurueck,
            on_speichern_click_callback=self._speichern_und_zurueck,
        )

    def _nicht_speichern_und_zurueck(self) -> None:
        """Bricht das laufende Spiel ohne Speichern ab."""
        self._cleanup()
        self.zeige_hauptmenue()

    def _speichern_und_zurueck(self) -> None:
        """Speichert das laufende Spiel und kehrt zum Hauptmenü zurück."""
        self._service.spiel_speichern(
            rolle=self._aktuelle_rolle,
            modus=self._aktuelle_modus,
            zeitlimit=self._zeitlimit,
        )
        self._cleanup()
        self.zeige_hauptmenue()

    def _zeige_spiel_fortsetzen(self) -> None:
        """Lädt ein gespeichertes Spiel und zeigt das passende Spielfeld."""
        self._cleanup()
        daten = self._service.spiel_fortsetzen()
        if daten is None:
            return

        rolle = daten["rolle"]
        modus = daten["modus"]
        zeitlimit = daten["zeitlimit"]
        brett = daten["brett"]

        self._aktuelle_rolle = rolle
        self._aktuelle_modus = modus
        if zeitlimit > 0:
            self._zeitlimit = zeitlimit

        if rolle == "Rater":
            self._fortsetzen_als_rater(modus, brett, zeitlimit)
        elif rolle == "Codierer":
            self._fortsetzen_als_codierer(modus, brett, zeitlimit)
        elif rolle == "Zuschauer":
            self._fortsetzen_als_zuschauer(modus, brett, zeitlimit)

    def _fortsetzen_als_rater(self, modus: str, brett, zeitlimit: float) -> None:
        """Stellt Rater-Spielfeld wieder her.

        Args:
            modus: Der Modus in dem fortgesetzt wird
            brett: Das Brett mit dem fortgesetzt wird
            zeitlimit: Das Zeitlimit
        """
        self._zeige_spielfeld_rater(modus)
        self._spielzug_handler.board_wiederherstellen(brett.rate_versuche)
        if zeitlimit > 0:
            self._timer.starten(zeitlimit, on_abgelaufen=self._zeige_lose_screen)

    def _fortsetzen_als_codierer(self, modus: str, brett, zeitlimit: float) -> None:
        """Stellt Codierer-Spielfeld wieder her.

        Args:
            modus: Der Modus in dem fortgesetzt wird
            brett: Das Brett mit dem fortgesetzt wird
            zeitlimit: Das Zeitlimit
        """
        self._geheimcode = Farbe.enum_to_hex_farben(brett.geheimcode.get_farbcode())
        self._zeige_spielfeld_codierer(modus)
        self._spielzug_handler.board_wiederherstellen(brett.rate_versuche)
        self._service.rater_verlauf_wiederherstellen(
            brett.rate_versuche, ist_verzoegert=(modus == "Feedback")
        )
        self._service.spiel.codierer.set_on_ratecode_erhalten(
            self._spielzug_handler.on_ratecode_erhalten
        )
        self._spielzug_handler.ki_spielzug_schleife_starten()
        if zeitlimit > 0:
            self._timer.starten(zeitlimit, on_abgelaufen=self._zeige_lose_screen)

    def _fortsetzen_als_zuschauer(self, modus: str, brett, zeitlimit: float) -> None:
        """Stellt Zuschauer-Spielfeld wieder her.

        Args:
            modus: Der Modus in dem fortgesetzt wird
            brett: Das Brett mit dem fortgesetzt wird
            zeitlimit: Das Zeitlimit
        """
        self._zeige_spielfeld_zuschauer(modus)
        self._spielzug_handler.board_wiederherstellen(brett.rate_versuche)
        self._service.rater_verlauf_wiederherstellen(
            brett.rate_versuche, ist_verzoegert=(modus == "Feedback")
        )
        self._spielzug_handler.zuschauer_spielzug_schleife_starten()
        if zeitlimit > 0:
            self._timer.starten(zeitlimit, on_abgelaufen=self._zeige_lose_screen)

    # --- Anleitung ---

    def _zeige_anleitung_screen(self) -> None:
        """Zeigt den Anleitungs-Screen."""
        self._anleitung_page = 0
        self._render_anleitung()

    def _render_anleitung(self) -> None:
        self.view.render_anleitung_screen(
            page=self._anleitung_page,
            total_pages=5,
            on_prev_click_callback=self._prev_anleitung,
            on_next_click_callback=self._next_anleitung,
            on_back_click_callback=self.zeige_hauptmenue,
        )

    def _next_anleitung(self) -> None:
        if self._anleitung_page < 5:
            self._anleitung_page += 1
        self._render_anleitung()

    def _prev_anleitung(self) -> None:
        if self._anleitung_page > 0:
            self._anleitung_page -= 1
        self._render_anleitung()

    # --- Spielstart Rater ---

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
        self._spielzug_handler.modus_setzen(ist_verzoegert=True)

    def _starte_rater_zeitlimit(self, zeitlimit: float) -> None:
        """Startet ein Zeitlimitspiel als Rater.

        Args:
            zeitlimit: Das Zeitlimit mit dem gestartet werden soll
        """
        self._aktuelle_rolle = "Rater"
        self._aktuelle_modus = "Zeitlimit"
        self._cleanup()
        self._zeitlimit = zeitlimit
        self._start_handler.starte_rater("Zeitlimit", self._get_config(), zeitlimit)
        self._zeige_spielfeld_rater("Zeitlimit")
        self._timer.starten(zeitlimit, on_abgelaufen=self._zeige_lose_screen)

    # --- Spielstart Codierer ---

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
        self._spielzug_handler.modus_setzen(ist_verzoegert=True)
        self._zeige_geheimcode_setting_screen(modus="Feedback")

    def _starte_codierer_zeitlimit(self, zeitlimit: float) -> None:
        """Öffnet den Geheimcode-Screen für Zeitlimitspiel als Codierer.

        Args:
            zeitlimit: Das Zeitlimit mit dem gestartet werden soll
        """
        self._aktuelle_rolle = "Codierer"
        self._aktuelle_modus = "Zeitlimit"
        self._cleanup()
        self._zeitlimit = zeitlimit
        self._zeige_geheimcode_setting_screen(modus="Zeitlimit")

    def _geheimcode_bestaetigen(self, code: list[str], modus: str) -> None:
        """Verarbeitet den gewählten Geheimcode und startet das Spiel.

        Args:
            code: Der zu verarbeitende Geheimcode
            modus: Der Modus der gestartet werden soll
        """
        self._geheimcode = code.copy()
        self._start_handler.starte_codierer(
            modus,
            self._get_config(),
            self._geheimcode,
            self._zeitlimit,
            self._spielzug_handler.on_ratecode_erhalten,
        )
        self._zeige_spielfeld_codierer(modus)
        self._spielzug_handler.ki_spielzug_schleife_starten()
        if self._zeitlimit > 0:
            self._timer.starten(
                int(self._zeitlimit), on_abgelaufen=self._zeige_lose_screen
            )

    # --- Spielstart Zuschauer ---

    def _starte_zuschauer_standard(self) -> None:
        """Startet ein Standardspiel als Zuschauer."""
        self._aktuelle_rolle = "Zuschauer"
        self._aktuelle_modus = "Standard"
        self._cleanup()
        self._start_handler.starte_zuschauer("Standard", self._get_config())
        self._spielzug_handler.zugverzoegerung_setzen(self._zugverzoegerung)
        self._zeige_spielfeld_zuschauer("Standard")
        self._spielzug_handler.zuschauer_spielzug_schleife_starten()

    def _starte_zuschauer_feedback(self) -> None:
        """Startet ein Feedbackspiel als Zuschauer."""
        self._aktuelle_rolle = "Zuschauer"
        self._aktuelle_modus = "Feedback"
        self._cleanup()
        self._start_handler.starte_zuschauer("Feedback", self._get_config())
        self._spielzug_handler.zugverzoegerung_setzen(self._zugverzoegerung)
        self._spielzug_handler.modus_setzen(ist_verzoegert=True)
        self._zeige_spielfeld_zuschauer("Feedback")
        self._spielzug_handler.zuschauer_spielzug_schleife_starten()

    def _starte_zuschauer_zeitlimit(self, zeitlimit: float) -> None:
        """Startet ein Zeitlimitspiel als Zuschauer.

        Args:
            zeitlimit: Das Zeitlimit mit dem gestartet werden soll
        """
        self._aktuelle_rolle = "Zuschauer"
        self._aktuelle_modus = "Zeitlimit"
        self._cleanup()
        self._zeitlimit = zeitlimit
        self._start_handler.starte_zuschauer("Zeitlimit", self._get_config(), zeitlimit)
        self._spielzug_handler.zugverzoegerung_setzen(self._zugverzoegerung)
        self._zeige_spielfeld_zuschauer("Zeitlimit")
        self._spielzug_handler.zuschauer_spielzug_schleife_starten()
        self._timer.starten(zeitlimit, on_abgelaufen=self._zeige_lose_screen)

    # --- Screen-Routing: Verzögerung ---

    def _zeige_verzoegerung_screen_zuschauer(self, modus: str) -> None:
        """Zeigt den Zugverzögerung-Screen für den gewählten Zuschauer-Modus.

        Args:
            modus: Der Modus in dem gespielt werden soll
        """
        MIN_PUFFER = 3.0
        initial_value = self._zugverzoegerung
        max_value = None

        if modus == "Zeitlimit":
            # Verzögerung darf das Zeitlimit nicht "auffressen" –
            # mindestens 3 Sekunden Puffer für den eigentlichen Zug.
            max_value = max(0.5, round(self._zeitlimit - MIN_PUFFER, 1))
            initial_value = min(initial_value, max_value)

        self.view.render_zeitlimit_screen(
            rolle_text="Zuschauer",
            title="ZUGVERZÖGERUNG",
            initial_value=initial_value,
            max_value=max_value,
            on_back_click_callback=self._zeige_modus_auswahl_zuschauer,
            on_spielen_click_callback=lambda delay: (
                self._verzoegerung_gewaehlt_zuschauer(delay, modus)
            ),
        )

    def _verzoegerung_gewaehlt_zuschauer(self, delay: float, modus: str) -> None:
        """Speichert die gewählte Zugverzögerung und startet den passenden Zuschauer-Modus.

        Args:
            delay: Der delay zwischen den KI Zügen
            modus: Der Modus in dem gestartet werden soll
        """
        self._zugverzoegerung = delay

        if modus == "Standard":
            self._starte_zuschauer_standard()
        elif modus == "Feedback":
            self._starte_zuschauer_feedback()
        elif modus == "Zeitlimit":
            self._starte_zuschauer_zeitlimit(self._zeitlimit)

    # --- Multiplayer ---

    def _toggle_game_mode(self) -> None:
        """Wechselt zwischen Singleplayer und Multiplayer."""
        self._is_multiplayer = not self._is_multiplayer
        self._ist_entfernt = self._is_multiplayer
        self.zeige_hauptmenue()

    # --- Timer ---

    def _handle_timer_reset(self) -> None:
        """Startet den Timer nach einem erfolgreichen Spielzug neu."""
        if self._aktuelle_modus == "Zeitlimit" and self._zeitlimit > 0:
            self._timer.starten(self._zeitlimit, on_abgelaufen=self._zeige_lose_screen)

    def _timer_reset_und_stop(self) -> None:
        """Setzt den Timer zurück und stoppt ihn (zeigt Ausgangswert an)."""
        if self._zeitlimit > 0:
            self._timer.stop()
            self.view.update_timer(int(self._zeitlimit))

    # --- Cleanup ---

    def _cleanup(self, behalte_zeitlimit: bool = False) -> None:
        """Räumt den State für ein neues Spiel auf."""
        self._timer.reset()
        self._service.spiel_abbrechen()
        self._spielzug_handler.reset()
        self._geheimcode = []
        if not behalte_zeitlimit:
            self._zeitlimit = 0.0

    def _restart(self) -> None:
        """Startet das exakt gleiche Spiel neu und reaktiviert das Zeitlimit."""
        self._cleanup(behalte_zeitlimit=True)

        if self._aktuelle_rolle == "Rater":
            if self._aktuelle_modus == "Standard":
                self._starte_rater_standard()
            elif self._aktuelle_modus == "Feedback":
                self._starte_rater_feedback()
            elif self._aktuelle_modus == "Zeitlimit":
                self._starte_rater_zeitlimit(self._zeitlimit)

        elif self._aktuelle_rolle == "Codierer":
            if self._aktuelle_modus == "Feedback":
                self._spielzug_handler.modus_setzen(ist_verzoegert=True)
            self._zeige_geheimcode_setting_screen(self._aktuelle_modus)

        elif self._aktuelle_rolle == "Zuschauer":
            if self._aktuelle_modus == "Standard":
                self._starte_zuschauer_standard()
            elif self._aktuelle_modus == "Feedback":
                self._starte_zuschauer_feedback()
            elif self._aktuelle_modus == "Zeitlimit":
                self._starte_zuschauer_zeitlimit(self._zeitlimit)

    # --- App starten ---

    def starten(self) -> None:
        """Startet die Applikation."""
        self.zeige_hauptmenue()
        self.view.root.mainloop()
