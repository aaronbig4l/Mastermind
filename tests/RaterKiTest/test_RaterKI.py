# pylint: disable=invalid-name, missing-function-docstring, missing-module-docstring, missing-class-docstring, protected-access, too-few-public-methods
from domain.spielbrett.Farbe import Farbe
from domain.spielbrett.Bewertung import Bewertung
from adapter.rater.RaterKI import RaterKI

FARBEN = [Farbe.ROT, Farbe.GRUEN, Farbe.GELB, Farbe.BLAU, Farbe.ORANGE]
CODE_LAENGE = 5


class TestBewertungBerechnen:
    def test_alle_richtig_gibt_5_schwarz(self):
        rat = [Farbe.ROT, Farbe.GRUEN, Farbe.GELB, Farbe.BLAU, Farbe.ORANGE]
        code = [Farbe.ROT, Farbe.GRUEN, Farbe.GELB, Farbe.BLAU, Farbe.ORANGE]
        b = RaterKI._bewertung_berechnen(rat, code)
        assert b.anzahl_schwarz == 5
        assert b.anzahl_weiss == 0

    def test_alle_falsch_gibt_0_schwarz_0_weiss(self):
        rat = [Farbe.ROT, Farbe.ROT, Farbe.ROT, Farbe.ROT, Farbe.ROT]
        code = [Farbe.BLAU, Farbe.BLAU, Farbe.BLAU, Farbe.BLAU, Farbe.BLAU]
        b = RaterKI._bewertung_berechnen(rat, code)
        assert b.anzahl_schwarz == 0
        assert b.anzahl_weiss == 0

    def test_richtige_farbe_falsche_stelle_gibt_weiss(self):
        rat = [Farbe.ROT, Farbe.GRUEN, Farbe.GELB, Farbe.BLAU, Farbe.ORANGE]
        code = [Farbe.GRUEN, Farbe.ROT, Farbe.GELB, Farbe.BLAU, Farbe.ORANGE]
        b = RaterKI._bewertung_berechnen(rat, code)
        assert b.anzahl_schwarz == 3
        assert b.anzahl_weiss == 2

    def test_mix_schwarz_und_weiss(self):
        rat = [Farbe.ROT, Farbe.GRUEN, Farbe.GELB, Farbe.BLAU, Farbe.ORANGE]
        code = [Farbe.ROT, Farbe.BLAU, Farbe.BLAU, Farbe.GRUEN, Farbe.ORANGE]
        b = RaterKI._bewertung_berechnen(rat, code)
        assert b.anzahl_schwarz == 2
        assert b.anzahl_weiss == 2

    def test_duplikate_im_rat_zaehlt_nicht_doppelt(self):
        rat = [Farbe.ROT, Farbe.ROT, Farbe.ROT, Farbe.ROT, Farbe.ROT]
        code = [Farbe.ROT, Farbe.BLAU, Farbe.BLAU, Farbe.BLAU, Farbe.BLAU]
        b = RaterKI._bewertung_berechnen(rat, code)
        assert b.anzahl_schwarz == 1
        assert b.anzahl_weiss == 0


class TestEntropieBerechnen:
    def test_entropie_ist_nicht_negativ(self):
        ki = RaterKI(FARBEN, CODE_LAENGE)
        kandidat = [Farbe.ROT, Farbe.GRUEN, Farbe.GELB, Farbe.BLAU, Farbe.ORANGE]
        assert ki._entropie_berechnen(kandidat) >= 0.0

    def test_entropie_ist_null_wenn_keine_moeglichen_codes(self):
        ki = RaterKI(FARBEN, CODE_LAENGE)
        ki._noch_moegliche_codes = []
        kandidat = [Farbe.ROT, Farbe.GRUEN, Farbe.GELB, Farbe.BLAU, Farbe.ORANGE]
        assert ki._entropie_berechnen(kandidat) == 0.0


class TestStimmtMitLetzterBewertungUeberein:
    def test_passender_code_gibt_true(self):
        ki = RaterKI(FARBEN, CODE_LAENGE)
        ki._aktueller_rat = [Farbe.ROT, Farbe.ROT, Farbe.ROT, Farbe.ROT, Farbe.ROT]
        ki._letzte_bewertung = Bewertung([Farbe.SCHWARZ], CODE_LAENGE)
        code = [Farbe.ROT, Farbe.BLAU, Farbe.BLAU, Farbe.BLAU, Farbe.BLAU]
        assert ki._stimmt_mit_letzter_bewertung_ueberein(code) is True

    def test_nicht_passender_code_gibt_false(self):
        ki = RaterKI(FARBEN, CODE_LAENGE)
        ki._aktueller_rat = [
            Farbe.ROT,
            Farbe.GRUEN,
            Farbe.GELB,
            Farbe.BLAU,
            Farbe.ORANGE,
        ]
        ki._letzte_bewertung = Bewertung([Farbe.SCHWARZ] * 5, CODE_LAENGE)
        code = [Farbe.BLAU, Farbe.BLAU, Farbe.BLAU, Farbe.BLAU, Farbe.BLAU]
        assert ki._stimmt_mit_letzter_bewertung_ueberein(code) is False


class TestRatenIntegration:
    def test_ki_filtert_nach_bewertung_und_ratet_erneut(self):
        ki = RaterKI(FARBEN, CODE_LAENGE)
        gesamte_codes = len(ki._noch_moegliche_codes)
        ki.raten()
        ki.bewertung_setzen(Bewertung([Farbe.SCHWARZ], CODE_LAENGE))
        ki.raten()
        assert len(ki._noch_moegliche_codes) < gesamte_codes
