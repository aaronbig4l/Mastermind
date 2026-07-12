import requests

from application.exceptions.netzwerk_verbindungs_fehler import NetzwerkVerbindungsFehler
from domain.spielbrett.Bewertung import Bewertung
from domain.spielbrett.Ratecode import Ratecode
from domain.spielbrett.Geheimcode import Geheimcode
from ports.CodiererPort import CodiererPort


class EntfernterCodierer(CodiererPort):
    """Stellt einen entfernten Codierer da der übers Netz spielt."""

    def __init__(
        self,
        ip: str,
        port: int,
        anzahl_farben: int,
        spieler_id: str,
        anzahl_positionen: int,
    ):
        """Initialisiert den entfernten Codierer

        Args:
            ip: Die Ipv4 Adresse zu der man sich verbinden soll
            port: Der Port der zu verbinden Anwendung
            anzahl_farben: Wie viele Farben gibt es im Spiel
            spieler_id: Die ID des Spielers
            anzahl_positionen: Wie viele Ffarbpositionen es im Code gibt
        """
        self.url = f"http://{ip}:{port}"
        self.game_id = 0
        self.spieler_id = spieler_id
        self.anzahl_farben = anzahl_farben
        self.anzahl_positionen = anzahl_positionen

    def geheim_erstellen(self):
        """Erstellt kein Geheimcode da er nicht vom Entfernten Codierer übergeben wird.

        Returns:
            None
        """
        self._spiel_init(self.anzahl_positionen)
        return None

    def vergleichen(self, ratecode: Ratecode, geheimcode: Geheimcode) -> Bewertung:
        """

        Args:
            ratecode: Der Ratecode vom Rater
            geheimcode: Der Geheimcode, der vom Rater zu erraten ist. Kann None sein da er nicht gesetzt wird.

        Returns:
            Bewertung des Ratecodes aus der JSON gelesen
        """
        try:
            daten = {
                "gameid": self.game_id,
                "gamerid": self.spieler_id,
                "positions": self.anzahl_positionen,
                "colors": self.anzahl_farben,
                "value": ratecode.to_string(),
            }
            response = requests.post(url=self.url, json=daten, timeout=10)
            response.raise_for_status()
            return Bewertung.from_string(response.json()["value"])
        except requests.exceptions.ConnectionError:
            raise NetzwerkVerbindungsFehler("Verbindung fehlgeschlagen.")
        except requests.exceptions.Timeout:
            raise NetzwerkVerbindungsFehler("Timeout nach 10s.")
        except requests.exceptions.HTTPError as e:
            raise NetzwerkVerbindungsFehler(f"HTTP {e.response.status_code}")
        except Exception as e:
            raise NetzwerkVerbindungsFehler(
                f"Kommunikation mit Server fehlgeschlagen: {e}"
            ) from e

    def _spiel_init(self, positions: int):
        """Initialisiert das Spiel

        Args:
            positions: Die Anzahl der Positionen des Ratecodes und Codierers
        """
        try:
            daten = {
                "gameid": 0,
                "gamerid": self.spieler_id,
                "positions": positions,
                "colors": self.anzahl_farben,
                "value": "",
            }
            response = requests.post(url=self.url, json=daten, timeout=10)
            self.game_id = response.json()["gameid"]
        except Exception as e:
            raise NetzwerkVerbindungsFehler(
                f"Spiel-Initialisierung fehlgeschlagen: {e}"
            ) from e
