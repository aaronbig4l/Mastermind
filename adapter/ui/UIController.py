from ports.SpielAusgabePort import SpielAusgabePort
from adapter.ui.UIView import UIView


class UIController(SpielAusgabePort):
    def __init__(self):
        self.view = UIView()

    def zeige_modus_auswahl_rater(self) -> None:
        pass

    def zeige_modus_auswahl_codierer(self) -> None:
        pass

    def zeige_modus_auswahl_zuschauer(self) -> None:
        pass

    def zeige_spielfeld_rater(self) -> None:
        pass

    def zeige_spielfeld_codierer(self) -> None:
        pass

    def zeige_spielfeld_zuschauer(self) -> None:
        pass

    def zeige_winscreen(self) -> None:
        pass

    def zeige_losescreen(self) -> None:
        pass

    def zeige_hauptmenue(self) -> None:
        self.view.render_hauptmenue(
            on_rater_click_callback=self._on_rater_clicked
        )
        self.view.root.mainloop()

    def _on_rater_clicked(self):
        pass
