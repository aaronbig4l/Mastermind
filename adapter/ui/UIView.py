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

        # ZURÜCK BUTTON CLASS VAR
        self.back_btn_style = self.btn_style.copy()
        self.back_btn_style["bg"] = "#b91c1c"
        self.back_btn_style["activebackground"] = "#991b1b"

        # SPIELEN BUTTON CLASS VAR
        self.spielen_btn_style = self.btn_style.copy()
        self.spielen_btn_style["bg"] = "#2dbf13"
        self.spielen_btn_style["activebackground"] = "#228a0f"

        # ARROW BUTTON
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

        #self.root.geometry("450x500")
        #self.root.resizable(True, True)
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

    def render_modus_auswahl_rater(self, on_back_click_callback, on_zeitlimit_modus_click_callback,
                                   on_standard_modus_click_callback, on_feedback_modus_click_callback):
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

        btn_standard = tk.Button(self.main_frame, text="STANDARD", command=on_standard_modus_click_callback,
                                 **self.btn_style)
        btn_standard.pack(fill='x', padx=25, pady=6, ipady=10)

        btn_zeitlimit = tk.Button(self.main_frame, text="ZEITLIMIT", command=on_zeitlimit_modus_click_callback,
                                  **self.btn_style)
        btn_zeitlimit.pack(fill='x', padx=25, pady=6, ipady=10)

        btn_feedback = tk.Button(self.main_frame, text="VERZÖGERTES FEEDBACK", command=on_feedback_modus_click_callback,
                                 **self.btn_style)
        btn_feedback.pack(fill='x', padx=25, pady=6, ipady=10)

        btn_back = tk.Button(self.main_frame, text="ZURÜCK", command=on_back_click_callback, **self.back_btn_style)
        btn_back.pack(fill='x', padx=25, pady=(20, 6), ipady=10)

    def render_modus_auswahl_codierer(self, on_back_click_callback, on_zeitlimit_modus_click_callback,
                                      on_standard_modus_click_callback, on_feedback_modus_click_callback):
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

        btn_standard = tk.Button(self.main_frame, text="STANDARD", command=on_standard_modus_click_callback,
                                 **self.btn_style)
        btn_standard.pack(fill='x', padx=25, pady=6, ipady=10)

        btn_zeitlimit = tk.Button(self.main_frame, text="ZEITLIMIT", command=on_zeitlimit_modus_click_callback,
                                  **self.btn_style)
        btn_zeitlimit.pack(fill='x', padx=25, pady=6, ipady=10)

        btn_feedback = tk.Button(self.main_frame, text="VERZÖGERTES FEEDBACK", command=on_feedback_modus_click_callback,
                                 **self.btn_style)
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

    def render_zeitlimit_screen(self, rolle_text, on_spielen_click_callback, on_back_click_callback):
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

        btn_spielen = tk.Button(
            button_container,
            text="SPIELEN",
            command=lambda: on_spielen_click_callback(self.zeit_var.get()),
            **self.spielen_btn_style
        )
        btn_spielen.pack(side="right", fill="x", expand=True, padx=(10, 0), ipady=10)

    def render_spielfeld_rater(
            self,
            modus: str,
            on_back_zum_menu_click_callback,
            on_color_click_callback,
            on_confirm_click_callback,
            initial_time: int | None = None
    ):
        if self.main_frame:
            self.main_frame.destroy()

        self.root.geometry("530x550")

        self.main_frame = tk.Frame(self.root, bg="#cbd5e1", bd=0)
        self.main_frame.pack(padx=10, pady=10, fill="both", expand=True)

        board_frame = tk.Frame(self.main_frame, bg="#cbd5e1")
        board_frame.pack(fill="both", expand=True, pady=(0, 10))

        row_count = 10
        row_height = 30
        row_pady = 3
        right_panel_width = 170

        left_board = tk.Frame(
            board_frame,
            bg="#64748b",
            bd=2,
            relief="groove",
            padx=10,
            pady=10
        )
        left_board.pack(side="left", fill="both", expand=True, padx=5)

        for _ in range(row_count):
            row_frame = tk.Frame(
                left_board,
                bg="#94a3b8",
                height=row_height,
                bd=1,
                relief="sunken"
            )
            row_frame.pack(fill="x", pady=row_pady)
            row_frame.pack_propagate(False)

        active_row = tk.Frame(
            left_board,
            bg="#94a3b8",
            bd=1,
            relief="raised",
            padx=5,
            pady=4
        )
        active_row.pack(fill="x", pady=(15, 0))

        self.active_slots = []

        for _ in range(5):
            slot_canvas = tk.Canvas(
                active_row,
                width=40,
                height=40,
                bg="#94a3b8",
                highlightthickness=0
            )

            circle = slot_canvas.create_oval(
                4, 4, 36, 36,
                fill="#cbd5e1",
                outline="#64748b",
                width=2
            )

            slot_canvas.pack(side="left", padx=5, pady=3)

            self.active_slots.append(
                (slot_canvas, circle)
            )

        self.btn_confirm = tk.Button(
            active_row,
            text="➔",
            command=on_confirm_click_callback,
            state="disabled",
            font=("Courier New", 12, "bold"),
            bg="#1e293b",
            fg="#ffffff",
            disabledforeground="#94a3b8",
            activebackground="#0f172a",
            activeforeground="#ffffff",
            width=3,
            height=1,
            bd=1,
            relief="raised"
        )
        self.btn_confirm.pack(side="right", padx=4, pady=4)

        right_board = tk.Frame(
            board_frame,
            bg="#94a3b8",
            bd=2,
            relief="groove",
            width=right_panel_width,
            padx=8,
            pady=10
        )
        right_board.pack(side="right", fill="both")
        right_board.pack_propagate(False)

        for _ in range(row_count):
            feedback_row = tk.Frame(
                right_board,
                bg="#94a3b8",
                height=row_height
            )
            feedback_row.pack(fill="x", pady=row_pady)
            feedback_row.pack_propagate(False)

            center_dots_frame = tk.Frame(feedback_row, bg="#94a3b8")
            center_dots_frame.pack(expand=True)

            for _ in range(5):
                hole = tk.Label(
                    center_dots_frame,
                    text="•",
                    font=("Courier New", 12, "bold"),
                    fg="#cbd5e1",
                    bg="#94a3b8"
                )
                hole.pack(side="left", padx=3)

        if modus == "Zeitlimit":

            info_frame = tk.Frame(
                right_board,
                bg="#64748b",
                bd=2,
                relief="groove"
            )
            info_frame.pack(side="bottom", fill="x", pady=(15, 5))

            tk.Label(
                info_frame,
                text="ZEITLIMIT:",
                font=("Courier New", 8, "bold"),
                bg="#64748b",
                fg="#ffffff"
            ).pack(pady=(4, 0))

            self.lbl_timer = tk.Label(
                info_frame,
                text=str(initial_time),
                font=("Courier New", 18, "bold"),
                bg="#64748b",
                fg="#f59e0b"
            )
            self.lbl_timer.pack(pady=(0, 4))

        elif modus == "Standard":

            info_frame = tk.Frame(
                right_board,
                bg="#64748b",
                bd=2,
                relief="groove"
            )
            info_frame.pack(side="bottom", fill="x", pady=(15, 5))

            tk.Label(
                info_frame,
                text="STANDARD\nMODUS",
                font=("Courier New", 10, "bold"),
                bg="#64748b",
                fg="#ffffff",
                justify="center"
            ).pack(pady=8)

        elif modus == "Feedback":

            info_frame = tk.Frame(
                right_board,
                bg="#64748b",
                bd=2,
                relief="groove"
            )
            info_frame.pack(side="bottom", fill="x", pady=(15, 5))

            tk.Label(
                info_frame,
                text="FEEDBACK\nMODUS",
                font=("Courier New", 10, "bold"),
                bg="#64748b",
                fg="#ffffff",
                justify="center"
            ).pack(pady=8)
        bottom_frame = tk.Frame(self.main_frame, bg="#cbd5e1")
        bottom_frame.pack(fill="x", side="bottom")

        color_palette_frame = tk.Frame(
            bottom_frame,
            bg="#64748b",
            bd=2,
            relief="groove",
            padx=10,
            pady=12
        )
        color_palette_frame.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 5)
        )

        colors = [
            "#ef4444",
            "#22c55e",
            "#eab308",
            "#3b82f6",
            "#f97316",
            "#78350f",
            "#ffffff",
            "#000000"
        ]

        for color in colors:
            color_btn = tk.Button(
                color_palette_frame,
                bg=color,
                width=2,
                height=1,
                bd=2,
                relief="raised",
                activebackground=color,
                command=lambda c=color: on_color_click_callback(c)
            )
            color_btn.pack(side="left", padx=4, expand=True)

        control_center_frame = tk.Frame(
            bottom_frame,
            bg="#64748b",
            bd=2,
            relief="groove",
            width=right_panel_width,
            padx=5,
            pady=5
        )
        control_center_frame.pack(side="right", fill="both")
        control_center_frame.pack_propagate(False)

        btn_return = tk.Button(
            control_center_frame,
            text="ZUM HAUPTMENÜ\nZURÜCKKEHREN",
            command=on_back_zum_menu_click_callback,
            font=(self.pixel_font_btn[0], 6, "bold"),
            bg="#b91c1c",
            fg="#ffffff",
            activebackground="#991b1b",
            activeforeground="#ffffff",
            bd=2,
            relief="raised"
        )
        btn_return.pack(fill="both", expand=True, ipady=12)

    def render_spielfeld_codierer(
            self,
            modus: str,
            geheimcode,
            on_back_zum_menu_click_callback,
    ):
        if self.main_frame:
            self.main_frame.destroy()

        self.root.geometry("530x550")

        self.main_frame = tk.Frame(self.root, bg="#cbd5e1", bd=0)
        self.main_frame.pack(padx=10, pady=10, fill="both", expand=True)

        board_frame = tk.Frame(self.main_frame, bg="#cbd5e1")
        board_frame.pack(fill="both", expand=True, pady=(0, 10))

        row_count = 10
        row_height = 30
        row_pady = 3
        right_panel_width = 170

        left_board = tk.Frame(
            board_frame,
            bg="#64748b",
            bd=2,
            relief="groove",
            padx=10,
            pady=10
        )
        left_board.pack(side="left", fill="both", expand=True, padx=5)

        for _ in range(row_count):
            row_frame = tk.Frame(
                left_board,
                bg="#94a3b8",
                height=row_height,
                bd=1,
                relief="sunken"
            )
            row_frame.pack(fill="x", pady=row_pady)
            row_frame.pack_propagate(False)

        right_board = tk.Frame(
            board_frame,
            bg="#94a3b8",
            bd=2,
            relief="groove",
            width=right_panel_width,
            padx=8,
            pady=10
        )
        right_board.pack(side="right", fill="both")
        right_board.pack_propagate(False)

        for _ in range(row_count):
            feedback_row = tk.Frame(
                right_board,
                bg="#94a3b8",
                height=row_height
            )
            feedback_row.pack(fill="x", pady=row_pady)
            feedback_row.pack_propagate(False)

            center_dots_frame = tk.Frame(feedback_row, bg="#94a3b8")
            center_dots_frame.pack(expand=True)

            for _ in range(5):
                hole = tk.Label(
                    center_dots_frame,
                    text="•",
                    font=("Courier New", 12, "bold"),
                    fg="#cbd5e1",
                    bg="#94a3b8"
                )
                hole.pack(side="left", padx=3)

        if modus == "Zeitlimit":

            info_frame = tk.Frame(
                right_board,
                bg="#64748b",
                bd=2,
                relief="groove"
            )
            info_frame.pack(side="bottom", fill="x", pady=(15, 5))

            tk.Label(
                info_frame,
                text="ZEITLIMIT:",
                font=("Courier New", 8, "bold"),
                bg="#64748b",
                fg="#ffffff"
            ).pack(pady=(4, 0))

            self.lbl_timer = tk.Label(
                info_frame,
                text="60",
                font=("Courier New", 18, "bold"),
                bg="#64748b",
                fg="#ef4444"
            )
            self.lbl_timer.pack(pady=(0, 4))

        elif modus == "Standard":

            info_frame = tk.Frame(
                right_board,
                bg="#64748b",
                bd=2,
                relief="groove"
            )
            info_frame.pack(side="bottom", fill="x", pady=(15, 5))

            tk.Label(
                info_frame,
                text="STANDARD\nMODUS",
                font=("Courier New", 10, "bold"),
                bg="#64748b",
                fg="#ffffff",
                justify="center"
            ).pack(pady=8)

        elif modus == "Feedback":

            info_frame = tk.Frame(
                right_board,
                bg="#64748b",
                bd=2,
                relief="groove"
            )
            info_frame.pack(side="bottom", fill="x", pady=(15, 5))

            tk.Label(
                info_frame,
                text="FEEDBACK\nMODUS",
                font=("Courier New", 10, "bold"),
                bg="#64748b",
                fg="#ffffff",
                justify="center"
            ).pack(pady=8)
        bottom_frame = tk.Frame(self.main_frame, bg="#cbd5e1")
        bottom_frame.pack(fill="x", side="bottom")

        color_palette_frame = tk.Frame(
            bottom_frame,
            bg="#64748b",
            bd=2,
            relief="groove",
            padx=10,
            pady=12
        )
        color_palette_frame.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 5)
        )

        tk.Label(
            color_palette_frame,
            text="CODE:",
            font=(self.pixel_font_btn[0], 8, "bold"),
            bg="#64748b",
            fg="#ffffff"
        ).pack(side="left", padx=(0, 8))

        colors = geheimcode

        for color in colors:
            code_canvas = tk.Canvas(
                color_palette_frame,
                width=40,
                height=40,
                bg="#64748b",
                highlightthickness=0
            )
            code_canvas.create_oval(
                4, 4, 36, 36,
                fill=color,
                outline="#0f172a",
                width=2
            )
            code_canvas.pack(side="left", padx=5, expand=True)

        control_center_frame = tk.Frame(
            bottom_frame,
            bg="#64748b",
            bd=2,
            relief="groove",
            width=right_panel_width,
            padx=5,
            pady=5
        )
        control_center_frame.pack(side="right", fill="both")
        control_center_frame.pack_propagate(False)

        btn_return = tk.Button(
            control_center_frame,
            text="ZUM HAUPTMENÜ\nZURÜCKKEHREN",
            command=on_back_zum_menu_click_callback,
            font=(self.pixel_font_btn[0], 6, "bold"),
            bg="#b91c1c",
            fg="#ffffff",
            activebackground="#991b1b",
            activeforeground="#ffffff",
            bd=2,
            relief="raised"
        )
        btn_return.pack(fill="both", expand=True, ipady=12)

    def render_set_geheimcode_screen(
            self,
            modus: str,
            on_back_click_callback,
            on_ok_click_callback
    ):
        if self.main_frame:
            self.main_frame.destroy()

        self.root.geometry("450x510")

        self.main_frame = tk.Frame(self.root, bg="#64748b", bd=2, relief="groove")
        self.main_frame.pack(padx=20, pady=20, fill="both", expand=True)

        tk.Label(
            self.main_frame,
            text=f"GEHEIMCODE\nFESTLEGEN!\nModus:({modus.upper()})",
            font=self.pixel_font_title,
            bg="#64748b",
            fg="#0f172a",
            justify="center"
        ).pack(pady=(25, 20))

        selected_colors = []
        slot_items = []

        slots_frame = tk.Frame(self.main_frame, bg="#64748b")
        slots_frame.pack(pady=(10, 25))

        for _ in range(5):
            canvas = tk.Canvas(
                slots_frame,
                width=50,
                height=50,
                bg="#64748b",
                highlightthickness=0
            )
            circle = canvas.create_oval(
                5, 5, 41, 41,
                fill="#cbd5e1",
                outline="#0f172a",
                width=2
            )
            canvas.pack(side="left", padx=6)
            slot_items.append((canvas, circle))


        def _update_slots():
            for index, (canvas, circle) in enumerate(slot_items):
                fill_color = selected_colors[index] if index < len(selected_colors) else "#cbd5e1"
                canvas.itemconfig(circle, fill=fill_color)

            btn_ok.config(state="normal" if len(selected_colors) == 5 else "disabled")

        def _add_color(color):
            if len(selected_colors) < 5:
                selected_colors.append(color)
                _update_slots()

        def _remove_last_color():
            if selected_colors:
                selected_colors.pop()
                _update_slots()

        palette_frame = tk.Frame(self.main_frame, bg="#64748b")
        palette_frame.pack(pady=10)

        colors = [
            "#ef4444",
            "#22c55e",
            "#eab308",
            "#3b82f6",
            "#f97316",
            "#78350f",
            "#ffffff",
            "#000000"
        ]

        for color in colors:
            color_btn = tk.Button(
                palette_frame,
                bg=color,
                width=4,
                height=2,
                bd=2,
                relief="raised",
                activebackground=color,
                command=lambda c=color: _add_color(c)
            )
            color_btn.pack(side="left", padx=4)

        btn_delete = tk.Button(
            self.main_frame,
            text="LÖSCHEN",
            command=_remove_last_color,
            **self.btn_style
        )
        btn_delete.pack(fill="x", padx=25, pady=(20, 6), ipady=8)

        button_container = tk.Frame(self.main_frame, bg="#64748b")
        button_container.pack(fill="x", padx=25, pady=(20, 6), side="bottom")

        btn_back = tk.Button(
            button_container,
            text="ZURÜCK",
            command=on_back_click_callback,
            **self.back_btn_style
        )
        btn_back.pack(side="left", fill="x", expand=True, padx=(0, 10), ipady=10)

        btn_ok = tk.Button(
            button_container,
            text="SPIELEN",
            command=lambda: on_ok_click_callback(selected_colors),
            state="disabled",
            **self.spielen_btn_style
        )
        btn_ok.pack(side="right", fill="x", expand=True, padx=(10, 0), ipady=10)


    def render_confirm_screen(self, on_nein_click_callback, on_ja_click_callback):
        confirm_window = tk.Toplevel(self.root)
        confirm_window.title("Bestätigung")
        confirm_window.geometry("400x250")
        confirm_window.resizable(False, False)
        confirm_window.configure(bg="#b8bec9")

        confirm_window.transient(self.root)
        confirm_window.grab_set()

        message_label = tk.Label(
            confirm_window,
            text=(
                "Möchtest du wirklich zum Hauptmenü\n"
                "zurückkehren? Das Spiel wird\n"
                "gespeichert und kann später im\n"
                "Hauptmenü fortgesetzt werden."
            ),
            font=(self.pixel_font_btn[0], 7, "bold"),
            bg="#cbd5e1",
            fg="#0f172a",
            justify="center"
        )
        message_label.pack(pady=(25, 20))

        button_frame = tk.Frame(confirm_window, bg="#b8bec9")
        button_frame.pack(side="bottom", fill="x", padx=20, pady=20)

        btn_nein = tk.Button(
            button_frame,
            text="NEIN!",
            command=lambda: (
                confirm_window.destroy(),
                on_nein_click_callback()
            ),
            bg="#64748b",
            fg="#ffffff",
            font=(self.pixel_font_btn[0], 8, "bold"),
            bd=2,
            relief="raised",
            width=10,
            height=3
        )
        btn_nein.pack(side="left")

        btn_ja = tk.Button(
            button_frame,
            text="JA!",
            command=lambda: (
                confirm_window.destroy(),
                on_ja_click_callback()
            ),
            bg="#64748b",
            fg="#ffffff",
            font=(self.pixel_font_btn[0], 8, "bold"),
            bd=2,
            relief="raised",
            width=10,
            height=3
        )
        btn_ja.pack(side="right")

        confirm_window.update_idletasks()

        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (confirm_window.winfo_width() // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (confirm_window.winfo_height() // 2)

        confirm_window.geometry(f"+{x}+{y}")

    def update_active_slot(self, index: int, color: str):

        if 0 <= index < len(self.active_slots):
            canvas, circle = self.active_slots[index]

            canvas.itemconfig(
                circle,
                fill=color
            )

    def set_confirm_button_enabled(self, enabled: bool):
        self.btn_confirm.config(state="normal" if enabled else "disabled")

    def update_timer(self, value: int):
        if hasattr(self, "lbl_timer"):
            self.lbl_timer.config(text=str(value))