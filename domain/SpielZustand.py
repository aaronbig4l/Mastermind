from enum import Enum


# TODO - Doc schreiben
class SpielZustand(Enum):
    HAUPTMENU = 'HAUTPMENU'
    IMSPIEL = 'IMSPIEL'
    PAUSE = 'PAUSE'
    GEWONNEN = 'GEWONNEN'
    VERLOREN = 'VERLOREN'
