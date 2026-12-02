"""
Layar Awal (Start Screen / Welcome Screen)
Menggunakan konsep OOP berbasis tk.Frame.
"""

import tkinter as tk
from tkinter import messagebox
from config import (
    COLOR_SCREEN_BG, COLOR_CARD, COLOR_CARD_LIGHT, COLOR_PRIMARY, COLOR_PRIMARY_HOVER,
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_TEXT_MUTED,
    COLOR_SUCCESS, COLOR_WARNING, COLOR_DANGER,
    FONT_TITLE, FONT_SUBTITLE, FONT_BODY, FONT_BODY_BOLD, FONT_SMALL, FONT_TINY,
    MAX_PLAYER_NAME_LENGTH, DIFFICULTY_PEMULA, DIFFICULTY_NORMAL, DIFFICULTY_AHLI,
    DEFAULT_DIFFICULTY, EXPERT_TIMER_SECONDS, EXPERT_BONUS_SCORE
)

DIFFICULTY_OPTIONS = [
    (
        DIFFICULTY_PEMULA,
        "🟢 Pemula",
        COLOR_SUCCESS,
        "Menampilkan petunjuk kategori kasus • Tanpa timer"
    ),
    (
        DIFFICULTY_NORMAL,
        "🔵 Normal",
        COLOR_PRIMARY,
        "Tanpa spoiler kategori & tag • Tanpa timer"
    ),
    (
        DIFFICULTY_AHLI,
        "🔴 Ahli",
        COLOR_DANGER,
        f"Tanpa spoiler • Timer {EXPERT_TIMER_SECONDS} detik/kasus • Bonus +{EXPERT_BONUS_SCORE} poin"
    ),
]


class StartScreen(tk.Frame):
    """Layar pembuka game simulasi smartphone anti-scam."""
    
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLOR_SCREEN_BG)
        self.controller = controller
        self.selected_difficulty = tk.StringVar(value=DEFAULT_DIFFICULTY)
        self.difficulty_buttons = {}
        self.lbl_difficulty_desc = None
        
        self.create_widgets()

    def create_widgets(self):
        # Container utama dengan padding rapi untuk 460x760
        container = tk.Frame(self, bg=COLOR_SCREEN_BG)
        container.pack(expand=True, fill="both", padx=22, pady=16)

        # Ikon & Logo Header
        icon_label = tk.Label(
            container, 
            text="🛡️📱", 
            font=("Segoe UI Emoji", 34), 
            bg=COLOR_SCREEN_BG
        )
        icon_label.pack(pady=(4, 2))

        title_label = tk.Label(
            container, 
            text="CyberShield", 
            font=("Segoe UI", 20, "bold"), 
            fg=COLOR_PRIMARY, 
            bg=COLOR_SCREEN_BG
        )
        title_label.pack()

        subtitle_label = tk.Label(
            container, 
            text="Phone Simulator: Anti-Scam Awareness", 
            font=FONT_SUBTITLE, 
            fg=COLOR_TEXT_SECONDARY, 
            bg=COLOR_SCREEN_BG
        )
        subtitle_label.pack(pady=(2, 12))

        # Card Informasi & Aturan Main
        card_info = tk.Frame(container, bg=COLOR_CARD, bd=0, relief="flat", padx=14, pady=12)
        card_info.pack(fill="x", pady=(0, 12))

        info_title = tk.Label(
            card_info, 
            text="🎯 Misi Pelatihan Kamu:", 
            font=FONT_BODY_BOLD, 
            fg=COLOR_TEXT_PRIMARY, 
            bg=COLOR_CARD,
            anchor="w"
        )
        info_title.pack(fill="x", pady=(0, 6))

        rules = [
            "📩 Analisis pesan asing, tawaran kerja, & lampiran masuk.",
            "💰 Lindungi Saldo Tabunganmu (Rp 5.000.000).",
            "🛡️ Jaga Skor Kewaspadaan (Awareness) agar tidak jebol.",
            "🔍 Klik pengirim/lampiran untuk inspeksi & pelajari Red Flags!"
        ]

        for rule in rules:
            r_lbl = tk.Label(
                card_info, 
                text=rule, 
                font=FONT_SMALL, 
                fg=COLOR_TEXT_SECONDARY, 
                bg=COLOR_CARD, 
                wraplength=370, 
                justify="left",
                anchor="w"
            )
            r_lbl.pack(fill="x", pady=1)

        # Form Input Nama Pemain (dengan batas panjang karakter & Enter untuk mulai)
        form_frame = tk.Frame(container, bg=COLOR_SCREEN_BG)
        form_frame.pack(fill="x", pady=(4, 10))

        name_header = tk.Frame(form_frame, bg=COLOR_SCREEN_BG)
        name_header.pack(fill="x", pady=(0, 4))

        name_label = tk.Label(
            name_header, 
            text="Masukkan Nama Kamu:", 
            font=FONT_BODY_BOLD, 
            fg=COLOR_TEXT_PRIMARY, 
            bg=COLOR_SCREEN_BG,
            anchor="w"
        )
        name_label.pack(side="left")

        tk.Label(
            name_header,
            text=f"Maks. {MAX_PLAYER_NAME_LENGTH} karakter",
            font=FONT_TINY,
            fg=COLOR_TEXT_MUTED,
            bg=COLOR_SCREEN_BG
        ).pack(side="right")

        vcmd = (self.register(self._validate_name_length), "%P")
        self.name_entry = tk.Entry(
            form_frame, 
            font=FONT_BODY, 
            bg=COLOR_CARD, 
            fg=COLOR_TEXT_PRIMARY, 
            insertbackground=COLOR_TEXT_PRIMARY,
            bd=0, 
            relief="flat",
            highlightthickness=1,
            highlightbackground="#475569",
            highlightcolor=COLOR_PRIMARY,
            validate="key",
            validatecommand=vcmd
        )
        self.name_entry.pack(fill="x", ipady=7, padx=2)
        self.name_entry.insert(0, "Mahasiswa DDP1")
        self.name_entry.bind("<Return>", lambda _e: self.on_start_clicked())
        self.name_entry.focus_set()

        # Pemilih Mode Kesulitan
        diff_frame = tk.Frame(container, bg=COLOR_SCREEN_BG)
        diff_frame.pack(fill="x", pady=(2, 10))

        tk.Label(
            diff_frame,
            text="Pilih Mode Kesulitan:",
            font=FONT_BODY_BOLD,
            fg=COLOR_TEXT_PRIMARY,
            bg=COLOR_SCREEN_BG,
            anchor="w"
        ).pack(fill="x", pady=(0, 5))

        diff_btn_row = tk.Frame(diff_frame, bg=COLOR_SCREEN_BG)
        diff_btn_row.pack(fill="x")

        for key, label, _color, _desc in DIFFICULTY_OPTIONS:
            btn = tk.Button(
                diff_btn_row,
                text=label,
                font=FONT_SMALL,
                bd=0,
                relief="flat",
                cursor="hand2",
                pady=6,
                command=lambda k=key: self.select_difficulty(k)
            )
            btn.pack(side="left", expand=True, fill="x", padx=2)
            self.difficulty_buttons[key] = btn

        self.lbl_difficulty_desc = tk.Label(
            diff_frame,
            text="",
            font=FONT_TINY,
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_SCREEN_BG,
            anchor="w"
        )
        self.lbl_difficulty_desc.pack(fill="x", pady=(5, 0))
        self.select_difficulty(DEFAULT_DIFFICULTY)

        # Tombol Mulai Permainan
        self.btn_start = tk.Button(
            container, 
            text="🚀 Mulai Simulasi Ponsel", 
            font=FONT_BODY_BOLD, 
            bg=COLOR_PRIMARY, 
            fg="#0F172A",
            activebackground=COLOR_PRIMARY_HOVER,
            activeforeground="#0F172A",
            bd=0, 
            relief="flat", 
            cursor="hand2",
            command=self.on_start_clicked
        )
        self.btn_start.pack(fill="x", ipady=9, pady=(6, 8))

        # Baris Tombol Sekunder (Leaderboard & Ensiklopedia)
        secondary_row = tk.Frame(container, bg=COLOR_SCREEN_BG)
        secondary_row.pack(fill="x")

        self.btn_leaderboard = tk.Button(
            secondary_row, 
            text="🏆 Papan Skor", 
            font=FONT_SMALL, 
            bg=COLOR_CARD, 
            fg=COLOR_TEXT_PRIMARY,
            activebackground=COLOR_CARD_LIGHT,
            activeforeground=COLOR_TEXT_PRIMARY,
            bd=0, 
            relief="flat", 
            cursor="hand2",
            command=self.controller.show_leaderboard_screen
        )
        self.btn_leaderboard.pack(side="left", expand=True, fill="x", ipady=7, padx=(0, 4))

        self.btn_encyclopedia = tk.Button(
            secondary_row,
            text="📚 Ensiklopedia",
            font=FONT_SMALL,
            bg=COLOR_CARD,
            fg=COLOR_TEXT_PRIMARY,
            activebackground=COLOR_CARD_LIGHT,
            activeforeground=COLOR_TEXT_PRIMARY,
            bd=0,
            relief="flat",
            cursor="hand2",
            command=self.controller.show_encyclopedia_screen
        )
        self.btn_encyclopedia.pack(side="right", expand=True, fill="x", ipady=7, padx=(4, 0))

        # Footer DDP 1
        footer_label = tk.Label(
            container, 
            text="Tugas Akhir Dasar-Dasar Pemrograman 1 (DDP 1)", 
            font=FONT_TINY, 
            fg="#64748B", 
            bg=COLOR_SCREEN_BG
        )
        footer_label.pack(side="bottom", pady=4)

    def _validate_name_length(self, proposed: str) -> bool:
        return len(proposed) <= MAX_PLAYER_NAME_LENGTH

    def select_difficulty(self, difficulty_key: str):
        """Mengatur mode kesulitan terpilih dan memperbarui highlight tombol."""
        self.selected_difficulty.set(difficulty_key)
        for key, _label, accent_color, desc in DIFFICULTY_OPTIONS:
            btn = self.difficulty_buttons[key]
            if key == difficulty_key:
                btn.config(
                    bg=accent_color,
                    fg="#0F172A",
                    activebackground=accent_color,
                    font=(FONT_SMALL[0], FONT_SMALL[1], "bold")
                )
                if self.lbl_difficulty_desc:
                    self.lbl_difficulty_desc.config(text=f"ℹ️ {desc}")
            else:
                btn.config(
                    bg=COLOR_CARD,
                    fg=COLOR_TEXT_SECONDARY,
                    activebackground=COLOR_CARD_LIGHT,
                    font=FONT_SMALL
                )

    def on_start_clicked(self):
        player_name = self.name_entry.get().strip()
        if not player_name:
            messagebox.showwarning("Peringatan", "Silakan masukkan namamu terlebih dahulu!")
            self.name_entry.focus_set()
            return
            
        self.controller.start_new_game(player_name[:MAX_PLAYER_NAME_LENGTH], self.selected_difficulty.get())
