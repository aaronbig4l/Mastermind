from adapter.codierer.CodiererKI import CodiererKI
from adapter.codierer.CodiererMensch import CodiererMensch
from adapter.codierer.EntfernterCodierer import EntfernterCodierer
from adapter.rater.RaterKI import RaterKI
from adapter.rater.RaterMensch import RaterMensch
from domain.Spiel import Spiel
from domain.SpielZustand import SpielZustand
from domain.Zuschauer import Zuschauer
from domain.spielbrett.Brett import Brett
from domain.spielbrett.Farbe import Farbe
from domain.spielmodus.Spielmodus import Spielmodus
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
        self.anzahl_positionen = 5 # default
        self.anzahl_farben = 8 # default
        self.spielername = "Spieler" # default
        self.anzahl_versuche = 10 #default


    def netzwerk_konfiguration(self, ip: str, port: int):
        self.ip = ip
        self.port = port
        self.ist_entfernt = True # TODO kann man vllt besser machen und das Flag woanders platzieren

    # Spielkonfiguration: einstellbar Spielername, Anzahl der Farben 1 bis 8, Anzahl der Positionen vom Ratecode 1 bis 9
    def spielparameter_konfiguration(self, name: str, positionen: int, farben: int):
        self.spielername = name
        self.anzahl_farben = farben
        self.anzahl_positionen = positionen


    # Brett initialisieren
    def _init_brett(self) -> Brett:
        return Brett(self.anzahl_positionen, self.anzahl_farben, self.anzahl_versuche)  # TODO - UI Anzahl Positionen, UI Anzahl Farben


    # holt sich die eingestellte Verzoegerung vom User Input und übergibt sie an den Zuschauer
    def _rater_verzoegerung_ki_gegen_ki(self, verzoegerung_sekunden: float):
        if self.zuschauer is not None:
            self.zuschauer.verzoegerung_setzen(verzoegerung_sekunden)

    # legt den ALgorithmus für den Zuschauer-Modus fest: Rater und Codierer sind beide der Computer
    def _ki_gegen_ki(self):
        self.rater = RaterKI(Farbe, self.anzahl_positionen)
        if self.ist_entfernt:
            self.codierer = EntfernterCodierer(self.ip, self.port, self.anzahl_farben, self.spielername, self.anzahl_positionen) # TODO IP und PORT von User Input holen
        else:
            self.codierer = CodiererKI(self.anzahl_positionen)
        self.ist_ki_gegen_ki = True

    # legt den ALgorithmus für den Rater gegen KI fest: Rater ist Mensch und Codierer ist der Computer
    def _rater_gegen_ki(self):
        self.rater = RaterMensch()
        if self.ist_entfernt:
            self.codierer = EntfernterCodierer(self.ip, self.port,
                                                 self.anzahl_farben, self.spielername, self.anzahl_positionen)  # TODO IP und PORT von User Input holen
        else:
            self.codierer = CodiererKI(self.anzahl_positionen)

    # legt den ALgorithmus für den Codierer gegen KI fest: Rater ist der Computer und Codierer ist Mensch
    def _codierer_gegen_ki(self):
        self.rater = RaterKI(Farbe, self.anzahl_positionen)
        if self.ist_entfernt:
            self.codierer = EntfernterCodierer(self.ip, self.port,
                                                 self.anzahl_farben, self.spielername)  # TODO IP und PORT von User Input holen
        else:
            self.codierer = CodiererMensch(self.anzahl_positionen)

    # falls beide Rollen vom Computer uebernommen werden, dann wird zusaetzlich ein Zuschauer angemeldet
    def _zuschauer_anmelden(self, spiel: Spiel):
        if self.ist_ki_gegen_ki:
            self.zuschauer = spiel.zuschauer_anmelden(Zuschauer())

    # startet ein Standard Spiel, entweder Normal, Zeitlimit oder Verzögert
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
        self.spiel.spielzug_ausfuehren()

    # UI CONTROLLER

    def zeige_hauptmenue(self) -> None:
        self.view.render_hauptmenue(
            on_rater_click_callback=self.zeige_modus_auswahl_rater,
            on_codierer_click_callback=self.zeige_modus_auswahl_codierer,
            on_zuschauer_click_callback=self.zeige_modus_auswahl_zuschauer,
            on_spiel_forsetzen_click_callback=self.zeige_spiel_vorsetzen
        )
        self.view.root.mainloop()

    # MODUS Screens

    def zeige_modus_auswahl_rater(self) -> None:
        self.view.render_modus_auswahl_rater(
            on_back_click_callback=self.zeige_hauptmenue,
            on_standard_modus_click_callback=lambda: self.zeige_spielfeld_rater(modus="Standard"),
            on_zeitlimit_modus_click_callback=self.zeige_zeitlimit_screen_rater,
            on_feedback_modus_click_callback=lambda: self.zeige_spielfeld_rater(modus="Feedback"),
        )

    def zeige_modus_auswahl_codierer(self) -> None:
        self.view.render_modus_auswahl_codierer(
            on_back_click_callback=self.zeige_hauptmenue,
            on_standard_modus_click_callback=lambda: self.zeige_geheimcode_setting_screen(modus="Standard"),
            # on_standard_modus_click_callback=lambda: self.zeige_spielfeld_codierer(modus="Standard"),
            on_zeitlimit_modus_click_callback=self.zeige_zeitlimit_screen_codierer,
            on_feedback_modus_click_callback=lambda: self.zeige_geheimcode_setting_screen(modus="Feedback"),
            # on_feedback_modus_click_callback=lambda: self.zeige_spielfeld_codierer(modus="Feedback"),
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
            on_spielen_click_callback=lambda: self.zeige_spielfeld_rater(modus="Zeitlimit")
        )

    def zeige_zeitlimit_screen_codierer(self) -> None:
        self.view.render_zeitlimit_screen(
            rolle_text="Codierer",
            on_back_click_callback=self.zeige_modus_auswahl_codierer,
            on_spielen_click_callback=lambda: self.zeige_geheimcode_setting_screen(modus="Zeitlimit")
            # on_spielen_click_callback=lambda: self.zeige_spielfeld_codierer(modus="Zeitlimit")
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
            on_color_click_callback=self.farbe_gewaehlt
        )

    def zeige_spielfeld_codierer(self, modus: str) -> None:
        self.view.render_spielfeld_codierer(
            modus=modus,
            geheimcode=self.geheimcode,
            on_back_zum_menu_click_callback=self.zeige_confirm_screen,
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

    # Bestätigen Menü
    def zeige_confirm_screen(self) -> None:
        self.view.render_confirm_screen(
            on_nein_click_callback=lambda: None,
            on_ja_click_callback=self.zeige_hauptmenue
        )

    def zeige_win_screen(self) -> None:
        pass

    def zeige_lose_screen(self) -> None:
        pass

    def farbe_gewaehlt(self, color: str):

        if len(self.current_guess) >= 5:
            return

        self.current_guess.append(color)

        self.view.update_active_slot(
            index=len(self.current_guess) - 1,
            color=color
        )

    def geheimcode_bestaetigen(self, code, modus):

        self.geheimcode = code.copy()
        print("GEHEIMCODE:", self.geheimcode)
        self.zeige_spielfeld_codierer(modus)