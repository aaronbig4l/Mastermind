from domain.spielbrett.Farbe import Farbe
from domain.spielbrett.Brett import Brett
from domain.spielmodus.NormalesSpiel import NormalesSpiel
from domain.SpielZustand import SpielZustand
from domain.Spiel import Spiel
from adapter.rater.RaterKI import RaterKI
from adapter.codierer.CodiererKI import CodiererKI

FARBEN = [Farbe.ROT, Farbe.GRUEN, Farbe.GELB, Farbe.BLAU, Farbe.ORANGE]
CODE_LAENGE = 5
MAX_VERSUCHE = 10


def test_ki_vs_ki_normales_spiel():
    """Führt einen vollständigen Integrationstest über ein gesamtes KI-vs-KI-Spiel durch.

    Überprüft, ob Rater-KI und Codierer-KI im Zusammenspiel über das Spielbrett
    ordnungsgemäß interagieren und das Spiel deterministisch in einem gültigen
    Endzustand abschließt.
    """
    rater = RaterKI(FARBEN, CODE_LAENGE)
    codierer = CodiererKI(CODE_LAENGE)
    brett = Brett(CODE_LAENGE, len(FARBEN), MAX_VERSUCHE)
    spiel = Spiel(NormalesSpiel(), rater, codierer, brett)

    from domain.spielbrett.Geheimcode import Geheimcode

    spiel.brett.geheimcode = Geheimcode(
        [Farbe.ROT, Farbe.GRUEN, Farbe.GELB, Farbe.BLAU, Farbe.ORANGE], CODE_LAENGE
    )
    spiel.spielzustand = SpielZustand.IMSPIEL

    while spiel.spielzustand == SpielZustand.IMSPIEL:
        spiel.spielzug_ausfuehren()

    assert spiel.spielzustand in (SpielZustand.GEWONNEN, SpielZustand.VERLOREN)
