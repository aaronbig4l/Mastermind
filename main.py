# main.py
from src.adapter.ui.UIController import UIController


def main():
    ui_controller = UIController(ausgabe=True)
    ui_controller.zeige_hauptmenue()


if __name__ == "__main__":
    main()