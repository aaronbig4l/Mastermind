from domain.spielbrett.Farbe import Farbe
from domain.spielbrett.Bewertung import Bewertung
from adapter.rater.RaterKI import RaterKI

FARBEN = [Farbe.ROT, Farbe.GRUEN, Farbe.GELB, Farbe.BLAU, Farbe.ORANGE]
CODE_LAENGE = 5


class TestBewertungBerechnen:
    """Testet das Bewertung berechnen von RaterKI"""

    def test_alle_richtig_gibt_5_schwarz(self):
        """Test ob richtig bewertet wird bei 5 richtigen Farben auf der richtigen Stelle"""
        rat = tuple([Farbe.ROT, Farbe.GRUEN, Farbe.GELB, Farbe.BLAU, Farbe.ORANGE])
        code = tuple([Farbe.ROT, Farbe.GRUEN, Farbe.GELB, Farbe.BLAU, Farbe.ORANGE])
        s, w = RaterKI._bewerten(rat, code)
        assert s == 5
        assert w == 0

    def test_alle_falsch_gibt_0_schwarz_0_weiss(self):
        """Test ob richtig bewertet wird bei keinen richtigen Farben"""
        rat = tuple([Farbe.ROT, Farbe.ROT, Farbe.ROT, Farbe.ROT, Farbe.ROT])
        code = tuple([Farbe.BLAU, Farbe.BLAU, Farbe.BLAU, Farbe.BLAU, Farbe.BLAU])
        s, w = RaterKI._bewerten(rat, code)
        assert s == 0
        assert w == 0

    def test_richtige_farbe_falsche_stelle_gibt_weiss(self):
        """Test ob richtig bewertet wird bei 5 richtigen Farben und 3 von den auf der richtigen stelle"""
        rat = tuple([Farbe.ROT, Farbe.GRUEN, Farbe.GELB, Farbe.BLAU, Farbe.ORANGE])
        code = tuple([Farbe.GRUEN, Farbe.ROT, Farbe.GELB, Farbe.BLAU, Farbe.ORANGE])
        s, w = RaterKI._bewerten(rat, code)
        assert s == 3
        assert w == 2

    def test_mix_schwarz_und_weiss(self):
        """Test ob richtig bewertet wird bei 4 richtigen Farben und 2 von den auf der richtigen stelle"""
        rat = tuple([Farbe.ROT, Farbe.GRUEN, Farbe.GELB, Farbe.BLAU, Farbe.ORANGE])
        code = tuple([Farbe.ROT, Farbe.BLAU, Farbe.BLAU, Farbe.GRUEN, Farbe.ORANGE])
        s, w = RaterKI._bewerten(rat, code)
        assert s == 2
        assert w == 2

    def test_duplikate_im_rat_zaehlt_nicht_doppelt(self):
        """Test ob nur ein schwarzer Pin gesetzt wird wenn nur eine Farbe in der richtigen Stelle ist

        Test ob Farben nicht doppelt gezählt werden
        """
        rat = tuple([Farbe.ROT, Farbe.ROT, Farbe.ROT, Farbe.ROT, Farbe.ROT])
        code = tuple([Farbe.ROT, Farbe.BLAU, Farbe.BLAU, Farbe.BLAU, Farbe.BLAU])
        s, w = RaterKI._bewerten(rat, code)
        assert s == 1
        assert w == 0


class TestEntropieBerechnen:
    """Testet das berechnen der Entropie"""

    def test_entropie_ist_nicht_negativ(self):
        """Testet ob die Entropie nicht negative wird"""
        ki = RaterKI(FARBEN, CODE_LAENGE)
        kandidat = tuple([Farbe.ROT, Farbe.GRUEN, Farbe.GELB, Farbe.BLAU, Farbe.ORANGE])
        assert ki._entropie_berechnen(kandidat) >= 0.0

    def test_entropie_ist_null_wenn_keine_moeglichen_codes(self):
        """Testet dass Entropie null wird wenn es keine Möglichkeiten mehr gibt"""
        ki = RaterKI(FARBEN, CODE_LAENGE)
        ki._noch_moegliche_codes = []
        kandidat = tuple([Farbe.ROT, Farbe.GRUEN, Farbe.GELB, Farbe.BLAU, Farbe.ORANGE])
        assert ki._entropie_berechnen(kandidat) == 0.0


class TestPasstZurBewertung:
    """Testet den Filter-Abgleich von hypothetischen Codes gegen echte Bewertungen."""

    def test_passender_code_gibt_true(self):
        """Prüft dass ein konsistenter Code als True erkannt wird."""
        ki = RaterKI(FARBEN, CODE_LAENGE)
        ki._aktueller_rat = tuple(
            [Farbe.ROT, Farbe.ROT, Farbe.ROT, Farbe.ROT, Farbe.ROT]
        )
        code = tuple([Farbe.ROT, Farbe.BLAU, Farbe.BLAU, Farbe.BLAU, Farbe.BLAU])
        assert ki._passt_zur_bewertung(ki._aktueller_rat, code, 1, 0) is True

    def test_nicht_passender_code_gibt_false(self):
        """Prüft dass ein inkonsistenter Code als False erkannt wird."""
        ki = RaterKI(FARBEN, CODE_LAENGE)
        ki._aktueller_rat = tuple(
            [Farbe.ROT, Farbe.GRUEN, Farbe.GELB, Farbe.BLAU, Farbe.ORANGE]
        )
        code = tuple([Farbe.BLAU, Farbe.BLAU, Farbe.BLAU, Farbe.BLAU, Farbe.BLAU])
        assert ki._passt_zur_bewertung(ki._aktueller_rat, code, 5, 0) is False


class TestRatenIntegration:
    """Integrationstests für den gesamten Runden- und Raten-Workflow der KI."""

    def test_ki_filtert_nach_bewertung_und_ratet_erneut(self):
        """Prüft ob die Anzahl möglicher Codes nach einer Bewertung erfolgreich schrumpft."""
        ki = RaterKI(FARBEN, CODE_LAENGE)
        gesamte_codes = len(ki._noch_moegliche_codes)
        ki.raten()
        ki.bewertung_setzen(Bewertung([Farbe.SCHWARZ]))
        ki.raten()
        assert len(ki._noch_moegliche_codes) < gesamte_codes
