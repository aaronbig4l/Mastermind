from adapter.codierer.CodiererKI import CodiererKI
from adapter.codierer.CodiererMensch import CodiererMensch
from adapter.codierer.EntfernterCodierer import EntfernterCodierer
from adapter.rater.RaterKI import RaterKI
from adapter.rater.RaterMensch import RaterMensch
from domain.Spiel import Spiel
from domain.SpielZustand import SpielZustand
from domain.Zuschauer import Zuschauer
from domain.spielbrett.Brett import Brett
from domain.spielbrett.Code import Code
from domain.spielbrett.Farbe import Farbe
from domain.spielbrett.Geheimcode import Geheimcode
from domain.spielmodus.NormalesSpiel import NormalesSpiel
from domain.spielmodus.Spielmodus import Spielmodus
from domain.spielmodus.VerzoegertesFeedbackSpiel import VerzoegertesFeedbackSpiel
from domain.spielmodus.ZeitlimitSpiel import ZeitlimitSpiel
from ports import RaterPort, CodiererPort
from adapter.ui.UIView import UIView


# TODO - Doc schreiben
class UIController:
    def __init__(self):
        self.ist_entfernt = False
        self.port = None
        self.ip = None
        self.view = UIView()
        self.rater: RaterPort | None = None
        self.codierer: CodiererPort | None = None
        self.spiel: Spiel | None = None
        self.ist_ki_gegen_ki: bool = False
        self.zuschauer: Zuschauer | None = None
        self.current_guess = []
        self.geheimcode = []
        self.zeitlimit = 0
        self.remaining_time = 0
        self.anzahl_positionen = 5  # default
        self.anzahl_farben = 8  # default
        self.spielername = "Spieler"  # default
        self.anzahl_versuche = 10  #default
        self.is_multiplayer = False
        self.timer_after_id = None

    def netzwerk_konfiguration(self, ip: str, port: int):
        self.ip = ip
        self.port = port
        self.ist_entfernt = True  # TODO kann man vllt besser machen und das Flag woanders platzieren

    # Spielkonfiguration: einstellbarer Spielername, Anzahl der Farben 1 bis 8, Anzahl der Positionen vom Rate code 1 bis 9
    def spielparameter_konfiguration(self, name: str, positionen: int, farben: int):
        self.spielername = name
        self.anzahl_farben = farben
        self.anzahl_positionen = positionen

    # Brett initialisieren
    def _init_brett(self) -> Brett:
        return Brett(self.anzahl_positionen, self.anzahl_farben,
                     self.anzahl_versuche)  # TODO - UI Anzahl Positionen, UI Anzahl Farben

    # holt sich die eingestellte Verzögerung vom User Input und übergibt sie an den Zuschauer
    def _rater_verzoegerung_ki_gegen_ki(self, verzoegerung_sekunden: float):
        if self.zuschauer is not None:
            self.zuschauer.verzoegerung_setzen(verzoegerung_sekunden)

    # legt den ALgorithmus für den Zuschauer-Modus fest: Rater und Codierer sind beide der Computer
    def _ki_gegen_ki(self):
        self.rater = RaterKI(Farbe, self.anzahl_positionen)
        if self.ist_entfernt:
            self.codierer = EntfernterCodierer(self.ip, self.port, self.anzahl_farben, self.spielername,
                                               self.anzahl_positionen)  # TODO IP und PORT von User Input holen
        else:
            self.codierer = CodiererKI(self.anzahl_positionen)
        self.ist_ki_gegen_ki = True

    # legt den ALgorithmus für den Rater gegen KI fest: Rater ist Mensch und Codierer ist der Computer
    def _rater_gegen_ki(self):
        self.rater = RaterMensch()
        if self.ist_entfernt:
            self.codierer = EntfernterCodierer(self.ip, self.port,
                                               self.anzahl_farben, self.spielername,
                                               self.anzahl_positionen)  # TODO IP und PORT von User Input holen
        else:
            self.codierer = CodiererKI(self.anzahl_positionen)

    # legt den ALgorithmus für den Codierer gegen KI fest: Rater ist der Computer und Codierer ist Mensch
    def _codierer_gegen_ki(self):
        self.rater = RaterKI(Farbe, self.anzahl_positionen)
        if self.ist_entfernt:
            self.codierer = EntfernterCodierer(self.ip, self.port,
                                               self.anzahl_farben,
                                               self.spielername)  # TODO IP und PORT von User Input holen
        else:
            self.codierer = CodiererMensch(self.anzahl_positionen)

    # falls beide Rollen vom Computer übernommen werden, wird zusätzlich ein Zuschauer angemeldet
    def _zuschauer_anmelden(self, spiel: Spiel):
        if self.ist_ki_gegen_ki:
            self.zuschauer = spiel.zuschauer_anmelden(Zuschauer())

    # startet ein Standard Spiel, entweder normal, Zeitlimit oder Verzögert
    def _spiel_starten(self, spielmodus: Spielmodus):
        print("test")
        if self.rater is None or self.codierer is None:
            raise Exception("Rater und Codierer müssen erst ausgewählt werden.")

        spiel = Spiel(spielmodus, SpielZustand.HAUPTMENU, self.rater, self.codierer, self._init_brett())
        self.spiel = spiel
        spiel.starten()
        self._zuschauer_anmelden(spiel)

        # neues Spiel resetet alte Einstellungen, damit bei neuem Spiel wieder neu entschieden werden kann
        self.ist_entfernt = False

    # user bestaetigt seinen spielzug → spielzug
    def _spielzug_bestaetigen(self):
        if self.spiel is None:
            raise Exception("Kein Spiel vorhanden.")

        if len(self.current_guess) != self.anzahl_positionen:
            return

        self.view.add_guess_to_board(self.current_guess)

        hexed_var = self.hex_to_enum_farben(self.current_guess)

        if isinstance(self.rater, RaterMensch):
            self.rater.farbe_hinzufuegen(hexed_var)

        print("CURRENT_GUESS: ", hexed_var)

        self.spiel.spielzug_ausfuehren()
        letzter = self.spiel.brett.rate_versuche[-1]
        self._bewertung_anzeigen(letzter.bewertung)

        self.current_guess = []
        self.view.clear_active_slots()
        self.view.set_confirm_button_enabled(False)

    # UI RENDER SCREENS:

    def zeige_hauptmenue(self) -> None:
        self.view.render_hauptmenue(
            on_rater_click_callback=self.zeige_modus_auswahl_rater,
            on_codierer_click_callback=self.zeige_modus_auswahl_codierer,
            on_zuschauer_click_callback=self.zeige_modus_auswahl_zuschauer,
            on_spiel_forsetzen_click_callback=self.zeige_spiel_vorsetzen,
            on_toggle_mode_callback=self.toggle_game_mode,

            on_create_game_callback=self.zeige_create_game_screen,
            on_join_game_callback=self.zeige_join_game_screen,

            is_multiplayer=self.is_multiplayer
        )

    def toggle_game_mode(self) -> None:
        self.is_multiplayer = not self.is_multiplayer

        if self.is_multiplayer:
            self.ist_entfernt = True
        else:
            self.ist_entfernt = False
        self.zeige_hauptmenue()

    # MODUS Screens

    def zeige_modus_auswahl_rater(self) -> None:
        self.view.render_modus_auswahl_rater(
            on_back_click_callback=self.zeige_hauptmenue,
            on_standard_modus_click_callback=self.starte_rater_standard,
            on_zeitlimit_modus_click_callback=self.zeige_zeitlimit_screen_rater,
            on_feedback_modus_click_callback=self.starte_rater_feedback,
        )

    def zeige_modus_auswahl_codierer(self) -> None:
        self.view.render_modus_auswahl_codierer(
            on_back_click_callback=self.zeige_hauptmenue,
            on_standard_modus_click_callback=self.starte_codierer_standard,
            on_zeitlimit_modus_click_callback=self.zeige_zeitlimit_screen_codierer,
            on_feedback_modus_click_callback=self.starte_codierer_feedback
        )

    def zeige_modus_auswahl_zuschauer(self) -> None:
        self.view.render_modus_auswahl_zuschauer(
            on_back_click_callback=self.zeige_hauptmenue
        )

    # Zeitlimit Screens

    def zeige_zeitlimit_screen_rater(self) -> None:
        self.view.render_zeitlimit_screen(
            rolle_text="Rater",
            on_back_click_callback=self.zeige_modus_auswahl_rater,
            on_spielen_click_callback=self.starte_rater_zeitlimit
        )

    def zeige_zeitlimit_screen_codierer(self) -> None:
        self.view.render_zeitlimit_screen(
            rolle_text="Codierer",
            on_back_click_callback=self.zeige_modus_auswahl_codierer,
            on_spielen_click_callback=self.starte_codierer_zeitlimit
        )

    # SPIEL Vorsetzen Screen

    def zeige_spiel_vorsetzen(self) -> None:
        pass

    # SPIELFELD Screens

    def zeige_spielfeld_rater(self, modus: str) -> None:
        self.current_guess = []

        self.view.render_spielfeld_rater(
            modus=modus,
            on_back_zum_menu_click_callback=self.zeige_confirm_screen,
            on_color_click_callback=self.farbe_gewaehlt,
            on_confirm_click_callback=self._spielzug_bestaetigen,
            initial_time=self.remaining_time if modus == "Zeitlimit" else None
        )

    def zeige_spielfeld_codierer(self, modus: str) -> None:
        self.view.render_spielfeld_codierer(
            modus=modus,
            geheimcode=self.geheimcode,
            on_back_zum_menu_click_callback=self.zeige_confirm_screen,
            on_confirm_click_callback=self._feedback_bestaetigen,
        )

    # Code Setting Screen
    def zeige_geheimcode_setting_screen(self, modus: str) -> None:
        self.view.render_set_geheimcode_screen(
            modus=modus,
            on_back_click_callback=self.zeige_modus_auswahl_codierer,
            on_ok_click_callback=lambda code: self.geheimcode_bestaetigen(code, modus)
        )

    def zeige_spielfeld_zuschauer(self) -> None:
        pass

    # Bestätigen Menü Screen
    def zeige_confirm_screen(self) -> None:
        self.view.render_confirm_screen(
            on_nein_click_callback=lambda: None,
            on_ja_click_callback=self.zeige_hauptmenue
        )

    def zeige_win_screen(self) -> None:
        self._timer_stop()

        self.view.render_result_screen(
            title="YOU WIN!",
            subtitle="Gut gemacht!\n Du hast den Code geknackt.",
            color="#2dbf13",
            on_back_click_callback=self.zeige_hauptmenue,
            on_restart_click_callback=self._restart_current_mode
        )

    def zeige_lose_screen(self) -> None:
        self._timer_stop()

        self.view.render_result_screen(
            title="YOU LOSE!",
            subtitle="Verloren!\n Willst du nochmal spielen?",
            color="#b91c1c",
            on_back_click_callback=self.zeige_hauptmenue,
            on_restart_click_callback=self._restart_current_mode
        )

    def _restart_current_mode(self):
        self._cleanup_neues_spiel()
        self.zeige_hauptmenue()

    # MULTIPLAYER SCREENS

    def zeige_create_game_screen(self):
        self.view.render_multiplayer_create_screen(
            on_back_click_callback=self.zeige_hauptmenue,
            on_create_click_callback=self.create_game
        )

    def zeige_join_game_screen(self):
        self.view.render_multiplayer_join_screen(
            on_back_click_callback=self.zeige_hauptmenue,
            on_join_click_callback=self.join_game
        )

    def create_game(self, spielername, port):
        self.spielername = spielername
        self.netzwerk_konfiguration(
            "localhost",
            int(port)
        )

        self.zeige_modus_auswahl_rater()

    def join_game(self, spielername, ip, port):
        self.spielername = spielername

        self.netzwerk_konfiguration(
            ip,
            int(port)
        )

        self.zeige_modus_auswahl_rater()

    # Functions for game starting - RATER:

    def starte_rater_standard(self):
        self._cleanup_neues_spiel()
        self._rater_gegen_ki()
        self._spiel_starten(NormalesSpiel())
        self.zeige_spielfeld_rater("Standard")

    def starte_rater_feedback(self):
        self._cleanup_neues_spiel()
        self._rater_gegen_ki()
        self._spiel_starten(VerzoegertesFeedbackSpiel())
        self.zeige_spielfeld_rater("Feedback")

    def starte_rater_zeitlimit(self, zeitlimit: float):
        self._cleanup_neues_spiel()

        self.zeitlimit = zeitlimit
        self.remaining_time = int(zeitlimit)

        self._rater_gegen_ki()
        self._spiel_starten(ZeitlimitSpiel(zeitlimit))
        self.zeige_spielfeld_rater("Zeitlimit")
        self.start_timer_tick()

    # Functions for game starting - Codierer:

    def starte_codierer_standard(self):
        self._cleanup_neues_spiel()
        self.zeige_geheimcode_setting_screen(modus="Standard")

    def starte_codierer_feedback(self):
        self._cleanup_neues_spiel()
        self.zeige_geheimcode_setting_screen(modus="Feedback")

    def starte_codierer_zeitlimit(self, zeitlimit: float):
        self._cleanup_neues_spiel()
        self.zeitlimit = zeitlimit
        self.remaining_time = int(zeitlimit)
        self.zeige_geheimcode_setting_screen(modus="Zeitlimit")

    # Help Functions for UI

    def geheimcode_bestaetigen(self, code, modus):
        self.geheimcode = code.copy()
        farben = self.hex_to_enum_farben(self.geheimcode)

        self._codierer_gegen_ki()

        if isinstance(self.codierer, CodiererMensch):
            self.codierer.manueller_geheimcode = Geheimcode(farben, self.anzahl_positionen)

        if modus == "Standard":
            self._spiel_starten(NormalesSpiel())
        elif modus == "Feedback":
            self._spiel_starten(VerzoegertesFeedbackSpiel())
        elif modus == "Zeitlimit":
            self._spiel_starten(ZeitlimitSpiel(self.zeitlimit))

        self.zeige_spielfeld_codierer(modus)

    def farbe_gewaehlt(self, color: str):

        if len(self.current_guess) >= 5:
            return

        self.current_guess.append(color)

        self.view.update_active_slot(
            index=len(self.current_guess) - 1,
            color=color
        )

        if len(self.current_guess) == 5:
            self.view.set_confirm_button_enabled(True)

    @staticmethod
    def hex_to_enum_farben(hex_codes) -> list[Farbe]:
        hex_to_enum_map = {
            "#ef4444": Farbe.ROT,
            "#22c55e": Farbe.GRUEN,
            "#eab308": Farbe.GELB,
            "#3b82f6": Farbe.BLAU,
            "#f97316": Farbe.ORANGE,
            "#78350f": Farbe.BRAUN,
            "#ffffff": Farbe.WEISS,
            "#000000": Farbe.SCHWARZ
        }

        return [hex_to_enum_map[hex_code] for hex_code in hex_codes]

    def start_timer_tick(self):
        if not self.spiel:
            return

        def tick():
            if self.remaining_time > 0:
                self.remaining_time -= 1

                self.view.update_timer(self.remaining_time)

                if hasattr(self.view, "lbl_timer"):
                    if self.remaining_time <= 10:
                        self.view.lbl_timer.config(fg="#ef4444")
                    elif self.remaining_time <= 15:
                        self.view.lbl_timer.config(fg="#f59e0b")
                    else:
                        self.view.lbl_timer.config(fg="#ffffff")

                self.timer_after_id = self.view.root.after(1000, tick)
            else:
                self.timer_after_id = None
                self.zeige_lose_screen()  # IF KI LOSES ZEIT IT SHOWS THE SAME LOSE SCREEN! need fix after.
                self.spiel.spiel_beenden()

        tick()

    def _timer_stop(self):
        if self.timer_after_id is not None:
            self.view.root.after_cancel(self.timer_after_id)
            self.timer_after_id = None

    def _cleanup_neues_spiel(self):
        self._timer_stop()

        self.spiel = None
        self.rater = None
        self.codierer = None
        self.zuschauer = None

        self.ist_ki_gegen_ki = False
        self.current_guess = []
        self.geheimcode = []

        self.zeitlimit = 0
        self.remaining_time = 0

    def _feedback_bestaetigen(self):
        if self.spiel is None:
            return

        self.view.current_feedback_pin = 0
        self.view.current_feedback_row += 1

        if hasattr(self.view, "btn_feedback_confirm") and self.view.btn_feedback_confirm:
            self.view.btn_feedback_confirm.config(state="disabled")

        print(self.view.current_feedback_pin, self.view.current_feedback_row)
        self.spiel.spielzug_ausfuehren()

        letzter_versuch = self.spiel.brett.rate_versuche[-1]

        self._bewertung_anzeigen(letzter_versuch.bewertung)

    def _bewertung_anzeigen(self, bewertung):
        for farbe in bewertung.farbcode:
            if farbe == Farbe.SCHWARZ:
                self.view.add_feedback_pin("#000000")
            elif farbe == Farbe.WEISS:
                self.view.add_feedback_pin("#FFFFFF")

        self.view.current_feedback_pin = 0
        self.view.current_feedback_row += 1

    def _feedback_des_letzten_versuchs(self):
        letzter = self.spiel.brett.rate_versuche[-1]

        self._bewertung_anzeigen(letzter.bewertung)
