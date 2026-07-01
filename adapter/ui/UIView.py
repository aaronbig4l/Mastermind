import ctypes
import os
import tkinter as tk
from pathlib import Path


class UIView:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Super Superhirn Game")
        self.root.geometry("450x500")
        self.root.configure(bg="#cbd5e1")

        font_name = self._load_pixel_font()
        self._load_icon()

        self.pixel_font_title = (font_name, 14, "bold")
        self.pixel_font_btn = (font_name, 10, "bold")

        self.colors = [
            "#ef4444",
            "#22c55e",
            "#eab308",
            "#3b82f6",
            "#f97316",
            "#78350f",
            "#ffffff",
            "#000000",
        ]

        self.btn_style = {
            "bg": "#d9a74a",
            "fg": "#ffffff",
            "font": self.pixel_font_btn,
            "height": 2,
            "bd": 2,
            "relief": "raised",
            "wraplength": 0,
            "activebackground": "#b8862b",
            "activeforeground": "#ffffff",
        }

        self.back_btn_style = self.btn_style.copy()
        self.back_btn_style["bg"] = "#b91c1c"
        self.back_btn_style["activebackground"] = "#991b1b"

        self.spielen_btn_style = self.btn_style.copy()
        self.spielen_btn_style["bg"] = "#2dbf13"
        self.spielen_btn_style["activebackground"] = "#228a0f"

        self.arrow_btn_style = {
            "bg": "#d9a74a",
            "fg": "#ffffff",
            "font": (font_name, 8, "bold"),
            "bd": 2,
            "relief": "raised",
            "width": 3,
            "activebackground": "#b8862b",
            "activeforeground": "#ffffff",
        }

        self.main_frame = None
        self.active_slots = []
        self.btn_confirm = None
        self.lbl_timer = None

        self.guess_rows = []
        self.current_guess_row = 0

        self.feedback_rows = []
        self.current_feedback_row = 0
        self.current_feedback_pin = 0
        self.btn_feedback_confirm = None

        self.btn_confirm = None
        self.lbl_timer = None
        self.btn_black = None
        self.btn_white = None

        self.lbl_feedback_phase = None
        self._lock_black = None
        self._lock_white = None

    def _load_pixel_font(self):
        current_file_path = Path(__file__).resolve()
        font_path = current_file_path.parent / "fonts" / "PressStart2P-Regular.ttf"
        font_name = "Courier New"

        if not font_path.exists():
            print(f"WARNUNG: Schriftart-Datei wurde nicht gefunden:\n{font_path}")
            return font_name

        try:
            fr_private = 0x10
            ctypes.windll.gdi32.AddFontResourceExW(os.fspath(font_path), fr_private, 0)
            print("ERFOLG: Retro-Schriftart wurde erfolgreich geladen!")
            return "Press Start 2P"
        except Exception as exc:
            print(f"FEHLER: Schriftart konnte nicht geladen werden: {exc}")
            return font_name

    def _load_icon(self):
        current_file_path = Path(__file__).resolve()
        icon_path = current_file_path.parent / "icons" / "mastermind_app_icon.ico"

        if icon_path.exists():
            self.root.iconbitmap(icon_path)

    def _clear_main_frame(self):
        if self.main_frame:
            self.main_frame.destroy()
        self.lbl_timer = None
        self.btn_feedback_confirm = None
        self.lbl_feedback_phase = None
        self._lock_black = None
        self._lock_white = None

    def _create_main_frame(self, bg="#64748b", bd=2, relief="groove", padx=20, pady=20):
        self._clear_main_frame()
        self.main_frame = tk.Frame(self.root, bg=bg, bd=bd, relief=relief)
        self.main_frame.pack(padx=padx, pady=pady, fill="both", expand=True)
        return self.main_frame

    def _create_title(self, parent, text, pady=(25, 20)):
        label = tk.Label(
            parent,
            text=text,
            font=self.pixel_font_title,
            bg=parent["bg"],
            fg="#0f172a",
            justify="center",
        )
        label.pack(pady=pady)
        return label

    def _pack_menu_button(
        self, parent, text, command=None, style=None, state="normal", pady=6
    ):
        button = tk.Button(
            parent,
            text=text,
            command=command,
            state=state,
            **(style or self.btn_style),
        )
        button.pack(fill="x", padx=25, pady=pady, ipady=10)
        return button

    def _create_game_layout(self):
        self._create_main_frame(bg="#cbd5e1", bd=0, relief="flat", padx=10, pady=10)
        self.root.geometry("570x550")

        board_frame = tk.Frame(self.main_frame, bg="#cbd5e1")
        board_frame.pack(fill="both", expand=True, pady=(0, 10))

        left_board = tk.Frame(
            board_frame,
            bg="#64748b",
            bd=2,
            relief="groove",
            padx=10,
            pady=10,
        )
        left_board.pack(side="left", fill="both", expand=True, padx=5)

        right_board = tk.Frame(
            board_frame,
            bg="#94a3b8",
            bd=2,
            relief="groove",
            width=170,
            padx=8,
            pady=10,
        )
        right_board.pack(side="right", fill="both")
        right_board.pack_propagate(False)

        bottom_frame = tk.Frame(self.main_frame, bg="#cbd5e1")
        bottom_frame.pack(fill="x", side="bottom")

        return left_board, right_board, bottom_frame

    def _create_empty_rows(self, parent, row_count=10, dots=5):
        self.guess_rows = []
        self.current_guess_row = 0

        for _ in range(row_count):
            row_frame = tk.Frame(
                parent,
                bg="#94a3b8",
                height=30,
                bd=1,
                relief="sunken",
            )
            row_frame.pack(fill="x", pady=3)
            row_frame.pack_propagate(False)

            dots_frame = tk.Frame(row_frame, bg="#94a3b8")
            dots_frame.pack(expand=True)

            row_slots = []

            for _ in range(dots):
                canvas = tk.Canvas(
                    dots_frame,
                    width=24,
                    height=24,
                    bg="#94a3b8",
                    highlightthickness=0,
                )
                circle = canvas.create_oval(
                    3,
                    3,
                    21,
                    21,
                    fill="#cbd5e1",
                    outline="#64748b",
                    width=2,
                )
                canvas.pack(side="left", padx=14)

                row_slots.append((canvas, circle))

            self.guess_rows.append(row_slots)

    def add_guess_to_board(self, colors):
        if self.current_guess_row >= len(self.guess_rows):
            return

        row_index = len(self.guess_rows) - 1 - self.current_guess_row
        row_slots = self.guess_rows[row_index]

        for index, color in enumerate(colors):
            if index < len(row_slots):
                canvas, circle = row_slots[index]
                canvas.itemconfig(circle, fill=color)

        self.current_guess_row += 1

    def clear_active_slots(self):
        for canvas, circle in self.active_slots:
            canvas.itemconfig(circle, fill="#cbd5e1")

    def _create_feedback_rows(self, parent, row_count=10, dots=5):
        self.feedback_rows = []
        self.current_feedback_row = 0
        self.current_feedback_pin = 0

        for _ in range(row_count):
            feedback_row = tk.Frame(parent, bg="#94a3b8", height=30)
            feedback_row.pack(fill="x", pady=3)
            feedback_row.pack_propagate(False)

            center_dots_frame = tk.Frame(feedback_row, bg="#94a3b8")
            center_dots_frame.pack(expand=True)

            row_dots = []

            for _ in range(dots):
                hole = tk.Label(
                    center_dots_frame,
                    text="⬢",
                    font=("Courier New", 12, "bold"),
                    fg="#cbd5e1",
                    bg="#94a3b8",
                )
                hole.pack(side="left", padx=3)
                row_dots.append(hole)

            self.feedback_rows.append(row_dots)

    def _create_mode_info_panel(self, parent, modus, initial_time=None):
        info_frame = tk.Frame(parent, bg="#64748b", bd=2, relief="groove")
        info_frame.pack(side="bottom", fill="x", pady=(15, 5))

        if modus == "Zeitlimit":
            tk.Label(
                info_frame,
                text="ZEITLIMIT:",
                font=("Courier New", 8, "bold"),
                bg="#64748b",
                fg="#ffffff",
            ).pack(pady=(4, 0))

            display_time = f"0.0s / {float(initial_time or 0):.1f}s"

            self.lbl_timer = tk.Label(
                info_frame,
                text=display_time,
                font=("Courier New", 12, "bold"),
                bg="#64748b",
                fg="#f59e0b",
            )
            self.lbl_timer.pack(pady=(0, 4))
            return

        label_text = "STANDARD\nMODUS" if modus == "Standard" else "FEEDBACK\nMODUS"
        tk.Label(
            info_frame,
            text=label_text,
            font=("Courier New", 10, "bold"),
            bg="#64748b",
            fg="#ffffff",
            justify="center",
        ).pack(pady=8)

    def _create_return_button(self, parent, on_back_zum_menu_click_callback):
        control_center_frame = tk.Frame(
            parent,
            bg="#64748b",
            bd=2,
            relief="groove",
            width=170,
            padx=5,
            pady=5,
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
            relief="raised",
        )
        btn_return.pack(fill="both", expand=True, ipady=12)
        return btn_return

    def _create_color_circle(
        self, parent, color, size=40, bg="#64748b", outline="#0f172a"
    ):
        canvas = tk.Canvas(parent, width=size, height=size, bg=bg, highlightthickness=0)
        canvas.create_oval(
            4, 4, size - 4, size - 4, fill=color, outline=outline, width=2
        )
        canvas.pack(side="left", padx=5, expand=True)
        return canvas

    def render_hauptmenue(
        self,
        on_rater_click_callback,
        on_codierer_click_callback,
        on_zuschauer_click_callback,
        on_spiel_forsetzen_click_callback,
        on_toggle_mode_callback,
        on_anleitung_click_callback,
        on_create_game_callback=None,
        on_join_game_callback=None,
        is_multiplayer=False,
        hat_speicherstand: bool = False,
    ):
        frame = self._create_main_frame()
        self.root.geometry("450x550")

        top_bar = tk.Frame(frame, bg=frame["bg"])
        top_bar.pack(fill="x", pady=(0, 10))

        btn_anleitung = tk.Button(
            top_bar,
            text="ANLEITUNG",
            command=on_anleitung_click_callback,
            font=(self.pixel_font_btn[0], 6, "bold"),
            bg="#2563eb",
            fg="#ffffff",
            activebackground="#1d4ed8",
            activeforeground="#ffffff",
            bd=2,
            relief="raised",
        )

        mode_text = "[ MULTIPLAYER ]" if is_multiplayer else "[ SINGLEPLAYER]"
        mode_bg = "#b91c1c" if is_multiplayer else "#2dbf13"

        btn_toggle_mode = tk.Button(
            top_bar,
            text=mode_text,
            command=on_toggle_mode_callback,
            font=(self.pixel_font_btn[0], 6, "bold"),
            bg=mode_bg,
            fg="#ffffff",
            activebackground=mode_bg,
            activeforeground="#ffffff",
            bd=2,
            relief="raised",
        )

        btn_anleitung.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 3),
            ipady=5,
        )

        btn_toggle_mode.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(3, 0),
            ipady=5,
        )

        title_text = (
            "SUPER SUPERHIRN\nONLINE MODE"
            if is_multiplayer
            else "SUPER SUPERHIRN\nGAME"
        )

        self._create_title(frame, title_text, pady=(25, 25))

        if not is_multiplayer:
            self._pack_menu_button(
                frame,
                "SPIEL FORTSETZEN",
                on_spiel_forsetzen_click_callback,
                state="normal" if hat_speicherstand else "disabled",
                pady=8,
            )
            self._pack_menu_button(
                frame, "START SPIEL - RATER", on_rater_click_callback, pady=8
            )
            self._pack_menu_button(
                frame, "START SPIEL - CODIERER", on_codierer_click_callback, pady=8
            )
            self._pack_menu_button(
                frame, "PC VS PC (ZUSCHAUER)", on_zuschauer_click_callback, pady=8
            )

        else:
            self._pack_menu_button(
                frame, "ALS ZUSCHAUER BEITRETEN", on_create_game_callback, pady=8
            )
            self._pack_menu_button(
                frame, "ALS RATER BEITRETEN", on_join_game_callback, pady=8
            )

    def _render_modus_auswahl(
        self,
        rolle_text,
        on_back_click_callback,
        on_standard_modus_click_callback=None,
        on_zeitlimit_modus_click_callback=None,
        on_feedback_modus_click_callback=None,
    ):
        frame = self._create_main_frame()
        self.root.geometry("450x500")

        self._create_title(frame, f"WÄHLE MODUS\n({rolle_text.upper()})")
        self._pack_menu_button(frame, "STANDARD", on_standard_modus_click_callback)
        self._pack_menu_button(frame, "ZEITLIMIT", on_zeitlimit_modus_click_callback)
        self._pack_menu_button(
            frame, "VERZÖGERTES FEEDBACK", on_feedback_modus_click_callback
        )
        self._pack_menu_button(
            frame, "ZURÜCK", on_back_click_callback, self.back_btn_style, pady=(20, 6)
        )

    def render_modus_auswahl_rater(
        self,
        on_back_click_callback,
        on_zeitlimit_modus_click_callback,
        on_standard_modus_click_callback,
        on_feedback_modus_click_callback,
    ):
        self._render_modus_auswahl(
            "Rater",
            on_back_click_callback,
            on_standard_modus_click_callback,
            on_zeitlimit_modus_click_callback,
            on_feedback_modus_click_callback,
        )

    def render_modus_auswahl_codierer(
        self,
        on_back_click_callback,
        on_zeitlimit_modus_click_callback,
        on_standard_modus_click_callback,
        on_feedback_modus_click_callback,
    ):
        self._render_modus_auswahl(
            "Codierer",
            on_back_click_callback,
            on_standard_modus_click_callback,
            on_zeitlimit_modus_click_callback,
            on_feedback_modus_click_callback,
        )

    def render_modus_auswahl_zuschauer(
        self,
        on_back_click_callback,
        on_standard_modus_click_callback=None,
        on_zeitlimit_modus_click_callback=None,
        on_feedback_modus_click_callback=None,
    ):
        self._render_modus_auswahl(
            "Zuschauer",
            on_back_click_callback,
            on_standard_modus_click_callback,
            on_zeitlimit_modus_click_callback,
            on_feedback_modus_click_callback,
        )

    def render_zeitlimit_screen(
        self,
        rolle_text,
        on_spielen_click_callback,
        on_back_click_callback,
        title="ZEITLIMIT",
        initial_value=15.0,
        max_value=None,
    ):
        frame = self._create_main_frame()
        self.root.geometry("450x500")

        self._create_title(frame, f"{title}\n({rolle_text.upper()})")
        self.zeit_var = tk.DoubleVar(value=initial_value)

        counter_container = tk.Frame(frame, bg="#64748b")
        counter_container.pack(pady=30)

        entry_zeit = tk.Entry(
            counter_container,
            textvariable=self.zeit_var,
            font=(self.pixel_font_btn[0], 14, "bold"),
            width=6,
            justify="center",
            bd=3,
            relief="sunken",
            bg="#cbd5e1",
            fg="#0f172a",
            state="readonly",
        )
        entry_zeit.pack(side="left", padx=10, ipady=5)

        arrow_container = tk.Frame(counter_container, bg="#64748b")
        arrow_container.pack(side="left")

        obere_grenze = max_value if max_value is not None else 60.0

        def _increase_time():
            current = self.zeit_var.get()
            if current < obere_grenze:
                self.zeit_var.set(round(min(current + 0.1, obere_grenze), 1))

        def _decrease_time():
            current = self.zeit_var.get()
            if current > 0.5:
                self.zeit_var.set(round(current - 0.1, 1))

        tk.Button(
            arrow_container, text="▲", command=_increase_time, **self.arrow_btn_style
        ).pack(side="top", pady=(0, 2))
        tk.Button(
            arrow_container, text="▼", command=_decrease_time, **self.arrow_btn_style
        ).pack(side="bottom", pady=(2, 0))

        tk.Label(
            counter_container,
            text="SEK.",
            font=self.pixel_font_btn,
            bg="#64748b",
            fg="#0f172a",
        ).pack(side="left", padx=10)

        button_container = tk.Frame(frame, bg="#64748b")
        button_container.pack(fill="x", padx=25, pady=(20, 6), side="bottom")

        tk.Button(
            button_container,
            text="ZURÜCK",
            command=on_back_click_callback,
            **self.back_btn_style,
        ).pack(side="left", fill="x", expand=True, padx=(0, 10), ipady=10)
        tk.Button(
            button_container,
            text="SPIELEN",
            command=lambda: on_spielen_click_callback(self.zeit_var.get()),
            **self.spielen_btn_style,
        ).pack(side="right", fill="x", expand=True, padx=(10, 0), ipady=10)

    def render_spielfeld_rater(
        self,
        modus,
        on_back_zum_menu_click_callback,
        on_color_click_callback,
        on_confirm_click_callback,
        on_delete_click_callback,
        initial_time=None,
    ):
        left_board, right_board, bottom_frame = self._create_game_layout()
        self._create_empty_rows(left_board)

        active_row = tk.Frame(
            left_board, bg="#94a3b8", bd=1, relief="raised", padx=5, pady=4
        )
        active_row.pack(fill="x", pady=(15, 0))

        self.active_slots = []
        for _ in range(5):
            slot_canvas = tk.Canvas(
                active_row, width=40, height=40, bg="#94a3b8", highlightthickness=0
            )
            circle = slot_canvas.create_oval(
                4, 4, 36, 36, fill="#cbd5e1", outline="#64748b", width=2
            )
            slot_canvas.pack(side="left", padx=5, pady=3)
            self.active_slots.append((slot_canvas, circle))

        self.btn_confirm = tk.Button(
            active_row,
            text="OK",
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
            relief="raised",
        )

        self.btn_delete = tk.Button(
            active_row,
            text="DEL",
            command=on_delete_click_callback,
            font=("Courier New", 12, "bold"),
            bg="#b91c1c",
            fg="#ffffff",
            activebackground="#991b1b",
            activeforeground="#ffffff",
            width=3,
            height=1,
            bd=1,
            relief="raised",
        )
        self.btn_delete.pack(side="right", padx=4, pady=4)
        self.btn_confirm.pack(side="right", padx=4, pady=4)

        self._create_feedback_rows(right_board)
        self._create_mode_info_panel(right_board, modus, initial_time)

        color_palette_frame = tk.Frame(
            bottom_frame, bg="#64748b", bd=2, relief="groove", padx=10, pady=12
        )
        color_palette_frame.pack(side="left", fill="both", expand=True, padx=(0, 5))

        for color in self.colors:
            color_btn = tk.Button(
                color_palette_frame,
                bg=color,
                width=2,
                height=1,
                bd=2,
                relief="raised",
                activebackground=color,
                command=lambda c=color: on_color_click_callback(c),
            )
            color_btn.pack(side="left", padx=4, expand=True)

        self._create_return_button(bottom_frame, on_back_zum_menu_click_callback)

    def render_spielfeld_codierer(
        self,
        modus,
        geheimcode,
        on_back_zum_menu_click_callback,
        on_confirm_click_callback=None,
        on_delete_click_callback=None,
        on_black_click=None,
        on_white_click=None,
        initial_time=None,
    ):
        left_board, right_board, bottom_frame = self._create_game_layout()
        self._create_empty_rows(left_board)
        self._create_feedback_rows(right_board)
        self._create_mode_info_panel(right_board, modus, initial_time)
        self.root.geometry("600x600")

        feedback_controls = tk.Frame(left_board, bg="#64748b", pady=6)
        feedback_controls.pack(fill="x", pady=(12, 0))

        self.lbl_feedback_phase = tk.Label(
            feedback_controls,
            text="",
            font=(self.pixel_font_btn[0], 7, "bold"),
            bg="#64748b",
            fg="#f59e0b",
            justify="center",
        )
        self.lbl_feedback_phase.pack(fill="x", pady=(0, 8))

        pin_row = tk.Frame(feedback_controls, bg="#64748b")
        pin_row.pack(fill="x")

        self.btn_black = tk.Button(
            pin_row,
            bg="#000000",
            width=4,
            height=2,
            bd=2,
            relief="raised",
            activebackground="#000000",
            state="disabled",
            command=on_black_click,
        )
        self.btn_black.pack(side="left", padx=8, expand=True)
        self._lock_black = tk.Label(
            self.btn_black,
            text=" X ",
            font=("Courier New", 18, "bold"),
            bg="#dc2626",
            fg="#ffffff",
        )
        self._lock_black.place(relx=0.5, rely=0.5, anchor="center")

        self.btn_white = tk.Button(
            pin_row,
            bg="#ffffff",
            width=4,
            height=2,
            bd=2,
            relief="raised",
            activebackground="#ffffff",
            state="disabled",
            command=on_white_click,
        )

        self.btn_white.pack(side="left", padx=8, expand=True)
        self._lock_white = tk.Label(
            self.btn_white,
            text=" X ",
            font=("Courier New", 18, "bold"),
            bg="#dc2626",
            fg="#ffffff",
        )
        self._lock_white.place(relx=0.5, rely=0.5, anchor="center")

        self.btn_feedback_delete = tk.Button(
            pin_row,
            text="DEL",
            command=on_delete_click_callback,
            font=("Courier New", 8, "bold"),
            bg="#b91c1c",
            fg="#ffffff",
            activebackground="#991b1b",
            activeforeground="#ffffff",
            width=4,
            height=2,
            bd=2,
            relief="raised",
        )
        self.btn_feedback_delete.pack(side="left", padx=5, expand=True)

        self.btn_feedback_confirm = tk.Button(
            pin_row,
            text="OK",
            command=on_confirm_click_callback,
            state="normal",
            font=("Courier New", 8, "bold"),
            bg="#1e293b",
            fg="#ffffff",
            disabledforeground="#94a3b8",
            activebackground="#0f172a",
            activeforeground="#ffffff",
            width=4,
            height=2,
            bd=2,
            relief="raised",
        )
        self.btn_feedback_confirm.pack(side="left", padx=8, expand=True)

        code_frame = tk.Frame(
            bottom_frame, bg="#64748b", bd=2, relief="groove", padx=10, pady=12
        )
        code_frame.pack(side="left", fill="both", expand=True, padx=(0, 5))

        tk.Label(
            code_frame,
            text="CODE:",
            font=(self.pixel_font_btn[0], 8, "bold"),
            bg="#64748b",
            fg="#ffffff",
        ).pack(side="left", padx=(0, 8))

        for color in geheimcode:
            self._create_color_circle(code_frame, color, size=40, bg="#64748b")

        self._create_return_button(bottom_frame, on_back_zum_menu_click_callback)

    def render_spielfeld_zuschauer(
        self,
        modus,
        geheimcode,
        on_back_zum_menu_click_callback,
        initial_time=None,
    ):
        left_board, right_board, bottom_frame = self._create_game_layout()

        self._create_empty_rows(left_board)
        self._create_feedback_rows(right_board)
        self._create_mode_info_panel(right_board, modus, initial_time)

        code_frame = tk.Frame(
            bottom_frame,
            bg="#64748b",
            bd=2,
            relief="groove",
            padx=10,
            pady=12,
        )
        code_frame.pack(side="left", fill="both", expand=True, padx=(0, 5))

        tk.Label(
            code_frame,
            text="CODE:",
            font=(self.pixel_font_btn[0], 8, "bold"),
            bg="#64748b",
            fg="#ffffff",
        ).pack(side="left", padx=(0, 8))

        for color in geheimcode:
            self._create_color_circle(
                code_frame,
                color,
                size=40,
                bg="#64748b",
            )

        self._create_return_button(
            bottom_frame,
            on_back_zum_menu_click_callback,
        )

    def render_set_geheimcode_screen(
        self, modus, on_back_click_callback, on_ok_click_callback
    ):
        frame = self._create_main_frame()
        self.root.geometry("450x510")

        self._create_title(
            frame, f"GEHEIMCODE\nFESTLEGEN!\nModus:({modus.upper()})", pady=(25, 20)
        )

        selected_colors = []
        slot_items = []

        slots_frame = tk.Frame(frame, bg="#64748b")
        slots_frame.pack(pady=(10, 25))

        for _ in range(5):
            canvas = tk.Canvas(
                slots_frame, width=50, height=50, bg="#64748b", highlightthickness=0
            )
            circle = canvas.create_oval(
                5, 5, 41, 41, fill="#cbd5e1", outline="#0f172a", width=2
            )
            canvas.pack(side="left", padx=6)
            slot_items.append((canvas, circle))

        def _update_slots():
            for index, (canvas, circle) in enumerate(slot_items):
                fill_color = (
                    selected_colors[index]
                    if index < len(selected_colors)
                    else "#cbd5e1"
                )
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

        palette_frame = tk.Frame(frame, bg="#64748b")
        palette_frame.pack(pady=10)

        for color in self.colors:
            color_btn = tk.Button(
                palette_frame,
                bg=color,
                width=4,
                height=2,
                bd=2,
                relief="raised",
                activebackground=color,
                command=lambda c=color: _add_color(c),
            )
            color_btn.pack(side="left", padx=4)

        self._pack_menu_button(frame, "LÖSCHEN", _remove_last_color, pady=(20, 6))

        button_container = tk.Frame(frame, bg="#64748b")
        button_container.pack(fill="x", padx=25, pady=(20, 6), side="bottom")

        tk.Button(
            button_container,
            text="ZURÜCK",
            command=on_back_click_callback,
            **self.back_btn_style,
        ).pack(side="left", fill="x", expand=True, padx=(0, 10), ipady=10)
        btn_ok = tk.Button(
            button_container,
            text="SPIELEN",
            command=lambda: on_ok_click_callback(selected_colors),
            state="disabled",
            **self.spielen_btn_style,
        )
        btn_ok.pack(side="right", fill="x", expand=True, padx=(10, 0), ipady=10)

    def render_confirm_screen(
        self,
        on_nein_click_callback,
        on_ja_click_callback,
        on_speichern_click_callback=None,
    ):
        confirm_window = tk.Toplevel(self.root)
        confirm_window.title("Bestätigung")
        confirm_window.geometry("420x300")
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
            justify="center",
        )
        message_label.pack(pady=(25, 20))

        button_frame = tk.Frame(confirm_window, bg="#b8bec9")
        button_frame.pack(side="bottom", fill="x", padx=20, pady=20)

        tk.Button(
            button_frame,
            text="ZURÜCK!",
            command=lambda: (confirm_window.destroy(), on_nein_click_callback()),
            bg="#64748b",
            fg="#ffffff",
            font=(self.pixel_font_btn[0], 7, "bold"),
            bd=2,
            relief="raised",
            width=10,
            height=3,
        ).pack(side="left", padx=4, expand=True, fill="x")

        tk.Button(
            button_frame,
            text="NICHT\nSPEICHERN!",
            command=lambda: (
                confirm_window.destroy(),
                on_ja_click_callback(),
            ),  # TODO CHANGE CLICKBACK
            bg="#b91c1c",
            fg="#ffffff",
            font=(self.pixel_font_btn[0], 6, "bold"),
            bd=2,
            relief="raised",
            width=14,
            height=3,
            wraplength=120,
        ).pack(side="left", padx=4, expand=True, fill="x")

        tk.Button(
            button_frame,
            text="SPEICHERN!",
            command=lambda: (
                confirm_window.destroy(),
                on_speichern_click_callback()
                if on_speichern_click_callback
                else on_ja_click_callback(),
            ),
            bg="#2dbf13",
            fg="#ffffff",
            font=(self.pixel_font_btn[0], 7, "bold"),
            bd=2,
            relief="raised",
            width=11,
            height=3,
        ).pack(side="left", padx=4, expand=True, fill="x")
        confirm_window.protocol(
            "WM_DELETE_WINDOW",
            lambda: (confirm_window.destroy(), on_nein_click_callback()),
        )
        confirm_window.update_idletasks()
        x = (
            self.root.winfo_x()
            + (self.root.winfo_width() // 2)
            - (confirm_window.winfo_width() // 2)
        )
        y = (
            self.root.winfo_y()
            + (self.root.winfo_height() // 2)
            - (confirm_window.winfo_height() // 2)
        )
        confirm_window.geometry(f"+{x}+{y}")

    def render_result_screen(
        self,
        title,
        subtitle,
        color,
        geheimcode,
        on_back_click_callback,
        on_restart_click_callback,
    ):
        frame = self._create_main_frame()
        self.root.geometry("450x450")

        tk.Label(
            frame,
            text=title,
            font=(self.pixel_font_title[0], 18, "bold"),
            fg=color,
            bg=frame["bg"],
        ).pack(pady=(40, 10))

        if geheimcode:
            tk.Label(
                frame,
                text="Der Geheimcode war:",
                font=self.pixel_font_btn,
                fg="#0f172a",
                bg=frame["bg"],
            ).pack(pady=(10, 5))

            code_frame = tk.Frame(frame, bg=frame["bg"])
            code_frame.pack(pady=(0, 20))

            for color in geheimcode:
                tk.Label(
                    code_frame,
                    width=2,
                    height=1,
                    bg=color,
                    relief="solid",
                    bd=1,
                ).pack(side="left", padx=4)
        else:
            tk.Label(
                frame,
                text="Der Geheimcode \nlag beim Server.",
                font=self.pixel_font_btn,
                fg="#0f172a",
                bg=frame["bg"],
            ).pack(pady=(10, 25))

        tk.Label(
            frame,
            text=subtitle,
            font=self.pixel_font_btn,
            fg="#0f172a",
            bg=frame["bg"],
            justify="center",
        ).pack(pady=(0, 30))

        tk.Button(
            frame,
            text="NOCHMAL SPIELEN",
            command=on_restart_click_callback,
            **self.spielen_btn_style,
        ).pack(fill="x", padx=30, pady=10)

        tk.Button(
            frame,
            text="HAUPTMENÜ",
            command=on_back_click_callback,
            **self.back_btn_style,
        ).pack(fill="x", padx=30)

    # MULTIPLAYER SCREENS

    def render_multiplayer_join_screen(
        self, on_back_click_callback, on_join_click_callback, title="SPIEL\nBEITRETEN"
    ):
        frame = self._create_main_frame()
        self.root.geometry("450x550")

        self._create_title(frame, title)

        tk.Label(
            frame,
            text="SPIELERNAME",
            bg=frame["bg"],
            fg="#0f172a",
            font=("Courier New", 9, "bold"),
        ).pack()
        entry_name = tk.Entry(frame, justify="center")
        entry_name.pack(pady=5)

        tk.Label(
            frame,
            text="SERVER IP",
            bg=frame["bg"],
            fg="#0f172a",
            font=("Courier New", 9, "bold"),
        ).pack()
        entry_ip = tk.Entry(frame, justify="center")
        entry_ip.pack(pady=5)

        tk.Label(
            frame,
            text="PORT",
            bg=frame["bg"],
            fg="#0f172a",
            font=("Courier New", 9, "bold"),
        ).pack()
        entry_port = tk.Entry(frame, justify="center")
        entry_port.insert(0, "8080")
        entry_port.pack(pady=5)

        tk.Label(
            frame,
            text="ANZAHL POSITIONEN",
            bg=frame["bg"],
            fg="#0f172a",
            font=("Courier New", 9, "bold"),
        ).pack()
        entry_positionen = tk.Entry(frame, justify="center")
        entry_positionen.insert(0, "5")
        entry_positionen.pack(pady=5)

        tk.Label(
            frame,
            text="ANZAHL FARBEN",
            bg=frame["bg"],
            fg="#0f172a",
            font=("Courier New", 9, "bold"),
        ).pack()
        entry_farben = tk.Entry(frame, justify="center")
        entry_farben.insert(0, "8")
        entry_farben.pack(pady=5)

        tk.Button(
            frame,
            text="VERBINDEN",
            command=lambda: on_join_click_callback(
                entry_name.get(),
                entry_ip.get(),
                entry_port.get(),
                int(entry_positionen.get()),
                int(entry_farben.get()),
            ),
            **self.spielen_btn_style,
        ).pack(fill="x", padx=25, pady=15)

        tk.Button(
            frame, text="ZURÜCK", command=on_back_click_callback, **self.back_btn_style
        ).pack(fill="x", padx=25)

    # Anleitung Screen

    def render_anleitung_screen(
        self,
        page,
        total_pages,
        on_prev_click_callback,
        on_next_click_callback,
        on_back_click_callback,
    ):
        frame = self._create_main_frame()
        self.root.geometry("800x750")

        titles = [
            "ANLEITUNG: ALS RATER SPIELEN",
            "ANLEITUNG: ALS CODIERER SPIELEN",
            "ANLEITUNG: ALS ZUSCHAUER SPIELEN",
            "ANLEITUNG: MULTIPLAYER",
            "ANLEITUNG: SPEICHERN UND FORTSETZEN",
        ]

        self._create_title(frame, titles[page])

        # ---------- Anleitung laden ----------

        text_path = (
            Path(__file__).resolve().parent / "texts" / f"anleitung_{page + 1}.txt"
        )

        with open(text_path, "r", encoding="utf-8") as file:
            text = file.read()

        # ---------- Textfeld ----------

        text_frame = tk.Frame(frame, bg=frame["bg"])
        text_frame.pack(fill="both", expand=True, padx=25, pady=(20, 10))

        scrollbar = tk.Scrollbar(text_frame)

        text_widget = tk.Text(
            text_frame,
            font=("Courier New", 10),
            wrap="word",
            bg="#cbd5e1",
            fg="#0f172a",
            relief="sunken",
            bd=2,
            padx=12,
            pady=12,
            yscrollcommand=scrollbar.set,
        )

        scrollbar.config(command=text_widget.yview)

        text_widget.insert("1.0", text)
        text_widget.config(state="disabled")

        scrollbar.pack(side="right", fill="y")
        text_widget.pack(side="left", fill="both", expand=True)

        # ---------- Navigation ----------

        navigation = tk.Frame(frame, bg=frame["bg"])
        navigation.pack(fill="x", padx=20, pady=(10, 0))

        btn_prev = tk.Button(
            navigation,
            text="◀",
            command=on_prev_click_callback,
            **self.btn_style,
        )
        btn_prev.pack(side="left")

        tk.Label(
            navigation,
            text=f"{page + 1} / {total_pages}",
            bg=frame["bg"],
            font=self.pixel_font_btn,
        ).pack(side="left", expand=True)

        btn_next = tk.Button(
            navigation,
            text="▶",
            command=on_next_click_callback,
            **self.btn_style,
        )
        btn_next.pack(side="right")

        if page == 0:
            btn_prev.config(state="disabled")

        if page == total_pages - 1:
            btn_next.config(state="disabled")

        tk.Button(
            frame,
            text="ZURÜCK",
            command=on_back_click_callback,
            **self.back_btn_style,
        ).pack(fill="x", padx=30, pady=20)

    # HELPER FUNCTIONS

    def update_active_slot(self, index, color):
        if 0 <= index < len(self.active_slots):
            canvas, circle = self.active_slots[index]
            canvas.itemconfig(circle, fill=color)

    def set_confirm_button_enabled(self, enabled):
        if self.btn_confirm:
            self.btn_confirm.config(state="normal" if enabled else "disabled")

    def update_timer(self, value):
        if self.lbl_timer:
            self.lbl_timer.config(text=str(value))

    def add_feedback_pin(self, color):
        print(
            f"add_feedback_pin: row {self.current_feedback_row} → {self.current_feedback_row + 1}"
        )
        if not self.feedback_rows:
            return

        if self.current_feedback_pin >= 5:
            return

        if self.current_feedback_row >= len(self.feedback_rows):
            return

        row_index = len(self.feedback_rows) - 1 - self.current_feedback_row
        row_dots = self.feedback_rows[row_index]

        dot = row_dots[self.current_feedback_pin]
        dot.config(fg=color)

        self.current_feedback_pin += 1

        if self.btn_feedback_confirm is not None:
            self.btn_feedback_confirm.config(state="normal")

    def get_feedback_farben(self, row: int) -> list[str]:
        """Gibt die gesetzten Feedback-Pin-Farben als Hex-Strings zurück."""
        row_index = len(self.feedback_rows) - 1 - row
        row_dots = self.feedback_rows[row_index]
        return [dot["fg"] for dot in row_dots if dot["fg"] != "#cbd5e1"]

    def feedback_zuruecksetzen(self) -> None:
        """Bereitet die Feedback-Row für den nächsten Zug vor."""
        print(
            f"feedback_zuruecksetzen: row {self.current_feedback_row} → {self.current_feedback_row + 1}"
        )
        self.current_feedback_pin = 0
        self.current_feedback_row += 1
        if hasattr(self, "btn_feedback_confirm") and self.btn_feedback_confirm:
            self.btn_feedback_confirm.config(state="disabled")

    def _set_pin_button_state(self, button, lock_label, enabled: bool) -> None:
        """Aktiviert/deaktiviert einen Pin-Button und zeigt bei Sperre ein rotes Schloss."""
        button.config(state="normal" if enabled else "disabled")
        if lock_label is None:
            return
        if enabled:
            lock_label.place_forget()
        else:
            lock_label.place(relx=0.5, rely=0.5, anchor="center")

    def set_feedback_eingabe_aktiv(
        self, aktiv: bool, nur_schwarz: bool = False, nur_weiss: bool = False
    ) -> None:
        """Aktiviert/deaktiviert die Feedback-Buttons, optional nur eine Farbe."""
        print(
            f"set_feedback_eingabe_aktiv({aktiv}, nur_schwarz={nur_schwarz}, nur_weiss={nur_weiss})"
        )

        schwarz_erlaubt = aktiv and not nur_weiss
        weiss_erlaubt = aktiv and not nur_schwarz

        if self.btn_black:
            self._set_pin_button_state(
                self.btn_black, self._lock_black, schwarz_erlaubt
            )
        if self.btn_white:
            self._set_pin_button_state(self.btn_white, self._lock_white, weiss_erlaubt)

        state = "normal" if aktiv else "disabled"
        if self.btn_feedback_confirm:
            self.btn_feedback_confirm.config(state=state)

    def set_feedback_phase_hinweis(self, text: str) -> None:
        """Zeigt einen Hinweistext an, welche Runde/Phase gerade bestätigt wird."""
        if self.lbl_feedback_phase:
            self.lbl_feedback_phase.config(text=text)

    def feedback_pin_an_index_setzen(self, row: int, index: int, color: str) -> None:
        """Überschreibt genau einen Feedback-Pin an einem bestimmten Index einer Reihe."""
        if row < 0 or row >= len(self.feedback_rows):
            return
        row_index = len(self.feedback_rows) - 1 - row
        row_dots = self.feedback_rows[row_index]
        if 0 <= index < len(row_dots):
            row_dots[index].config(fg=color)

    def remove_last_feedback_pin(self, row: int) -> None:
        """Löscht den zuletzt gesetzten Feedback-Pin und korrigiert den Index."""
        if self.current_feedback_pin <= 0:
            return

        row_index = len(self.feedback_rows) - 1 - row
        row_dots = self.feedback_rows[row_index]

        self.current_feedback_pin -= 1

        dot = row_dots[self.current_feedback_pin]
        dot.config(fg="#cbd5e1")

        print(
            f"remove_last_feedback_pin: Pin bei Index {self.current_feedback_pin} gelöscht."
        )

    def feedback_pins_aktualisieren(self, row: int, farben: list[str]) -> None:
        """Überschreibt die ersten N Feedback-Pins einer bestimmten Reihe."""
        print(f"feedback_pins_aktualisieren: row={row}, farben={farben}")

        if row >= len(self.feedback_rows):
            return
        row_index = len(self.feedback_rows) - 1 - row
        row_dots = self.feedback_rows[row_index]
        for i, farbe in enumerate(farben):
            if i < len(row_dots):
                row_dots[i].config(fg=farbe)
