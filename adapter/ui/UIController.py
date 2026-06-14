from adapter.codierer.CodiererKI import CodiererKI
from adapter.codierer.CodiererMensch import CodiererMensch
from adapter.rater.RaterKI import RaterKI
from adapter.rater.RaterMensch import RaterMensch
from domain.Spiel import Spiel
from domain.SpielZustand import SpielZustand
from domain.Zuschauer import Zuschauer
from domain.spielbrett.Brett import Brett
from domain.spielmodus.NormalesSpiel import NormalesSpiel
from domain.spielmodus.VerzoegertesFeedbackSpiel import VerzoegertesFeedbackSpiel
from domain.spielmodus.ZeitlimitSpiel import ZeitlimitSpiel
from ports import SpielAusgabePort



class UIController:
    def __init__(self, ausgabe: SpielAusgabePort):
        self.ausgabe = ausgabe
        self.rater = None
        self.codierer = None
        self.spiel = None
        self.ist_ki_gegen_ki = False
        self.zuschauer = None


    def rater_verzoegerung_ki_gegen_ki(self, verzoegerung_sekunden: float):
        if self.zuschauer is not None:
            self.zuschauer.verzoegerung_setzen(verzoegerung_sekunden)


    def ki_gegen_ki(self):
        self.rater = RaterKI()
        self.codierer = CodiererKI()
        self.ist_ki_gegen_ki = True

    def rater_gegen_ki(self):
        self.rater = RaterMensch()
        self.codierer = CodiererKI()

    def codierer_gegen_ki(self):
        self.rater = RaterKI()
        self.codierer = CodiererMensch()

    def normales_spiel_starten(self):
        self.spiel = Spiel(spielmodus=NormalesSpiel(), spielzustand=SpielZustand.HAUPTMENU, rater=self.rater, codierer=self.codierer, brett=Brett())
        self.spiel.starten()
        if self.ist_ki_gegen_ki:
           self.zuschauer = self.spiel.zuschauer_anmelden(Zuschauer())

    def zeitlimit_spiel_starten(self):
        self.spiel = Spiel(spielmodus=ZeitlimitSpiel(), spielzustand=SpielZustand.HAUPTMENU, rater=self.rater, codierer=self.codierer, brett=Brett())
        self.spiel.starten()
        if self.ist_ki_gegen_ki:
            self.zuschauer = self.spiel.zuschauer_anmelden(Zuschauer())

    def verzoegertes_feedback_spiel_starten(self):
        self.spiel = Spiel(spielmodus=VerzoegertesFeedbackSpiel(), spielzustand=SpielZustand.HAUPTMENU, rater=self.rater, codierer=self.codierer, brett=Brett())
        self.spiel.starten()
        if self.ist_ki_gegen_ki:
            self.zuschauer = self.spiel.zuschauer_anmelden(Zuschauer())
