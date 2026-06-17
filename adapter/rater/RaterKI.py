from ports.RaterPort import RaterPort


class RaterKI(RaterPort):

    def __init__(self, farben, code_laenge, ratecode_klasse, bewertung_klasse):
        self._farben = farben
        self._code_laenge = code_laenge
        self._ratecode_klasse = ratecode_klasse
        self._bewertung_klasse = bewertung_klasse
        self._alle_codes = self._alle_kombinationen()
        self._moegliche_codes = self._alle_codes.copy()
        self._rat = None
        self._bewertung = None

    def _alle_kombinationen(self):
        ergebnis = [()]
        for i in range(self._code_laenge):
            neue_liste = []
            for kombi in ergebnis:
                for farbe in self._farben:
                    neue_liste.append(kombi + (farbe,))
            ergebnis = neue_liste
        return ergebnis

    def set_rat(self, rat):
        self._rat = rat

    def set_bewertung(self, bewertung):
        self._bewertung = bewertung

    #-----------------------------------------------------------------------------------

    def _codes_die_passen(self):
        gefilterte = []
        for code in self._moegliche_codes:
            b = self._bewertung_berechnen(self._rat, code)
            if b.anzahlSchwarz == self._bewertung.anzahlSchwarz and b.anzahlWeiss == self._bewertung.anzahlWeiss:
                gefilterte.append(code)
        self._bewertung = None
        return gefilterte

    def _besten_rat_waehlen(self):
        if len(self._moegliche_codes) <= 2:
            return self._moegliche_codes[0]
        return self._minimax()

    def _bewertung_berechnen(self, rat, code):
        schwarz = 0
        for i in range(len(rat)):
            if rat[i] == code[i]:
                schwarz += 1

        rest_r = []
        rest_c = []
        for i in range(len(rat)):
            if rat[i] != code[i]:
                rest_r.append(rat[i])
                rest_c.append(code[i])

        weiss = 0
        for farbe in rest_r:
            if farbe in rest_c:
                weiss += 1
                rest_c.remove(farbe)

        return self._bewertung_klasse(schwarz, weiss)

    def _minimax(self):
        bester_code = None
        bester_wert = 99999

        for kandidat in self._alle_codes:
            gruppen = {}
            for code in self._moegliche_codes:
                b = self._bewertung_berechnen(kandidat, code)
                schluessel = (b.anzahlSchwarz, b.anzahlWeiss)
                if schluessel not in gruppen:
                    gruppen[schluessel] = 0
                gruppen[schluessel] = gruppen[schluessel] + 1

            schlechtester = 0
            for anzahl in gruppen.values():
                if anzahl > schlechtester:
                    schlechtester = anzahl

            if schlechtester < bester_wert:
                bester_wert = schlechtester
                bester_code = kandidat
            elif schlechtester == bester_wert and kandidat in self._moegliche_codes and bester_code not in self._moegliche_codes:
                bester_code = kandidat

        return bester_code

    #----------------------------------------------------------------------------------

    def raten(self):
        if self._bewertung is not None:
            self._moegliche_codes = self._codes_die_passen()

        naechster_rat = self._besten_rat_waehlen()
        self._rat = tuple(naechster_rat)
        return self._ratecode_klasse(list(naechster_rat))
