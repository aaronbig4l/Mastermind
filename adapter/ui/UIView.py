import ctypes
import tkinter as tk
import os
from pathlib import Path

class UIView:

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Super Superhirn Game")
        self.root.geometry("450x500")
        self.root.configure(bg="#cbd5e1")

        current_file_path = Path(__file__).resolve()
        font_path = current_file_path.parent / 'fonts' / 'PressStart2P-Regular.ttf'

        font_name = "Courier New"

        if font_path.exists():
            try:
                font_path_str = os.fspath(font_path)
                FR_PRIVATE = 0x10
                ctypes.windll.gdi32.AddFontResourceExW(font_path_str, FR_PRIVATE, 0)
                font_name = "Press Start 2P"
                print("ERFOLG: Retro-Schriftart wurde erfolgreich in das System geladen!")
            except Exception as e:
                print(f"FEHLER: Schriftart konnte nicht geladen werden. Windows-Fehler: {e}")
        else:
            print(f"WARNUNG: Schriftart-Datei wurde unter dem folgenden Pfad NICHT GEFUNDEN:\n{font_path}")

        self.pixel_font_title = (font_name, 14, "bold")
        self.pixel_font_btn = (font_name, 10, "bold")

        self.btn_style = {
            "bg": "#d9a74a",
            "fg": "#ffffff",
            "font": self.pixel_font_btn,
            "height": 2,
            "bd": 2,
            "relief": "raised",
            "wraplength": 0,
            "activebackground": "#b8862b",
            "activeforeground": "#ffffff"
        }

        self.main_frame = None

    def render_hauptmenue(self, on_rater_click_callback, on_codierer_click_callback,
                          on_zuschauer_click_callback, on_spiel_forsetzen_click_callback):
        if self.main_frame:
            self.main_frame.destroy()

        self.main_frame = tk.Frame(self.root, bg="#64748b", bd=2, relief="groove")
        self.main_frame.pack(padx=20, pady=20, fill="both", expand=True)

        # TITLE
        title_label = tk.Label(
            self.main_frame,
            text="SUPER SUPERHIRN\nGAME",
            font=self.pixel_font_title,
            bg="#64748b",
            fg="#0f172a"
        )
        title_label.pack(pady=(25, 25))

        # BUTTONS
        btn_fortsetzen = tk.Button(self.main_frame, text="SPIEL FORTSETZEN", state="disabled", **self.btn_style)
        btn_fortsetzen.pack(fill='x', padx=25, pady=8, ipady=10)

        btn_rater = tk.Button(self.main_frame, text="START SPIEL - RATER", command=on_rater_click_callback, **self.btn_style)
        btn_rater.pack(fill='x', padx=25, pady=8, ipady=10)

        btn_codierer = tk.Button(self.main_frame, text="START SPIEL - CODIERER", command=on_codierer_click_callback,
                                 **self.btn_style)
        btn_codierer.pack(fill='x', padx=25, pady=8, ipady=10)

        btn_zuschauer = tk.Button(self.main_frame, text="PC VS PC (ZUSCHAUER)", command=on_zuschauer_click_callback,
                                  **self.btn_style)
        btn_zuschauer.pack(fill='x', padx=25, pady=8, ipady=10)

    def render_modus_auswahl_rater(self, on_back_click_callback):
        if self.main_frame:
            self.main_frame.destroy()

        self.main_frame = tk.Frame(self.root, bg="#64748b", bd=2, relief="groove")
        self.main_frame.pack(padx=20, pady=20, fill="both", expand=True)

        title_label = tk.Label(
            self.main_frame,
            text="WÄHLE MODUS\n(RATER)",
            font=self.pixel_font_title,
            bg="#64748b",
            fg="#0f172a"
        )
        title_label.pack(pady=(25, 20))

        btn_standard = tk.Button(self.main_frame, text="STANDARD", **self.btn_style)
        btn_standard.pack(fill='x', padx=25, pady=6, ipady=10)

        btn_zeitlimit = tk.Button(self.main_frame, text="ZEITLIMIT", **self.btn_style)
        btn_zeitlimit.pack(fill='x', padx=25, pady=6, ipady=10)

        btn_feedback = tk.Button(self.main_frame, text="VERZÖGERTES FEEDBACK", **self.btn_style)
        btn_feedback.pack(fill='x', padx=25, pady=6, ipady=10)

        back_btn_style = self.btn_style.copy()
        back_btn_style["bg"] = "#b91c1c"
        back_btn_style["activebackground"] = "#991b1b"

        btn_back = tk.Button(
            self.main_frame,
            text="ZURÜCK",
            command=on_back_click_callback,
            **back_btn_style
        )
        btn_back.pack(fill='x', padx=25, pady=(20, 6), ipady=10)

    def render_modus_auswahl_codierer(self, on_back_click_callback):
        if self.main_frame:
            self.main_frame.destroy()

        self.main_frame = tk.Frame(self.root, bg="#64748b", bd=2, relief="groove")
        self.main_frame.pack(padx=20, pady=20, fill="both", expand=True)

        title_label = tk.Label(
            self.main_frame,
            text="WÄHLE MODUS\n(CODIERER)",
            font=self.pixel_font_title,
            bg="#64748b",
            fg="#0f172a"
        )
        title_label.pack(pady=(25, 20))

        btn_standard = tk.Button(self.main_frame, text="STANDARD", **self.btn_style)
        btn_standard.pack(fill='x', padx=25, pady=6, ipady=10)

        btn_zeitlimit = tk.Button(self.main_frame, text="ZEITLIMIT", **self.btn_style)
        btn_zeitlimit.pack(fill='x', padx=25, pady=6, ipady=10)

        btn_feedback = tk.Button(self.main_frame, text="VERZÖGERTES FEEDBACK", **self.btn_style)
        btn_feedback.pack(fill='x', padx=25, pady=6, ipady=10)

        back_btn_style = self.btn_style.copy()
        back_btn_style["bg"] = "#b91c1c"
        back_btn_style["activebackground"] = "#991b1b"

        btn_back = tk.Button(
            self.main_frame,
            text="ZURÜCK",
            command=on_back_click_callback,
            **back_btn_style
        )
        btn_back.pack(fill='x', padx=25, pady=(20, 6), ipady=10)

    def render_modus_auswahl_zuschauer(self, on_back_click_callback):
        if self.main_frame:
            self.main_frame.destroy()

        self.main_frame = tk.Frame(self.root, bg="#64748b", bd=2, relief="groove")
        self.main_frame.pack(padx=20, pady=20, fill="both", expand=True)

        title_label = tk.Label(
            self.main_frame,
            text="WÄHLE MODUS\n(ZUSCHAUER)",
            font=self.pixel_font_title,
            bg="#64748b",
            fg="#0f172a"
        )
        title_label.pack(pady=(25, 20))

        btn_standard = tk.Button(self.main_frame, text="STANDARD", **self.btn_style)
        btn_standard.pack(fill='x', padx=25, pady=6, ipady=10)

        btn_zeitlimit = tk.Button(self.main_frame, text="ZEITLIMIT", **self.btn_style)
        btn_zeitlimit.pack(fill='x', padx=25, pady=6, ipady=10)

        btn_feedback = tk.Button(self.main_frame, text="VERZÖGERTES FEEDBACK", **self.btn_style)
        btn_feedback.pack(fill='x', padx=25, pady=6, ipady=10)

        back_btn_style = self.btn_style.copy()
        back_btn_style["bg"] = "#b91c1c"
        back_btn_style["activebackground"] = "#991b1b"

        btn_back = tk.Button(
            self.main_frame,
            text="ZURÜCK",
            command=on_back_click_callback,
            **back_btn_style
        )
        btn_back.pack(fill='x', padx=25, pady=(20, 6), ipady=10)
