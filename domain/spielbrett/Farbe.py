from enum import Enum


class Farbe(Enum):
    """Alle möglichen Farben mit den gespielt werden kann"""

    ROT = 1
    GRUEN = 2
    GELB = 3
    BLAU = 4
    ORANGE = 5
    BRAUN = 6
    WEISS = 7
    SCHWARZ = 8

    @staticmethod
    def hex_to_enum_farben(hex_codes: list[str]) -> list["Farbe"]:
        """Wandelt eine liste hexcodes in eine Liste von Enum Farben

        Args:
            hex_codes: Die zu umwandelnde liste an hexcodes

        Returns:
            Liste an Enum Farben
        """
        hex_to_enum_map = {
            "#ef4444": Farbe.ROT,
            "#22c55e": Farbe.GRUEN,
            "#eab308": Farbe.GELB,
            "#3b82f6": Farbe.BLAU,
            "#f97316": Farbe.ORANGE,
            "#78350f": Farbe.BRAUN,
            "#ffffff": Farbe.WEISS,
            "#000000": Farbe.SCHWARZ,
        }
        return [hex_to_enum_map[hex_code] for hex_code in hex_codes]

    @staticmethod
    def enum_to_hex_farben(farben: list["Farbe"]) -> list[str]:
        """Wandelt eine liste von Enum Farben in eine Liste an hexcodes

        Args:
            farben: Liste an Enum Farben die in hexcodes umgewandelt werden soll

        Returns:
            Liste an hexcodes
        """

        enum_to_hex_map = {
            Farbe.ROT: "#ef4444",
            Farbe.GRUEN: "#22c55e",
            Farbe.GELB: "#eab308",
            Farbe.BLAU: "#3b82f6",
            Farbe.ORANGE: "#f97316",
            Farbe.BRAUN: "#78350f",
            Farbe.WEISS: "#ffffff",
            Farbe.SCHWARZ: "#000000",
        }
        return [enum_to_hex_map[f] for f in farben]
