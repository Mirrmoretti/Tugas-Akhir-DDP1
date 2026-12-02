"""
Layar Akhir / Rapor Hasil (End Screen)
Menampilkan evaluasi literasi keamanan siber, skor akhir, riwayat kasus, dan opsi main lagi.
Menggunakan konsep OOP (tk.Frame).
"""

import tkinter as tk
from config import (
    COLOR_SCREEN_BG, COLOR_STATUS_BAR, COLOR_CARD, COLOR_CARD_LIGHT,
    COLOR_PRIMARY, COLOR_PRIMARY_HOVER, COLOR_SUCCESS, COLOR_WARNING, COLOR_DANGER,
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_TEXT_MUTED,
    FONT_TITLE, FONT_SUBTITLE, FONT_BODY, FONT_BODY_BOLD, FONT_SMALL, FONT_TINY
)

DIFFICULTY_LABELS = {
    "pemula": "Pemula",
    "normal": "Normal",
    "ahli": "Ahli"
}


class EndScreen(tk.Frame):
    """Layar rapor akhir setelah menyelesaikan simulasi."""

    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLOR_SCREEN_BG)
        self.controller = controller
        self.game_state = None
        self.report_canvas = None
        self.scrollable_report = None
        self.canvas_window = None

        self.create_widgets()

    def create_widgets(self):
        self.outer_container = tk.Frame(self, bg=COLOR_SCREEN_BG, padx=16, pady=16)
        self.outer_container.pack(fill="both", expand=True)

        # Tombol Aksi (Tetap di bawah)
        self.btn_frame = tk.Frame(self.outer_container, bg=COLOR_SCREEN_BG)
        self.btn_frame.pack(fill="x", side="bottom", pady=(10, 0))

        btn_restart = tk.Button(
            self.btn_frame,
            text="🔄 Main Ulang (Tingkatkan Skor)",
            font=FONT_BODY_BOLD,
            bg=COLOR_PRIMARY,
            fg="#0F172A",
            activebackground=COLOR_PRIMARY_HOVER,
            bd=0,
            relief="flat",
            cursor="hand2",
            command=lambda: self.controller.show_start_screen()
        )
        btn_restart.pack(fill="x", ipady=8, pady=(0, 6))

        btn_leaderboard = tk.Button(
            self.btn_frame,
            text="🏆 Lihat Papan Skor (Leaderboard)",
            font=FONT_BODY,
            bg=COLOR_CARD,
            fg=COLOR_TEXT_PRIMARY,
            activebackground=COLOR_CARD_LIGHT,
            bd=0,
            relief="flat",
            cursor="hand2",
            command=self.controller.show_leaderboard_screen
        )
        btn_leaderboard.pack(fill="x", ipady=6)

        # Area Scrollable untuk Rapor & Riwayat Kasus
        scroll_wrapper = tk.Frame(self.outer_container, bg=COLOR_SCREEN_BG)
        scroll_wrapper.pack(fill="both", expand=True)

        self.report_canvas = tk.Canvas(scroll_wrapper, bg=COLOR_SCREEN_BG, highlightthickness=0)
        scrollbar = tk.Scrollbar(scroll_wrapper, orient="vertical", command=self.report_canvas.yview)
        self.scrollable_report = tk.Frame(self.report_canvas, bg=COLOR_SCREEN_BG)

        self.scrollable_report.bind(
            "<Configure>",
            lambda _e: self.report_canvas.configure(scrollregion=self.report_canvas.bbox("all"))
        )

        self.canvas_window = self.report_canvas.create_window((0, 0), window=self.scrollable_report, anchor="nw")
        self.report_canvas.bind(
            "<Configure>",
            lambda e: self.report_canvas.itemconfig(self.canvas_window, width=e.width)
        )
        self.report_canvas.configure(yscrollcommand=scrollbar.set)

        self.report_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.report_canvas.bind("<Enter>", self._bind_mousewheel)
        self.report_canvas.bind("<Leave>", self._unbind_mousewheel)

    def _on_mousewheel(self, event):
        if not self.report_canvas or not self.report_canvas.winfo_exists():
            return
        bbox = self.report_canvas.bbox("all")
        if not bbox or (bbox[3] - bbox[1]) <= self.report_canvas.winfo_height():
            return
        if getattr(event, "num", None) == 4:
            self.report_canvas.yview_scroll(-1, "units")
        elif getattr(event, "num", None) == 5:
            self.report_canvas.yview_scroll(1, "units")
        elif getattr(event, "delta", 0):
            self.report_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _bind_mousewheel(self, _event=None):
        self.report_canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self.report_canvas.bind_all("<Button-4>", self._on_mousewheel)
        self.report_canvas.bind_all("<Button-5>", self._on_mousewheel)

    def _unbind_mousewheel(self, _event=None):
        if self.report_canvas and self.report_canvas.winfo_exists():
            self.report_canvas.unbind_all("<MouseWheel>")
            self.report_canvas.unbind_all("<Button-4>")
            self.report_canvas.unbind_all("<Button-5>")

    def set_game_state(self, game_state):
        self.game_state = game_state
        self.render_report()

    def format_rupiah(self, amount: int) -> str:
        return f"Rp {amount:,.0f}".replace(",", ".")

    def render_report(self):
        # Bersihkan container jika ada widget lama
        for widget in self.scrollable_report.winfo_children():
            widget.destroy()

        if not self.game_state:
            return

        title_badge, description = self.game_state.calculate_final_rating()
        
        # Tentukan Ikon & Status Banner
        if self.game_state.end_reason == "bankrupt":
            status_icon = "💸💥"
            status_text = "SIMULASI BERAKHIR: SALDO HABIS!"
            badge_color = COLOR_DANGER
        elif self.game_state.end_reason == "zero_awareness":
            status_icon = "⚠️🔓"
            status_text = "SIMULASI BERAKHIR: PERANGKAT DIBOBOL!"
            badge_color = COLOR_WARNING
        else:
            status_icon = "🏆🛡️"
            status_text = "SIMULASI SELESAI DENGAN SUKSES!"
            badge_color = COLOR_SUCCESS

        # Icon
        tk.Label(self.scrollable_report, text=status_icon, font=("Segoe UI Emoji", 34), bg=COLOR_SCREEN_BG).pack(pady=(2, 2))

        # Status text
        tk.Label(self.scrollable_report, text=status_text, font=FONT_SUBTITLE, fg=badge_color, bg=COLOR_SCREEN_BG).pack()

        # Gelar / Badge Evaluasi
        tk.Label(
            self.scrollable_report,
            text=f"🎖️ {title_badge}",
            font=("Segoe UI", 13, "bold"),
            fg=COLOR_PRIMARY,
            bg=COLOR_SCREEN_BG
        ).pack(pady=(4, 2))

        tk.Label(
            self.scrollable_report,
            text=description,
            font=FONT_SMALL,
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_SCREEN_BG,
            wraplength=375,
            justify="center"
        ).pack(pady=(0, 12))

        # Card Statistik Pemain
        stats_card = tk.Frame(self.scrollable_report, bg=COLOR_CARD, padx=14, pady=12)
        stats_card.pack(fill="x", pady=(0, 12))

        tk.Label(
            stats_card,
            text="📊 Rapor Hasil Pelatihan:",
            font=FONT_BODY_BOLD,
            fg=COLOR_TEXT_PRIMARY,
            bg=COLOR_CARD,
            anchor="w"
        ).pack(fill="x", pady=(0, 6))

        diff_label = DIFFICULTY_LABELS.get(self.game_state.difficulty, "Normal")
        stat_items = [
            ("Nama Agen", self.game_state.player_name, COLOR_TEXT_PRIMARY),
            ("Mode Kesulitan", diff_label, COLOR_PRIMARY),
            ("Total Skor", f"{self.game_state.score} Poin", COLOR_PRIMARY),
            ("Sisa Tabungan", self.format_rupiah(self.game_state.savings), COLOR_SUCCESS if self.game_state.savings > 0 else COLOR_DANGER),
            ("Tingkat Waspada", f"{self.game_state.awareness}%", COLOR_TEXT_PRIMARY),
            ("Keputusan Tepat", f"{self.game_state.correct_choices} Kasus", COLOR_SUCCESS),
            ("Keputusan Hati-hati", f"{self.game_state.cautious_choices} Kasus", COLOR_WARNING),
            ("Jebakan Terkena", f"{self.game_state.traps_triggered} Kasus", COLOR_DANGER if self.game_state.traps_triggered > 0 else COLOR_SUCCESS)
        ]

        for label, val, color in stat_items:
            row = tk.Frame(stats_card, bg=COLOR_CARD)
            row.pack(fill="x", pady=2)

            tk.Label(row, text=label, font=FONT_SMALL, fg=COLOR_TEXT_SECONDARY, bg=COLOR_CARD).pack(side="left")
            tk.Label(row, text=val, font=FONT_BODY_BOLD, fg=color, bg=COLOR_CARD).pack(side="right")

        # Riwayat Kasus Sesi Ini
        if self.game_state.history:
            history_card = tk.Frame(self.scrollable_report, bg=COLOR_CARD, padx=14, pady=12)
            history_card.pack(fill="x", pady=(0, 12))

            tk.Label(
                history_card,
                text="📋 Riwayat Kasus Sesi Ini:",
                font=FONT_BODY_BOLD,
                fg=COLOR_TEXT_PRIMARY,
                bg=COLOR_CARD,
                anchor="w"
            ).pack(fill="x", pady=(0, 6))

            status_styles = {
                "success": ("✅ Tepat", COLOR_SUCCESS),
                "cautious": ("⚠️ Hati-hati", COLOR_WARNING),
                "trap": ("❌ Terjebak", COLOR_DANGER),
                "timeout": ("⏰ Waktu Habis", COLOR_DANGER)
            }

            for idx, entry in enumerate(self.game_state.history, start=1):
                outcome = entry.get("outcome_type", "trap")
                badge_text, badge_fg = status_styles.get(outcome, ("❌ Terjebak", COLOR_DANGER))
                item_box = tk.Frame(history_card, bg="#1E293B", padx=10, pady=8)
                item_box.pack(fill="x", pady=3)

                top = tk.Frame(item_box, bg="#1E293B")
                top.pack(fill="x")

                sender = entry.get("sender_name") or entry.get("category") or f"Kasus #{idx}"
                tk.Label(
                    top,
                    text=f"{idx}. {sender}",
                    font=FONT_TINY,
                    fg=COLOR_TEXT_PRIMARY,
                    bg="#1E293B",
                    anchor="w"
                ).pack(side="left")

                tk.Label(
                    top,
                    text=badge_text,
                    font=FONT_TINY,
                    fg=badge_fg,
                    bg="#1E293B",
                    anchor="e"
                ).pack(side="right")

                choice_display = entry.get("choice_clean_text") or entry.get("choice_text", "-")
                tk.Label(
                    item_box,
                    text=f"Aksi: {choice_display}",
                    font=FONT_TINY,
                    fg=COLOR_TEXT_SECONDARY,
                    bg="#1E293B",
                    wraplength=340,
                    justify="left",
                    anchor="w"
                ).pack(fill="x", pady=(2, 2))

                delta_money = entry.get("money_delta", 0)
                score_gain = entry.get("score_gain", 0)
                money_str = self.format_rupiah(delta_money) if delta_money != 0 else "Rp 0"
                tk.Label(
                    item_box,
                    text=f"Kategori: {entry.get('category', '-')} • Saldo: {money_str} • Skor: +{score_gain}",
                    font=FONT_TINY,
                    fg=COLOR_TEXT_MUTED,
                    bg="#1E293B",
                    wraplength=340,
                    justify="left",
                    anchor="w"
                ).pack(fill="x")

        # Rangkuman Pembelajaran Utama (Edukatif)
        tips_box = tk.Frame(self.scrollable_report, bg="#0F172A", padx=12, pady=10)
        tips_box.pack(fill="x", pady=(0, 6))

        tk.Label(
            tips_box,
            text="📌 3 Prinsip Dasar Anti-Scam:",
            font=FONT_BODY_BOLD,
            fg=COLOR_WARNING,
            bg="#0F172A",
            anchor="w"
        ).pack(fill="x", pady=(0, 4))

        principles = [
            "1. JANGAN PERNAH instal file berformat .apk dari chat.",
            "2. Kode OTP dan PIN perbankan adalah rahasia mutlak.",
            "3. Verifikasi ulang ke nomor lama sebelum transfer uang darurat."
        ]

        for p in principles:
            tk.Label(
                tips_box,
                text=p,
                font=FONT_SMALL,
                fg=COLOR_TEXT_SECONDARY,
                bg="#0F172A",
                anchor="w",
                justify="left"
            ).pack(fill="x", pady=1)

        self.report_canvas.yview_moveto(0)
