import ctypes
import tkinter as tk
import os
from pathlib import Path


class UIView:

    # TODO ZEITLIMIT IN SEKUNDEN!

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Super Superhirn Game")
        self.root.geometry("450x500")
        self.root.configure(bg="#cbd5e1")

        current_file_path = Path(__file__).resolve()
        font_path = current_file_path.parent / 'fonts' / 'PressStart2P-Regular.ttf'

        font_name = "Courier New"

        icon_path = current_file_path.parent / 'icons' / 'mastermind_app_icon.ico'

        if icon_path.exists():
            self.root.iconbitmap(icon_path)

        if font_path.exists():
            try:
                font_path_str = os.fspath(font_path)
                fr_private = 0x10
                ctypes.windll.gdi32.AddFontResourceExW(font_path_str, fr_private, 0)
                font_name = "Press Start 2P"
                print("ERFOLG: Retro-Schriftart wurde erfolgreich in das System geladen!")
            except Exception as e:
                print(f"FEHLER: Schriftart konnte nicht geladen werden. Windows-Fehler: {e}")
        else:
            print(f"WARNUNG: Schriftart-Datei wurde unter dem folgenden Pfad NICHT GEFUNDEN:\n{font_path}")

        self.pixel_font_title = (font_name, 14, "bold")
        self.pixel_font_btn = (font_name, 10, "bold")

        # BUTTON CLASS VAR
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

        # BACK BUTTON CLASS VAR
        self.back_btn_style = self.btn_style.copy()
        self.back_btn_style["bg"] = "#b91c1c"
        self.back_btn_style["activebackground"] = "#991b1b"

        # SPIELEN BUTTON CLASS VAR
        self.spielen_btn_style = self.btn_style.copy()
        self.spielen_btn_style["bg"] = "#2dbf13"
        self.spielen_btn_style["activebackground"] = "#228a0f"

        #  ARROW BUTTON-STIL
        self.arrow_btn_style = {
            "bg": "#d9a74a",
            "fg": "#ffffff",
            "font": (font_name, 8, "bold"),
            "bd": 2,
            "relief": "raised",
            "width": 3,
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

        btn_rater = tk.Button(self.main_frame, text="START SPIEL - RATER", command=on_rater_click_callback,
                              **self.btn_style)
        btn_rater.pack(fill='x', padx=25, pady=8, ipady=10)

        btn_codierer = tk.Button(self.main_frame, text="START SPIEL - CODIERER", command=on_codierer_click_callback,
                                 **self.btn_style)
        btn_codierer.pack(fill='x', padx=25, pady=8, ipady=10)

        btn_zuschauer = tk.Button(self.main_frame, text="PC VS PC (ZUSCHAUER)", command=on_zuschauer_click_callback,
                                  **self.btn_style)
        btn_zuschauer.pack(fill='x', padx=25, pady=8, ipady=10)

    def render_modus_auswahl_rater(self, on_back_click_callback, on_zeitlimit_modus_click_callback, on_standard_modus_click_callback):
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

        btn_standard = tk.Button(self.main_frame, text="STANDARD", command=on_standard_modus_click_callback, **self.btn_style)
        btn_standard.pack(fill='x', padx=25, pady=6, ipady=10)

        btn_zeitlimit = tk.Button(self.main_frame, text="ZEITLIMIT", command=on_zeitlimit_modus_click_callback, **self.btn_style)
        btn_zeitlimit.pack(fill='x', padx=25, pady=6, ipady=10)

        btn_feedback = tk.Button(self.main_frame, text="VERZÖGERTES FEEDBACK", **self.btn_style)
        btn_feedback.pack(fill='x', padx=25, pady=6, ipady=10)

        btn_back = tk.Button(self.main_frame, text="ZURÜCK", command=on_back_click_callback, **self.back_btn_style)
        btn_back.pack(fill='x', padx=25, pady=(20, 6), ipady=10)

    def render_modus_auswahl_codierer(self, on_back_click_callback, on_zeitlimit_modus_click_callback):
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

        btn_zeitlimit = tk.Button(self.main_frame, text="ZEITLIMIT", command=on_zeitlimit_modus_click_callback, **self.btn_style)
        btn_zeitlimit.pack(fill='x', padx=25, pady=6, ipady=10)

        btn_feedback = tk.Button(self.main_frame, text="VERZÖGERTES FEEDBACK", **self.btn_style)
        btn_feedback.pack(fill='x', padx=25, pady=6, ipady=10)

        btn_back = tk.Button(self.main_frame, text="ZURÜCK", command=on_back_click_callback, **self.back_btn_style)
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

        btn_back = tk.Button(self.main_frame, text="ZURÜCK", command=on_back_click_callback, **self.back_btn_style)
        btn_back.pack(fill='x', padx=25, pady=(20, 6), ipady=10)

    def render_zeitlimit_screen(self, rolle_text, on_back_click_callback):
        if self.main_frame:
            self.main_frame.destroy()

        self.main_frame = tk.Frame(self.root, bg="#64748b", bd=2, relief="groove")
        self.main_frame.pack(padx=20, pady=20, fill="both", expand=True)

        title_label = tk.Label(
            self.main_frame,
            text=f"ZEITLIMIT\n({rolle_text.upper()})",
            font=self.pixel_font_title,
            bg="#64748b",
            fg="#0f172a"
        )
        title_label.pack(pady=(25, 20))

        self.zeit_var = tk.IntVar(value=3)

        counter_container = tk.Frame(self.main_frame, bg="#64748b")
        counter_container.pack(pady=30)

        entry_zeit = tk.Entry(
            counter_container,
            textvariable=self.zeit_var,
            font=(self.pixel_font_btn[0], 16, "bold"),
            width=5,
            justify="center",
            bd=3,
            relief="sunken",
            bg="#cbd5e1",
            fg="#0f172a",
            state="readonly"
        )
        entry_zeit.pack(side="left", padx=10, ipady=5)

        arrow_container = tk.Frame(counter_container, bg="#64748b")
        arrow_container.pack(side="left")

        def _increase_time():
            current = self.zeit_var.get()
            if current < 60:
                self.zeit_var.set(current + 1)

        def _decrease_time():
            current = self.zeit_var.get()
            if current > 1:
                self.zeit_var.set(current - 1)

        btn_up = tk.Button(arrow_container, text="▲", command=_increase_time, **self.arrow_btn_style)
        btn_up.pack(side="top", pady=(0, 2))

        btn_down = tk.Button(arrow_container, text="▼", command=_decrease_time, **self.arrow_btn_style)
        btn_down.pack(side="bottom", pady=(2, 0))

        sekunden_label = tk.Label(
            counter_container,
            text="SEK.",
            font=self.pixel_font_btn,
            bg="#64748b",
            fg="#0f172a"
        )
        sekunden_label.pack(side="left", padx=10)

        button_container = tk.Frame(self.main_frame, bg="#64748b")
        button_container.pack(fill='x', padx=25, pady=(20, 6), side="bottom")

        btn_back = tk.Button(button_container, text="ZURÜCK", command=on_back_click_callback, **self.back_btn_style)
        btn_back.pack(side="left", fill="x", expand=True, padx=(0, 10), ipady=10)

        btn_spielen = tk.Button(button_container, text="SPIELEN", **self.spielen_btn_style)
        btn_spielen.pack(side="right", fill="x", expand=True, padx=(10, 0), ipady=10)

    def render_spielfeld_rater(self):
        # Parametre olarak modus verilebilir, eger zeitlimit varsa saat render lanir. yoksa normal acilir. verz feedback icin de aynisi gecerli,
        # bu sayede bir tane method da halledebilirim.
        pass