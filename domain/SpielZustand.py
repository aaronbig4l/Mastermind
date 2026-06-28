from enum import Enum


# Definiert alle moeglichen Spielzustaende in denen sich das Spiel befinden kann
class SpielZustand(Enum):
    HAUPTMENU = 'HAUTPMENU'
    IMSPIEL = 'IMSPIEL'
    PAUSE = 'PAUSE'
    GEWONNEN = 'GEWONNEN'
    VERLOREN = 'VERLOREN'
    ABGEBROCHEN = 'ABGEBROCHEN'
