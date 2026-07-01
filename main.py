# main.py
from adapter.ui.UIController import UIController


def main():
    ui_controller = UIController()
    ui_controller.zeige_hauptmenue()
    ui_controller.view.root.mainloop()


if __name__ == "__main__":
    main()
