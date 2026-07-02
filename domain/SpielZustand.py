from enum import Enum



class SpielZustand(Enum):
    """Definiert alle moeglichen Spielzustaende in denen sich das Spiel befinden kann"""
    HAUPTMENU = "HAUTPMENU"
    IMSPIEL = "IMSPIEL"
    PAUSE = "PAUSE"
    GEWONNEN = "GEWONNEN"
    VERLOREN = "VERLOREN"
    GESCHUMMELT = "GESCHUMMELT"
