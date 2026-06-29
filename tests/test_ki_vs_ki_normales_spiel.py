from domain.spielbrett.Farbe import Farbe
from domain.spielbrett.Code import Code
from domain.spielbrett.Brett import Brett
from domain.spielmodus.NormalesSpiel import NormalesSpiel
from domain.SpielZustand import SpielZustand
from domain.Spiel import Spiel
from adapter.rater.RaterKI import RaterKI
from adapter.codierer.CodiererKI import CodiererKI

# NOTE: Code(farben, laenge) existiert bereits
# TODO: CodiererKI, Brett Signaturen auf Code umstellen
FARBEN = [Farbe.ROT, Farbe.GRUEN, Farbe.GELB, Farbe.BLAU, Farbe.ORANGE]
CODE_LAENGE = 5
MAX_VERSUCHE = 10


def test_ki_vs_ki_normales_spiel():
    code = Code(FARBEN, CODE_LAENGE)
    rater = RaterKI(code)

    # FIXME: CodiererKI sollte Farben als Parameter akzeptieren, da sonst alle 8 Farben
    # verwendet werden und der RaterKI, der nur 5 Farben kennt, den Geheimcode nie erraten kann
    codierer = CodiererKI(CODE_LAENGE)
    # HACK: Farben manuell einschränken
    codierer.geheim_erstellen = lambda: Code(FARBEN, CODE_LAENGE)

    brett = Brett(CODE_LAENGE, len(FARBEN), MAX_VERSUCHE)
    spiel = Spiel(NormalesSpiel(), SpielZustand.HAUPTMENU, rater, codierer, brett)
    spiel.starten()

    # FIXME: runden_spielen() Methode fehlt in Spiel
    # HACK: runden_spielen()
    while spiel.spielzustand == SpielZustand.IMSPIEL:
        if brett.rate_versuche:
            rater.bewertung_setzen(brett.rate_versuche[-1].bewertung)
        spiel.spielzug_ausfuehren()

    assert spiel.spielzustand in (SpielZustand.GEWONNEN, SpielZustand.VERLOREN)
