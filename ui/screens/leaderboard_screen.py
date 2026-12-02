"""
Layar Papan Skor (Leaderboard Screen)
Menampilkan daftar skor tertinggi yang tersimpan 100% LOKAL di komputer (File I/O).
Bebas dari server / koneksi internet luar.
Menggunakan konsep OOP (tk.Frame).
"""

import tkinter as tk
from tkinter import messagebox
from config import (
    COLOR_SCREEN_BG, COLOR_STATUS_BAR, COLOR_CARD, COLOR_CARD_LIGHT,
    COLOR_PRIMARY, COLOR_PRIMARY_HOVER, COLOR_SUCCESS, COLOR_WARNING, COLOR_DANGER,
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_TEXT_MUTED,
    FONT_TITLE, FONT_SUBTITLE, FONT_BODY, FONT_BODY_BOLD, FONT_SMALL, FONT_TINY,
    MAX_PLAYER_NAME_LENGTH
)
from models.game_state import GameState

class LeaderboardScreen(tk.Frame):
    """Layar papan skor dan riwayat permainan lokal."""

    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLOR_SCREEN_BG)
        self.controller = controller
        self.scores_canvas = None
        self.scrollable_scores = None
        self.canvas_window = None

        self.create_widgets()

    def create_widgets(self):
        container = tk.Frame(self, bg=COLOR_SCREEN_BG, padx=20, pady=20)
        container.pack(fill="both", expand=True)

        # Header
        lbl_icon = tk.Label(container, text="🏆", font=("Segoe UI Emoji", 30), bg=COLOR_SCREEN_BG)
        lbl_icon.pack(pady=(2, 0))

        lbl_title = tk.Label(
            container, 
            text="Papan Skor Lokal", 
            font=FONT_TITLE, 
            fg=COLOR_PRIMARY, 
            bg=COLOR_SCREEN_BG
        )
        lbl_title.pack(pady=(2, 2))

        # Badge Penyimpanan Lokal / Offline
        lbl_local_badge = tk.Label(
            container,
            text="💾 Top 10 Skor Lokal: data/local_highscores.json (Offline)",
            font=FONT_TINY,
            fg="#6EE7B7",
            bg="#064E3B",
            padx=8,
            pady=3
        )
        lbl_local_badge.pack(pady=(0, 10))

        # Kontainer List Skor (Header Tetap + Canvas Scrollable untuk Top 10)
        self.scores_container = tk.Frame(container, bg=COLOR_CARD, padx=12, pady=12)
        self.scores_container.pack(fill="both", expand=True, pady=(0, 10))

        # Button row bawah
        bottom_frame = tk.Frame(container, bg=COLOR_SCREEN_BG)
        bottom_frame.pack(fill="x", side="bottom")

        # Tombol Reset Skor Lokal
        btn_reset = tk.Button(
            bottom_frame,
            text="🗑️ Reset Skor Lokal",
            font=FONT_SMALL,
            bg="#7F1D1D",
            fg="#FCA5A5",
            activebackground="#991B1B",
            activeforeground="#FFFFFF",
            bd=0,
            relief="flat",
            cursor="hand2",
            command=self.confirm_reset_scores
        )
        btn_reset.pack(fill="x", ipady=4, pady=(0, 6))

        # Tombol Kembali
        btn_back = tk.Button(
            bottom_frame,
            text="⬅️ Kembali ke Menu Utama",
            font=FONT_BODY_BOLD,
            bg=COLOR_PRIMARY,
            fg="#0F172A",
            activebackground=COLOR_PRIMARY_HOVER,
            bd=0,
            relief="flat",
            cursor="hand2",
            command=self.controller.show_start_screen
        )
        btn_back.pack(fill="x", ipady=8)

    def _on_mousewheel(self, event):
        """Menggulir daftar skor saat kursor berada di atas area leaderboard."""
        if not self.scores_canvas or not self.scores_canvas.winfo_exists():
            return
        bbox = self.scores_canvas.bbox("all")
        if not bbox or (bbox[3] - bbox[1]) <= self.scores_canvas.winfo_height():
            return
        if getattr(event, "num", None) == 4:
            self.scores_canvas.yview_scroll(-1, "units")
        elif getattr(event, "num", None) == 5:
            self.scores_canvas.yview_scroll(1, "units")
        elif getattr(event, "delta", 0):
            self.scores_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _bind_mousewheel(self, _event=None):
        self.scores_canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self.scores_canvas.bind_all("<Button-4>", self._on_mousewheel)
        self.scores_canvas.bind_all("<Button-5>", self._on_mousewheel)

    def _unbind_mousewheel(self, _event=None):
        if self.scores_canvas and self.scores_canvas.winfo_exists():
            self.scores_canvas.unbind_all("<MouseWheel>")
            self.scores_canvas.unbind_all("<Button-4>")
            self.scores_canvas.unbind_all("<Button-5>")

    def confirm_reset_scores(self):
        """Konfirmasi sebelum menghapus file skor lokal."""
        confirm = messagebox.askyesno(
            "Konfirmasi Reset",
            "Apakah kamu yakin ingin mengosongkan riwayat skor lokal dari komputermu?"
        )
        if confirm:
            GameState.clear_local_high_scores()
            self.refresh_scores()
            messagebox.showinfo("Berhasil", "Skor lokal berhasil dibersihkan!")

    def refresh_scores(self):
        """Membaca ulang skor dari JSON dan menampilkan hingga Top 10 skor dengan scroll."""
        for widget in self.scores_container.winfo_children():
            widget.destroy()

        self.scores_canvas = None
        scores = GameState.get_high_scores()

        if not scores:
            empty_lbl = tk.Label(
                self.scores_container,
                text="Belum ada catatan skor.\nJadilah yang pertama menyelesaikan simulasi!",
                font=FONT_BODY,
                fg=COLOR_TEXT_SECONDARY,
                bg=COLOR_CARD,
                justify="center"
            )
            empty_lbl.pack(expand=True, pady=40)
            return

        # Header Kolom (tetap di atas area scroll)
        header_row = tk.Frame(self.scores_container, bg=COLOR_CARD)
        header_row.pack(fill="x", pady=(0, 6))

        tk.Label(header_row, text="#", font=FONT_BODY_BOLD, fg=COLOR_TEXT_MUTED, bg=COLOR_CARD, width=3, anchor="w").pack(side="left")
        tk.Label(header_row, text="Nama Pemain", font=FONT_BODY_BOLD, fg=COLOR_TEXT_MUTED, bg=COLOR_CARD, anchor="w").pack(side="left", fill="x", expand=True)
        tk.Label(header_row, text="Sisa Saldo", font=FONT_BODY_BOLD, fg=COLOR_TEXT_MUTED, bg=COLOR_CARD, width=13, anchor="e").pack(side="right")
        tk.Label(header_row, text="Skor", font=FONT_BODY_BOLD, fg=COLOR_TEXT_MUTED, bg=COLOR_CARD, width=6, anchor="e").pack(side="right")

        # Garis Pembatas
        sep = tk.Frame(self.scores_container, bg="#475569", height=1)
        sep.pack(fill="x", pady=(0, 4))

        # Area Scrollable untuk Top 10
        scroll_wrapper = tk.Frame(self.scores_container, bg=COLOR_CARD)
        scroll_wrapper.pack(fill="both", expand=True)

        self.scores_canvas = tk.Canvas(scroll_wrapper, bg=COLOR_CARD, highlightthickness=0)
        scrollbar = tk.Scrollbar(scroll_wrapper, orient="vertical", command=self.scores_canvas.yview)
        self.scrollable_scores = tk.Frame(self.scores_canvas, bg=COLOR_CARD)

        self.scrollable_scores.bind(
            "<Configure>",
            lambda _e: self.scores_canvas.configure(scrollregion=self.scores_canvas.bbox("all"))
        )

        self.canvas_window = self.scores_canvas.create_window((0, 0), window=self.scrollable_scores, anchor="nw")
        self.scores_canvas.bind(
            "<Configure>",
            lambda e: self.scores_canvas.itemconfig(self.canvas_window, width=e.width)
        )
        self.scores_canvas.configure(yscrollcommand=scrollbar.set)

        self.scores_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.scores_canvas.bind("<Enter>", self._bind_mousewheel)
        self.scores_canvas.bind("<Leave>", self._unbind_mousewheel)

        medals = ["🥇", "🥈", "🥉"]
        status_icons = {
            "completed": "✅",
            "bankrupt": "💸",
            "zero_awareness": "⚠️"
        }

        for idx, item in enumerate(scores[:10]):
            row_bg = "#3B4A63" if idx % 2 == 1 else COLOR_CARD
            row = tk.Frame(self.scrollable_scores, bg=row_bg, padx=4, pady=6)
            row.pack(fill="x", pady=2)

            # Rank
            rank_text = medals[idx] if idx < len(medals) else f"{idx + 1}."
            tk.Label(row, text=rank_text, font=FONT_BODY_BOLD, fg=COLOR_TEXT_PRIMARY, bg=row_bg, width=3, anchor="w").pack(side="left")

            # Nama + Status singkat
            raw_name = str(item.get("name", "Anonim")).strip() or "Anonim"
            if len(raw_name) > MAX_PLAYER_NAME_LENGTH:
                raw_name = raw_name[:MAX_PLAYER_NAME_LENGTH - 1] + "…"
            badge = status_icons.get(item.get("status", "completed"), "✅")
            tk.Label(
                row,
                text=f"{badge} {raw_name}",
                font=FONT_SMALL,
                fg=COLOR_TEXT_PRIMARY,
                bg=row_bg,
                anchor="w"
            ).pack(side="left", fill="x", expand=True)

            # Sisa Saldo
            savings = item.get("savings", 0)
            savings_text = f"Rp {savings:,.0f}".replace(",", ".")
            color_sav = COLOR_SUCCESS if savings > 0 else COLOR_DANGER
            tk.Label(row, text=savings_text, font=FONT_TINY, fg=color_sav, bg=row_bg, width=14, anchor="e").pack(side="right")

            # Skor
            score_text = f"{item.get('score', 0)}"
            tk.Label(row, text=score_text, font=FONT_BODY_BOLD, fg=COLOR_PRIMARY, bg=row_bg, width=6, anchor="e").pack(side="right")
