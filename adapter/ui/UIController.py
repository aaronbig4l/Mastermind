from ports.SpielAusgabePort import SpielAusgabePort
from adapter.ui.UIView import UIView


class UIController(SpielAusgabePort):
    def __init__(self):
        self.view = UIView()

    def zeige_hauptmenue(self) -> None:
        self.view.render_hauptmenue(
            on_rater_click_callback=self.zeige_modus_auswahl_rater,
            on_codierer_click_callback=self.zeige_modus_auswahl_codierer,
            on_zuschauer_click_callback=self.zeige_modus_auswahl_zuschauer,
            on_spiel_forsetzen_click_callback = self.zeige_spiel_forsetzen
        )
        self.view.root.mainloop()

    # MODUS Screens

    def zeige_modus_auswahl_rater(self) -> None:
        self.view.render_modus_auswahl_rater(
            on_back_click_callback=self.zeige_hauptmenue,
            on_zeitlimit_modus_click_callback=self.zeige_zeitlimit_screen_rater,
            on_standard_modus_click_callback=self.zeige_spielfeld_rater,
        )

    def zeige_modus_auswahl_codierer(self) -> None:
        self.view.render_modus_auswahl_codierer(
            on_back_click_callback=self.zeige_hauptmenue,
            on_zeitlimit_modus_click_callback=self.zeige_zeitlimit_screen_codierer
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
        )

    def zeige_zeitlimit_screen_codierer(self) -> None:
        self.view.render_zeitlimit_screen(
            rolle_text="Codierer",
            on_back_click_callback=self.zeige_modus_auswahl_rater,
        )

    #SPIEL Forsetzen Screen

    def zeige_spiel_forsetzen(self) -> None:
        pass

    # SPIELFELD Screens

    def zeige_spielfeld_rater(self) -> None:
        self.view.render_spielfeld_rater(

        )

    def zeige_spielfeld_codierer(self) -> None:
        pass

    def zeige_spielfeld_zuschauer(self) -> None:
        pass

    def zeige_winscreen(self) -> None:
        pass

    def zeige_losescreen(self) -> None:
        pass

