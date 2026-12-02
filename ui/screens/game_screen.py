"""
Layar Permainan Utama (Game Screen)
Simulasi smartphone interaktif dengan chat bubble, status bar dinamis,
inspeksi pengirim & lampiran, mode kesulitan, dan modal feedback edukasi.
Menggunakan konsep OOP (tk.Frame) dengan Python & Tkinter murni.
"""

from datetime import datetime
import random
import tkinter as tk
from tkinter import messagebox
from urllib.parse import urlparse

from config import (
    COLOR_SCREEN_BG, COLOR_STATUS_BAR, COLOR_CARD, COLOR_CARD_LIGHT,
    COLOR_PRIMARY, COLOR_PRIMARY_HOVER, COLOR_SUCCESS, COLOR_WARNING, COLOR_DANGER,
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_TEXT_MUTED,
    COLOR_BUBBLE_PLAYER, COLOR_ATTACHMENT_BG, COLOR_ATTACHMENT_IMAGE, COLOR_ATTACHMENT_AUDIO,
    FONT_TITLE, FONT_SUBTITLE, FONT_BODY, FONT_BODY_BOLD, FONT_SMALL, FONT_TINY,
    DIFFICULTY_PEMULA, DIFFICULTY_AHLI, EXPERT_TIMER_SECONDS
)
from utils.sound_helper import is_muted, toggle_mute, play_notification


class GameScreen(tk.Frame):
    """Layar utama permainan simulasi smartphone."""

    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLOR_SCREEN_BG)
        self.controller = controller
        self.game_state = None

        self._after_ids = []
        self._timer_after_id = None
        self._session_token = 0
        self._remaining_seconds = 0
        self._choice_locked = False
        self._choice_buttons = []
        self._typing_bubble = None
        self._active_scenario = None

        # Build UI Container
        self.create_widgets()

    def cancel_pending_tasks(self):
        """Membatalkan seluruh animasi dan timer yang masih terjadwal."""
        self._session_token += 1
        for after_id in self._after_ids:
            try:
                self.after_cancel(after_id)
            except Exception:
                pass
        self._after_ids.clear()

        if self._timer_after_id is not None:
            try:
                self.after_cancel(self._timer_after_id)
            except Exception:
                pass
            self._timer_after_id = None

    def _schedule(self, delay_ms: int, callback):
        """Menjadwalkan aksi aman yang otomatis batal jika sesi/skenario berganti."""
        token = self._session_token

        def _wrapped():
            if token == self._session_token and self.winfo_exists():
                callback()

        after_id = self.after(delay_ms, _wrapped)
        self._after_ids.append(after_id)
        return after_id

    def set_game_state(self, game_state):
        self.cancel_pending_tasks()
        self.game_state = game_state
        self._sync_mute_button()
        play_notification()
        self.render_current_scenario()

    def create_widgets(self):
        # 1. Phone Top Bar (Kontrol Sesi, Status HP, Saldo, & Awareness Meter)
        self.status_bar_frame = tk.Frame(self, bg=COLOR_STATUS_BAR, padx=12, pady=6)
        self.status_bar_frame.pack(fill="x")

        # Baris atas: Tombol Menu, Jam, Sinyal/Baterai, & Tombol Mute
        top_meta = tk.Frame(self.status_bar_frame, bg=COLOR_STATUS_BAR)
        top_meta.pack(fill="x")

        self.btn_back_menu = tk.Button(
            top_meta,
            text="⬅️ Menu",
            font=FONT_TINY,
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_CARD,
            activebackground=COLOR_CARD_LIGHT,
            activeforeground=COLOR_TEXT_PRIMARY,
            bd=0,
            relief="flat",
            padx=6,
            pady=1,
            cursor="hand2",
            command=self.confirm_exit_to_menu
        )
        self.btn_back_menu.pack(side="left", padx=(0, 8))

        self.time_label = tk.Label(top_meta, text="14:30", font=FONT_TINY, fg=COLOR_TEXT_SECONDARY, bg=COLOR_STATUS_BAR)
        self.time_label.pack(side="left")

        self.btn_mute = tk.Button(
            top_meta,
            text="🔊",
            font=FONT_TINY,
            fg=COLOR_TEXT_PRIMARY,
            bg=COLOR_CARD,
            activebackground=COLOR_CARD_LIGHT,
            bd=0,
            relief="flat",
            padx=6,
            pady=1,
            cursor="hand2",
            command=self.on_toggle_mute
        )
        self.btn_mute.pack(side="right", padx=(6, 0))

        self.battery_label = tk.Label(top_meta, text="📶 4G  🔋 95%", font=FONT_TINY, fg=COLOR_TEXT_SECONDARY, bg=COLOR_STATUS_BAR)
        self.battery_label.pack(side="right")

        # Baris tengah: Saldo Tabungan, Timer (Ahli), & Persentase Awareness
        stats_frame = tk.Frame(self.status_bar_frame, bg=COLOR_STATUS_BAR)
        stats_frame.pack(fill="x", pady=(6, 3))

        self.lbl_savings = tk.Label(
            stats_frame,
            text="💰 Saldo: Rp 5.000.000",
            font=FONT_BODY_BOLD,
            fg=COLOR_SUCCESS,
            bg=COLOR_STATUS_BAR
        )
        self.lbl_savings.pack(side="left")

        self.lbl_awareness = tk.Label(
            stats_frame,
            text="🛡️ Waspada: 70%",
            font=FONT_BODY_BOLD,
            fg=COLOR_PRIMARY,
            bg=COLOR_STATUS_BAR
        )
        self.lbl_awareness.pack(side="right")

        self.lbl_timer = tk.Label(
            stats_frame,
            text="",
            font=FONT_TINY,
            fg=COLOR_WARNING,
            bg=COLOR_STATUS_BAR,
            padx=6
        )
        self.lbl_timer.pack(side="right")

        # Awareness Progress Bar Visual
        self.awareness_bar_canvas = tk.Canvas(
            self.status_bar_frame,
            height=8,
            bg=COLOR_SCREEN_BG,
            highlightthickness=0
        )
        self.awareness_bar_canvas.pack(fill="x", pady=(0, 4))
        self.awareness_bar_canvas.bind("<Configure>", lambda _e: self._draw_awareness_bar())

        # Indikator Progress Kasus
        self.lbl_progress = tk.Label(
            self.status_bar_frame,
            text="Kasus 1 dari 8",
            font=FONT_TINY,
            fg=COLOR_TEXT_MUTED,
            bg=COLOR_STATUS_BAR
        )
        self.lbl_progress.pack(pady=(1, 0))

        # 2. Chat Header (Info Pengirim Chat - Dapat Diklik untuk Inspeksi)
        self.chat_header = tk.Frame(self, bg=COLOR_CARD, padx=12, pady=8, cursor="hand2")
        self.chat_header.pack(fill="x")

        self.lbl_avatar = tk.Label(
            self.chat_header,
            text="👤",
            font=("Segoe UI Emoji", 20),
            bg=COLOR_CARD,
            cursor="hand2"
        )
        self.lbl_avatar.pack(side="left", padx=(0, 10))

        header_text_frame = tk.Frame(self.chat_header, bg=COLOR_CARD, cursor="hand2")
        header_text_frame.pack(side="left", fill="both", expand=True)

        self.lbl_sender_name = tk.Label(
            header_text_frame,
            text="Nama Pengirim",
            font=FONT_BODY_BOLD,
            fg=COLOR_TEXT_PRIMARY,
            bg=COLOR_CARD,
            anchor="w",
            cursor="hand2"
        )
        self.lbl_sender_name.pack(fill="x")

        sender_sub_frame = tk.Frame(header_text_frame, bg=COLOR_CARD, cursor="hand2")
        sender_sub_frame.pack(fill="x")

        self.lbl_sender_number = tk.Label(
            sender_sub_frame,
            text="+62 8xx-xxxx-xxxx",
            font=FONT_TINY,
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_CARD,
            anchor="w",
            cursor="hand2"
        )
        self.lbl_sender_number.pack(side="left")

        self.lbl_sender_info_badge = tk.Label(
            sender_sub_frame,
            text="ⓘ Info Pengirim",
            font=FONT_TINY,
            fg=COLOR_PRIMARY,
            bg=COLOR_CARD,
            padx=6,
            cursor="hand2"
        )
        self.lbl_sender_info_badge.pack(side="right")

        for widget in (
            self.chat_header, self.lbl_avatar, header_text_frame,
            self.lbl_sender_name, sender_sub_frame, self.lbl_sender_number,
            self.lbl_sender_info_badge
        ):
            widget.bind("<Button-1>", self._on_sender_header_clicked)

        # 3. Chat Messages Area (Scrollable Canvas + MouseWheel)
        self.chat_container = tk.Frame(self, bg=COLOR_SCREEN_BG)
        self.chat_container.pack(fill="both", expand=True, padx=10, pady=6)

        self.chat_canvas = tk.Canvas(self.chat_container, bg=COLOR_SCREEN_BG, highlightthickness=0)
        self.chat_scrollbar = tk.Scrollbar(self.chat_container, orient="vertical", command=self.chat_canvas.yview)
        self.scrollable_chat = tk.Frame(self.chat_canvas, bg=COLOR_SCREEN_BG)

        self.scrollable_chat.bind(
            "<Configure>",
            lambda _e: self.chat_canvas.configure(scrollregion=self.chat_canvas.bbox("all"))
        )

        self.canvas_window = self.chat_canvas.create_window((0, 0), window=self.scrollable_chat, anchor="nw", width=416)
        self.chat_canvas.bind(
            "<Configure>",
            lambda e: self.chat_canvas.itemconfig(self.canvas_window, width=e.width)
        )
        self.chat_canvas.configure(yscrollcommand=self.chat_scrollbar.set)

        self.chat_canvas.pack(side="left", fill="both", expand=True)
        self.chat_scrollbar.pack(side="right", fill="y")

        self.chat_canvas.bind("<Enter>", self._bind_chat_mousewheel)
        self.chat_canvas.bind("<Leave>", self._unbind_chat_mousewheel)

        # 4. Action Area (Pilihan Keputusan Pemain)
        self.action_frame = tk.Frame(self, bg=COLOR_STATUS_BAR, padx=12, pady=10)
        self.action_frame.pack(fill="x", side="bottom")

        self.lbl_action_prompt = tk.Label(
            self.action_frame,
            text="💡 Tentukan Tindakanmu:",
            font=FONT_BODY_BOLD,
            fg=COLOR_TEXT_PRIMARY,
            bg=COLOR_STATUS_BAR,
            anchor="w"
        )
        self.lbl_action_prompt.pack(fill="x", pady=(0, 6))

        self.choice_buttons_frame = tk.Frame(self.action_frame, bg=COLOR_STATUS_BAR)
        self.choice_buttons_frame.pack(fill="x")

    def _on_chat_mousewheel(self, event):
        if not self.chat_canvas.winfo_exists():
            return
        bbox = self.chat_canvas.bbox("all")
        if not bbox or (bbox[3] - bbox[1]) <= self.chat_canvas.winfo_height():
            return
        if getattr(event, "num", None) == 4:
            self.chat_canvas.yview_scroll(-1, "units")
        elif getattr(event, "num", None) == 5:
            self.chat_canvas.yview_scroll(1, "units")
        elif getattr(event, "delta", 0):
            self.chat_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _bind_chat_mousewheel(self, _event=None):
        self.chat_canvas.bind_all("<MouseWheel>", self._on_chat_mousewheel)
        self.chat_canvas.bind_all("<Button-4>", self._on_chat_mousewheel)
        self.chat_canvas.bind_all("<Button-5>", self._on_chat_mousewheel)

    def _unbind_chat_mousewheel(self, _event=None):
        if self.chat_canvas.winfo_exists():
            self.chat_canvas.unbind_all("<MouseWheel>")
            self.chat_canvas.unbind_all("<Button-4>")
            self.chat_canvas.unbind_all("<Button-5>")

    def _sync_mute_button(self):
        self.btn_mute.config(text="🔇" if is_muted() else "🔊")

    def on_toggle_mute(self):
        toggle_mute()
        self._sync_mute_button()

    def confirm_exit_to_menu(self):
        """Konfirmasi sebelum kembali ke menu utama dari tengah sesi."""
        confirm = messagebox.askyesno(
            "Keluar ke Menu Utama",
            "Progres simulasi sesi ini belum selesai dan tidak akan disimpan. Kembali ke menu utama?"
        )
        if confirm:
            self.cancel_pending_tasks()
            self.controller.show_start_screen()

    def format_rupiah(self, amount: int) -> str:
        """Helper untuk format mata uang Rupiah."""
        return f"Rp {amount:,.0f}".replace(",", ".")

    def _draw_awareness_bar(self):
        """Menggambar progress bar visual untuk Awareness Meter."""
        if not self.game_state or not self.awareness_bar_canvas.winfo_exists():
            return
        canvas = self.awareness_bar_canvas
        canvas.delete("all")
        width = max(canvas.winfo_width(), 10)
        height = max(canvas.winfo_height(), 8)
        aw = self.game_state.awareness
        fill_color = COLOR_SUCCESS if aw >= 60 else (COLOR_WARNING if aw >= 30 else COLOR_DANGER)
        canvas.create_rectangle(0, 0, width, height, fill="#1E293B", outline="")
        fill_width = int((aw / 100) * width)
        if fill_width > 0:
            canvas.create_rectangle(0, 0, fill_width, height, fill=fill_color, outline="")

    def _update_status_bar(self):
        """Memperbarui indikator saldo, awareness, bar, jam, baterai, dan progress."""
        if not self.game_state:
            return
        scenario = self.game_state.current_scenario
        now_str = datetime.now().strftime("%H:%M")
        battery = max(15, 95 - self.game_state.current_index * 3)
        self.time_label.config(text=now_str)
        self.battery_label.config(text=f"📶 4G  🔋 {battery}%")

        sav_color = COLOR_SUCCESS if self.game_state.savings > 1_000_000 else (
            COLOR_WARNING if self.game_state.savings > 0 else COLOR_DANGER
        )
        self.lbl_savings.config(text=f"💰 Saldo: {self.format_rupiah(self.game_state.savings)}", fg=sav_color)

        aw = self.game_state.awareness
        aw_color = COLOR_SUCCESS if aw >= 60 else (COLOR_WARNING if aw >= 30 else COLOR_DANGER)
        self.lbl_awareness.config(text=f"🛡️ Waspada: {aw}%", fg=aw_color)
        self._draw_awareness_bar()

        base_progress = f"Kasus {self.game_state.current_index + 1} dari {self.game_state.total_scenarios}"
        if scenario and self.game_state.difficulty == DIFFICULTY_PEMULA:
            self.lbl_progress.config(text=f"{base_progress} • 💡 Hint: {scenario.category}")
        else:
            self.lbl_progress.config(text=base_progress)

    def _start_expert_timer(self):
        """Memulai hitung mundur timer per kasus untuk mode Ahli."""
        if not self.game_state or self.game_state.difficulty != DIFFICULTY_AHLI:
            self.lbl_timer.config(text="")
            return
        self._remaining_seconds = EXPERT_TIMER_SECONDS
        self._tick_expert_timer()

    def _tick_expert_timer(self):
        if self._choice_locked or not self.game_state or self.game_state.difficulty != DIFFICULTY_AHLI:
            return
        color = COLOR_DANGER if self._remaining_seconds <= 10 else COLOR_WARNING
        self.lbl_timer.config(text=f"⏱️ {self._remaining_seconds}s", fg=color)
        if self._remaining_seconds <= 0:
            self._handle_timeout()
            return
        self._remaining_seconds -= 1
        token = self._session_token

        def _next_tick():
            if token == self._session_token and self.winfo_exists():
                self._tick_expert_timer()

        self._timer_after_id = self.after(1000, _next_tick)

    def _stop_expert_timer(self):
        if self._timer_after_id is not None:
            try:
                self.after_cancel(self._timer_after_id)
            except Exception:
                pass
            self._timer_after_id = None

    def _handle_timeout(self):
        if self._choice_locked or not self.game_state:
            return
        self._choice_locked = True
        self._stop_expert_timer()
        for btn in self._choice_buttons:
            btn.config(state="disabled")
        result = self.game_state.apply_timeout()
        self._update_status_bar()
        self.show_feedback_modal(result)

    def render_current_scenario(self):
        """Memperbarui tampilan dengan skenario kasus saat ini secara bertahap."""
        if not self.game_state:
            return

        scenario = self.game_state.current_scenario
        if not scenario:
            return

        self.cancel_pending_tasks()
        self._active_scenario = scenario
        self._choice_locked = True
        self._choice_buttons = []

        self._update_status_bar()
        if self.game_state.difficulty == DIFFICULTY_AHLI:
            self.lbl_timer.config(text=f"⏱️ {EXPERT_TIMER_SECONDS}s", fg=COLOR_WARNING)
        else:
            self.lbl_timer.config(text="")

        # Update Header Info tanpa spoiler sender_tag
        self.lbl_avatar.config(text=scenario.avatar_icon)
        self.lbl_sender_name.config(text=scenario.sender_name)
        self.lbl_sender_number.config(text=scenario.sender_number)

        # Bersihkan pesan dan tombol lama
        for widget in self.scrollable_chat.winfo_children():
            widget.destroy()
        for widget in self.choice_buttons_frame.winfo_children():
            widget.destroy()

        self.lbl_action_prompt.config(text="⏳ Pesan sedang masuk...")

        # Date separator bubble
        now_str = datetime.now().strftime("%H:%M")
        date_lbl = tk.Label(
            self.scrollable_chat,
            text=f"— Hari Ini {now_str} —",
            font=FONT_TINY,
            fg=COLOR_TEXT_MUTED,
            bg=COLOR_SCREEN_BG
        )
        date_lbl.pack(pady=(4, 8))

        # Typing indicator sementara
        self._typing_bubble = tk.Frame(self.scrollable_chat, bg=COLOR_CARD, padx=10, pady=6)
        self._typing_bubble.pack(anchor="w", pady=4)
        tk.Label(
            self._typing_bubble,
            text="••• Sedang mengetik...",
            font=FONT_SMALL,
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_CARD
        ).pack()

        # Render pesan masuk satu per satu dengan jeda singkat
        delay = 180
        for msg in scenario.messages:
            self._schedule(delay, lambda m=msg: self._append_incoming_bubble(m))
            delay += 260

        self._schedule(delay, lambda s=scenario: self._finalize_scenario_render(s))
        self.chat_canvas.yview_moveto(0)

    def _append_incoming_bubble(self, msg: str):
        """Menambahkan bubble pesan lawan bicara sebelum typing indicator."""
        bubble = tk.Frame(self.scrollable_chat, bg=COLOR_CARD, padx=12, pady=8)
        if self._typing_bubble and self._typing_bubble.winfo_exists():
            bubble.pack(anchor="w", pady=4, padx=(0, 28), before=self._typing_bubble)
        else:
            bubble.pack(anchor="w", pady=4, padx=(0, 28))

        msg_label = tk.Label(
            bubble,
            text=msg,
            font=FONT_BODY,
            fg=COLOR_TEXT_PRIMARY,
            bg=COLOR_CARD,
            wraplength=330,
            justify="left"
        )
        msg_label.pack(anchor="w")
        self._scroll_chat_to_bottom()

    def _finalize_scenario_render(self, scenario):
        """Menghapus typing indicator, merender lampiran, dan menampilkan pilihan acak."""
        if self._typing_bubble and self._typing_bubble.winfo_exists():
            self._typing_bubble.destroy()
            self._typing_bubble = None

        if scenario.attachment:
            self._render_attachment_card(scenario.attachment)

        self.lbl_action_prompt.config(text="💡 Tentukan Tindakanmu:")
        shuffled_choices = list(scenario.choices)
        random.shuffle(shuffled_choices)

        for idx, choice in enumerate(shuffled_choices):
            btn_text = f"{idx + 1}. {choice.clean_text}"
            btn = tk.Button(
                self.choice_buttons_frame,
                text=btn_text,
                font=FONT_BODY,
                bg=COLOR_CARD,
                fg=COLOR_TEXT_PRIMARY,
                activebackground=COLOR_CARD_LIGHT,
                activeforeground=COLOR_TEXT_PRIMARY,
                bd=0,
                relief="flat",
                cursor="hand2",
                wraplength=390,
                justify="left",
                anchor="w",
                padx=10,
                pady=6,
                command=lambda c=choice: self.handle_choice_selected(c)
            )
            btn.pack(fill="x", pady=3)
            self._choice_buttons.append(btn)

        self._choice_locked = False
        self._scroll_chat_to_bottom()
        self._start_expert_timer()

    def _render_attachment_card(self, att: dict):
        """Merender kartu lampiran sesuai tipe ('apk', 'link', 'image', 'audio') dan bisa diklik."""
        att_type = att.get("type", "link")
        att_name = att.get("name", "")
        att_size = att.get("size", "-")

        style_map = {
            "apk": ("📦⚠️", "#E11D48", "#F87171", "Aplikasi Android (.APK)"),
            "link": ("🔗🌐", COLOR_PRIMARY, COLOR_PRIMARY, "Tautan Website"),
            "image": ("🖼️📷", COLOR_ATTACHMENT_IMAGE, "#D8B4FE", "Lampiran Gambar / QR"),
            "audio": ("🎙️🔊", COLOR_ATTACHMENT_AUDIO, "#5EEAD4", "Pesan Suara (Audio)"),
        }
        icon_text, border_color, title_color, type_label = style_map.get(
            att_type,
            ("📎", COLOR_PRIMARY, COLOR_PRIMARY, "Lampiran")
        )

        att_frame = tk.Frame(
            self.scrollable_chat,
            bg=COLOR_ATTACHMENT_BG,
            highlightbackground=border_color,
            highlightthickness=1,
            padx=10,
            pady=8,
            cursor="hand2"
        )
        att_frame.pack(anchor="w", pady=6, padx=(0, 28), fill="x")

        top_row = tk.Frame(att_frame, bg=COLOR_ATTACHMENT_BG, cursor="hand2")
        top_row.pack(fill="x")

        att_icon = tk.Label(top_row, text=icon_text, font=("Segoe UI Emoji", 16), bg=COLOR_ATTACHMENT_BG, cursor="hand2")
        att_icon.pack(side="left", padx=(0, 8))

        att_info = tk.Frame(top_row, bg=COLOR_ATTACHMENT_BG, cursor="hand2")
        att_info.pack(side="left", fill="both", expand=True)

        lbl_name = tk.Label(
            att_info,
            text=att_name,
            font=FONT_BODY_BOLD,
            fg=title_color,
            bg=COLOR_ATTACHMENT_BG,
            anchor="w",
            wraplength=275,
            cursor="hand2"
        )
        lbl_name.pack(fill="x")

        lbl_meta = tk.Label(
            att_info,
            text=f"{type_label} • {att_size} • 🔍 Ketuk untuk inspeksi",
            font=FONT_TINY,
            fg=COLOR_TEXT_MUTED,
            bg=COLOR_ATTACHMENT_BG,
            anchor="w",
            cursor="hand2"
        )
        lbl_meta.pack(fill="x")

        extra_widgets = []
        if att_type == "image":
            preview_box = tk.Frame(att_frame, bg="#1E293B", padx=8, pady=6, cursor="hand2")
            preview_box.pack(fill="x", pady=(6, 0))
            lbl_preview = tk.Label(
                preview_box,
                text="▦ [ Pratinjau Gambar / Kode QRIS ] ▦",
                font=FONT_SMALL,
                fg="#E9D5FF",
                bg="#1E293B",
                cursor="hand2"
            )
            lbl_preview.pack()
            extra_widgets.extend([preview_box, lbl_preview])
        elif att_type == "audio":
            wave_box = tk.Frame(att_frame, bg="#134E4A", padx=8, pady=5, cursor="hand2")
            wave_box.pack(fill="x", pady=(6, 0))
            lbl_wave = tk.Label(
                wave_box,
                text="▶  ▁▃▆▄▇▃▅▂▆▄▃▁  0:18 (Voice Note)",
                font=FONT_SMALL,
                fg="#99F6E4",
                bg="#134E4A",
                cursor="hand2"
            )
            lbl_wave.pack(anchor="w")
            extra_widgets.extend([wave_box, lbl_wave])

        for w in [att_frame, top_row, att_icon, att_info, lbl_name, lbl_meta, *extra_widgets]:
            w.bind("<Button-1>", lambda _e, a=att: self.show_attachment_inspection_modal(a))

    def _scroll_chat_to_bottom(self):
        self.chat_canvas.update_idletasks()
        self.chat_canvas.configure(scrollregion=self.chat_canvas.bbox("all"))
        self.chat_canvas.yview_moveto(1.0)

    def _on_sender_header_clicked(self, _event=None):
        if self._active_scenario:
            self.show_sender_inspection_modal(self._active_scenario)

    def show_sender_inspection_modal(self, scenario):
        """Menampilkan modal inspeksi detail kontak pengirim tanpa membocorkan jawaban."""
        modal = tk.Toplevel(self)
        modal.title("Inspeksi Pengirim")
        modal.geometry("390x340")
        modal.configure(bg=COLOR_SCREEN_BG)
        modal.transient(self.winfo_toplevel())
        modal.grab_set()

        main_x = self.winfo_toplevel().winfo_x()
        main_y = self.winfo_toplevel().winfo_y()
        modal.geometry(f"+{main_x + 35}+{main_y + 160}")

        container = tk.Frame(modal, bg=COLOR_SCREEN_BG, padx=16, pady=16)
        container.pack(fill="both", expand=True)

        tk.Label(
            container,
            text=f"{scenario.avatar_icon} Detail Identitas Pengirim",
            font=FONT_SUBTITLE,
            fg=COLOR_PRIMARY,
            bg=COLOR_SCREEN_BG
        ).pack(pady=(0, 10))

        # Status Buku Kontak netral (tanpa membocorkan palsu/asli)
        tag = scenario.sender_tag
        if "Kontak Tersimpan" in tag:
            contact_status = "Tersimpan di Buku Kontak HP"
        elif any(k in tag for k in ("Terverifikasi", "Perangkat Sendiri", "Notifikasi Resmi", "Peringatan Sistem Resmi")):
            contact_status = "Kanal Resmi / Notifikasi Sistem"
        else:
            contact_status = "Tidak Tersimpan di Buku Kontak"

        # Klasifikasi format saluran dari sender_number
        num = scenario.sender_number.strip()
        if "@" in num or "@" in scenario.sender_name:
            channel_type = "Alamat Email"
        elif num.startswith("+62 8") or num.startswith("08"):
            channel_type = "Nomor Seluler Pribadi (GSM)"
        elif any(k in num.lower() for k in ("system", "notifikasi", "play", "chrome", "sms")):
            channel_type = "Notifikasi Sistem / SMS Sender ID"
        else:
            channel_type = "Nomor Telepon / ID Pengirim Eksternal"

        info_card = tk.Frame(container, bg=COLOR_CARD, padx=12, pady=10)
        info_card.pack(fill="x", pady=(0, 10))

        rows = [
            ("Nama Tampilan", scenario.sender_name),
            ("Nomor / Alamat", scenario.sender_number),
            ("Status Kontak", contact_status),
            ("Tipe Saluran", channel_type)
        ]
        for label, val in rows:
            row = tk.Frame(info_card, bg=COLOR_CARD)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=f"{label}:", font=FONT_TINY, fg=COLOR_TEXT_MUTED, bg=COLOR_CARD, width=14, anchor="w").pack(side="left")
            tk.Label(row, text=val, font=FONT_SMALL, fg=COLOR_TEXT_PRIMARY, bg=COLOR_CARD, wraplength=210, justify="left", anchor="w").pack(side="left", fill="x", expand=True)

        tip_box = tk.Frame(container, bg="#0F172A", padx=10, pady=8)
        tip_box.pack(fill="x", pady=(0, 10))
        tk.Label(
            tip_box,
            text="🔎 Tips Verifikasi: Periksa apakah nomor seluler biasa mengaku sebagai bank/instansi, dan verifikasi ke nomor lama yang tersimpan jika pengirim mengaku kerabat.",
            font=FONT_TINY,
            fg=COLOR_TEXT_SECONDARY,
            bg="#0F172A",
            wraplength=330,
            justify="left"
        ).pack(fill="x")

        tk.Button(
            container,
            text="Tutup Inspeksi",
            font=FONT_BODY_BOLD,
            bg=COLOR_PRIMARY,
            fg="#0F172A",
            activebackground=COLOR_PRIMARY_HOVER,
            bd=0,
            relief="flat",
            cursor="hand2",
            command=modal.destroy
        ).pack(fill="x", ipady=7, side="bottom")

    def show_attachment_inspection_modal(self, att: dict):
        """Menampilkan detail teknis lampiran (domain URL, ekstensi APK, pratinjau QR/audio)."""
        att_type = att.get("type", "link")
        att_name = att.get("name", "")
        att_size = att.get("size", "-")

        modal = tk.Toplevel(self)
        modal.title("Inspeksi Lampiran")
        modal.geometry("400x390")
        modal.configure(bg=COLOR_SCREEN_BG)
        modal.transient(self.winfo_toplevel())
        modal.grab_set()

        main_x = self.winfo_toplevel().winfo_x()
        main_y = self.winfo_toplevel().winfo_y()
        modal.geometry(f"+{main_x + 30}+{main_y + 140}")

        container = tk.Frame(modal, bg=COLOR_SCREEN_BG, padx=16, pady=16)
        container.pack(fill="both", expand=True)

        tk.Label(
            container,
            text="🔍 Hasil Inspeksi Lampiran",
            font=FONT_SUBTITLE,
            fg=COLOR_PRIMARY,
            bg=COLOR_SCREEN_BG
        ).pack(pady=(0, 10))

        card = tk.Frame(container, bg=COLOR_CARD, padx=12, pady=10)
        card.pack(fill="x", pady=(0, 10))

        details = [
            ("Nama Lampiran", att_name),
            ("Tipe / Ukuran", f"{att_type.upper()} ({att_size})")
        ]

        if att_type == "link":
            parsed = urlparse(att_name)
            scheme = parsed.scheme or "-"
            domain = parsed.netloc or "-"
            path = parsed.path or "/"
            details.extend([
                ("Protokol", f"{scheme.upper()} ({'Terenkripsi' if scheme == 'https' else 'Tidak Terenkripsi'})"),
                ("Domain Utama", domain),
                ("Path URL", path)
            ])
            note = "Cek domain utama dengan teliti: apakah milik resmi institusi atau memakai layanan hosting gratis/ekstensi mencurigakan."
        elif att_type == "apk":
            details.extend([
                ("Format Berkas", "Android Package (.apk) — File Instalasi Aplikasi"),
                ("Sumber", "Chat / Pihak Ketiga (Bukan Google Play Store)")
            ])
            note = "File .apk bukan gambar atau dokumen PDF. Menginstal .apk dari luar toko resmi berisiko menyadap SMS OTP & data perangkat."
        elif att_type == "image":
            details.extend([
                ("Format Berkas", "Berkas Gambar / Kode Pembayaran"),
                ("Konteks", "Pembayaran di luar sistem marketplace")
            ])
            note = "Sebelum memindai QRIS atau mengirim bukti bayar, pastikan transaksi berada di platform resmi dan nama merchant sesuai."
        else:  # audio
            details.extend([
                ("Format Berkas", "Pesan Suara (.ogg / Audio)"),
                ("Durasi Simulasi", "0:18 detik")
            ])
            note = "Suara dalam rekaman singkat berpotensi hasil kloning AI. Pastikan konfirmasi langsung lewat telepon ke nomor asli."

        for label, val in details:
            row = tk.Frame(card, bg=COLOR_CARD)
            row.pack(fill="x", pady=2)
            tk.Label(row, text=f"{label}:", font=FONT_TINY, fg=COLOR_TEXT_MUTED, bg=COLOR_CARD, width=14, anchor="w").pack(side="left")
            tk.Label(row, text=val, font=FONT_TINY, fg=COLOR_TEXT_PRIMARY, bg=COLOR_CARD, wraplength=220, justify="left", anchor="w").pack(side="left", fill="x", expand=True)

        if att_type == "image":
            qr_canvas = tk.Canvas(container, width=90, height=70, bg="#F8FAFC", highlightthickness=1, highlightbackground=COLOR_ATTACHMENT_IMAGE)
            qr_canvas.pack(pady=(0, 8))
            qr_canvas.create_rectangle(10, 10, 30, 30, fill="#0F172A")
            qr_canvas.create_rectangle(60, 10, 80, 30, fill="#0F172A")
            qr_canvas.create_rectangle(10, 40, 30, 60, fill="#0F172A")
            qr_canvas.create_rectangle(40, 26, 52, 38, fill="#0F172A")
            qr_canvas.create_rectangle(56, 44, 78, 58, fill="#0F172A")

        note_box = tk.Frame(container, bg="#0F172A", padx=10, pady=8)
        note_box.pack(fill="x", pady=(0, 10))
        tk.Label(
            note_box,
            text=f"ℹ️ {note}",
            font=FONT_TINY,
            fg=COLOR_TEXT_SECONDARY,
            bg="#0F172A",
            wraplength=340,
            justify="left"
        ).pack(fill="x")

        tk.Button(
            container,
            text="Tutup Inspeksi",
            font=FONT_BODY_BOLD,
            bg=COLOR_PRIMARY,
            fg="#0F172A",
            activebackground=COLOR_PRIMARY_HOVER,
            bd=0,
            relief="flat",
            cursor="hand2",
            command=modal.destroy
        ).pack(fill="x", ipady=7, side="bottom")

    def _append_player_reply_bubble(self, text: str):
        """Menampilkan bubble balasan pemain di sisi kanan area chat."""
        bubble = tk.Frame(self.scrollable_chat, bg=COLOR_BUBBLE_PLAYER, padx=12, pady=8)
        bubble.pack(anchor="e", pady=6, padx=(35, 0))

        tk.Label(
            bubble,
            text=text,
            font=FONT_BODY,
            fg="#FFFFFF",
            bg=COLOR_BUBBLE_PLAYER,
            wraplength=310,
            justify="left"
        ).pack(anchor="e")

        tk.Label(
            bubble,
            text="Kamu ✓✓",
            font=FONT_TINY,
            fg="#BAE6FD",
            bg=COLOR_BUBBLE_PLAYER
        ).pack(anchor="e", pady=(2, 0))

        self._scroll_chat_to_bottom()

    def handle_choice_selected(self, choice):
        """Memproses pilihan pemain, menampilkan bubble balasan, lalu modal edukasi."""
        if self._choice_locked:
            return
        self._choice_locked = True
        self._stop_expert_timer()

        for btn in self._choice_buttons:
            btn.config(state="disabled")

        self._append_player_reply_bubble(choice.clean_text)

        def _apply_and_show():
            result = self.game_state.apply_choice(choice)
            self._update_status_bar()
            self.show_feedback_modal(result)

        self._schedule(420, _apply_and_show)

    def show_feedback_modal(self, result: dict):
        """Menampilkan dialog edukasi (Red Flags & Tips Keamanan) dengan area scroll dan guard WM_DELETE_WINDOW."""
        choice = result["choice"]
        is_game_over = result["is_game_over"]

        modal = tk.Toplevel(self)
        modal.title("Analisis Keputusan")
        modal.geometry("420x580")
        modal.configure(bg=COLOR_SCREEN_BG)
        modal.transient(self.winfo_toplevel())
        modal.grab_set()

        main_x = self.winfo_toplevel().winfo_x()
        main_y = self.winfo_toplevel().winfo_y()
        modal.geometry(f"+{main_x + 20}+{main_y + 60}")

        closed = {"done": False}

        def close_and_proceed():
            if closed["done"]:
                return
            closed["done"] = True
            self.on_close_modal_and_proceed(modal, is_game_over)

        modal.protocol("WM_DELETE_WINDOW", close_and_proceed)

        outer = tk.Frame(modal, bg=COLOR_SCREEN_BG, padx=16, pady=14)
        outer.pack(fill="both", expand=True)

        # Bagian Atas (Tetap): Header + Stat Dampak
        header_color = COLOR_SUCCESS if choice.outcome_type == "success" else (
            COLOR_WARNING if choice.outcome_type == "cautious" else COLOR_DANGER
        )

        tk.Label(
            outer,
            text=choice.feedback_title,
            font=FONT_SUBTITLE,
            fg=header_color,
            bg=COLOR_SCREEN_BG,
            wraplength=380,
            justify="center"
        ).pack(pady=(0, 8))

        impact_frame = tk.Frame(outer, bg=COLOR_STATUS_BAR, padx=12, pady=8)
        impact_frame.pack(fill="x", pady=(0, 8))

        money_text = f"Saldo: {self.format_rupiah(choice.money_change)}" if choice.money_change != 0 else "Saldo: Tidak Berubah"
        money_color = COLOR_DANGER if choice.money_change < 0 else COLOR_SUCCESS
        tk.Label(impact_frame, text=money_text, font=FONT_BODY_BOLD, fg=money_color, bg=COLOR_STATUS_BAR).pack(side="left")

        aw_sign = "+" if choice.awareness_change > 0 else ""
        aw_text = f"Waspada: {aw_sign}{choice.awareness_change}%" if choice.awareness_change != 0 else "Waspada: Tetap"
        aw_color = COLOR_SUCCESS if choice.awareness_change > 0 else (COLOR_DANGER if choice.awareness_change < 0 else COLOR_TEXT_SECONDARY)
        tk.Label(impact_frame, text=aw_text, font=FONT_BODY_BOLD, fg=aw_color, bg=COLOR_STATUS_BAR).pack(side="right")

        # Bagian Bawah (Tetap): Tombol Lanjut
        btn_next_text = "Lihat Rapor Akhir 📊" if is_game_over else "Pesan Berikutnya ➔"
        btn_next = tk.Button(
            outer,
            text=btn_next_text,
            font=FONT_BODY_BOLD,
            bg=COLOR_PRIMARY,
            fg="#0F172A",
            activebackground=COLOR_PRIMARY_HOVER,
            bd=0,
            relief="flat",
            cursor="hand2",
            command=close_and_proceed
        )
        btn_next.pack(fill="x", ipady=8, side="bottom", pady=(8, 0))

        # Bagian Tengah (Scrollable): Penjelasan, Red Flags, & Tips
        body_wrapper = tk.Frame(outer, bg=COLOR_SCREEN_BG)
        body_wrapper.pack(fill="both", expand=True)

        body_canvas = tk.Canvas(body_wrapper, bg=COLOR_SCREEN_BG, highlightthickness=0)
        body_scroll = tk.Scrollbar(body_wrapper, orient="vertical", command=body_canvas.yview)
        body_frame = tk.Frame(body_canvas, bg=COLOR_SCREEN_BG)

        body_frame.bind(
            "<Configure>",
            lambda _e: body_canvas.configure(scrollregion=body_canvas.bbox("all"))
        )
        body_window = body_canvas.create_window((0, 0), window=body_frame, anchor="nw")
        body_canvas.bind(
            "<Configure>",
            lambda e: body_canvas.itemconfig(body_window, width=e.width)
        )
        body_canvas.configure(yscrollcommand=body_scroll.set)

        body_canvas.pack(side="left", fill="both", expand=True)
        body_scroll.pack(side="right", fill="y")

        def _on_modal_wheel(event):
            if not body_canvas.winfo_exists():
                return
            bbox = body_canvas.bbox("all")
            if not bbox or (bbox[3] - bbox[1]) <= body_canvas.winfo_height():
                return
            if getattr(event, "num", None) == 4:
                body_canvas.yview_scroll(-1, "units")
            elif getattr(event, "num", None) == 5:
                body_canvas.yview_scroll(1, "units")
            elif getattr(event, "delta", 0):
                body_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        modal.bind("<MouseWheel>", _on_modal_wheel)
        modal.bind("<Button-4>", _on_modal_wheel)
        modal.bind("<Button-5>", _on_modal_wheel)

        tk.Label(
            body_frame,
            text=choice.feedback_message,
            font=FONT_BODY,
            fg=COLOR_TEXT_PRIMARY,
            bg=COLOR_SCREEN_BG,
            wraplength=355,
            justify="left"
        ).pack(fill="x", pady=(2, 10))

        if choice.red_flags:
            flags_frame = tk.Frame(body_frame, bg=COLOR_CARD, padx=10, pady=8)
            flags_frame.pack(fill="x", pady=(0, 10))

            tk.Label(
                flags_frame,
                text="🚩 Tanda Bahaya (Red Flags):",
                font=FONT_BODY_BOLD,
                fg=COLOR_WARNING,
                bg=COLOR_CARD,
                anchor="w"
            ).pack(fill="x", pady=(0, 4))

            for rf in choice.red_flags:
                tk.Label(
                    flags_frame,
                    text=f"• {rf}",
                    font=FONT_SMALL,
                    fg=COLOR_TEXT_SECONDARY,
                    bg=COLOR_CARD,
                    wraplength=335,
                    justify="left",
                    anchor="w"
                ).pack(fill="x", pady=1)

        if choice.safety_tip:
            tip_frame = tk.Frame(body_frame, bg="#1E3A8A", padx=10, pady=8)
            tip_frame.pack(fill="x", pady=(0, 6))

            tk.Label(
                tip_frame,
                text="💡 Tips Keamanan Nyata:",
                font=FONT_BODY_BOLD,
                fg="#93C5FD",
                bg="#1E3A8A",
                anchor="w"
            ).pack(fill="x", pady=(0, 4))

            tk.Label(
                tip_frame,
                text=choice.safety_tip,
                font=FONT_SMALL,
                fg=COLOR_TEXT_PRIMARY,
                bg="#1E3A8A",
                wraplength=335,
                justify="left",
                anchor="w"
            ).pack(fill="x")

    def on_close_modal_and_proceed(self, modal, is_game_over):
        if modal.winfo_exists():
            modal.destroy()
        if is_game_over:
            self.game_state.save_high_score()
            self.controller.show_end_screen(self.game_state)
        else:
            has_next = self.game_state.next_scenario()
            if has_next:
                self.render_current_scenario()
            else:
                self.game_state.save_high_score()
                self.controller.show_end_screen(self.game_state)
