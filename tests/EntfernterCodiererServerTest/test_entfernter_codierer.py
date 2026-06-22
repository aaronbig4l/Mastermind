import unittest
from adapter.codierer.EntfernterCodierer import EntfernterCodierer
from domain.spielbrett.Code import Code
from domain.spielbrett.Farbe import Farbe


class TestEntfernterCodierer(unittest.TestCase):

    def test_vergleichen(self):
        codierer = EntfernterCodierer("127.0.0.1", 8080, 8, "Aaron", 3)
        codierer.geheim_erstellen()
        code = Code([Farbe.ROT, Farbe.BLAU, Farbe.GELB], 3)
        bewertung = codierer.vergleichen(code, None)
        self.assertEqual(bewertung.anzahl_schwarz, 3)


if __name__ == '__main__':
    unittest.main()