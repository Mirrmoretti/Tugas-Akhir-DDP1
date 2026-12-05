"""
Layar Ensiklopedia Anti-Scam (Encyclopedia Screen)
Menyediakan referensi edukatif tentang berbagai modus penipuan digital dan cara membedakan pesan sah.
Menggunakan konsep OOP (tk.Frame) dengan Python & Tkinter murni.
"""

import tkinter as tk
from config import (
    COLOR_SCREEN_BG, COLOR_STATUS_BAR, COLOR_CARD, COLOR_CARD_LIGHT,
    COLOR_PRIMARY, COLOR_PRIMARY_HOVER, COLOR_SUCCESS, COLOR_WARNING, COLOR_DANGER,
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_TEXT_MUTED,
    FONT_TITLE, FONT_SUBTITLE, FONT_BODY, FONT_BODY_BOLD, FONT_SMALL, FONT_TINY
)

ENCYCLOPEDIA_ENTRIES = [
    {
        "group": "Malware/Link",
        "icon": "📦",
        "title": "1. Modus File .APK (Kurir, Undangan & Tilang ETLE)",
        "summary": (
            "Penipu mengirim file aplikasi Android (.apk) dengan nama seolah-olah foto resi paket, "
            "undangan pernikahan digital, atau surat tilang polisi agar korban menginstalnya."
        ),
        "red_flags": [
            "Ekstensi file berakhiran '.apk', bukan '.jpg', '.png', atau '.pdf'.",
            "Dikirim lewat chat pribadi dengan tekanan agar segera dibuka.",
            "Meminta izin akses SMS/Notifikasi untuk mencuri kode OTP m-banking."
        ],
        "tip": "Jangan pernah menginstal file .apk dari chat atau luar toko aplikasi resmi (Play Store/App Store)."
    },
    {
        "group": "Bank/Keuangan",
        "icon": "🏦",
        "title": "2. Phishing Bank & Pencurian Kode OTP",
        "summary": (
            "Pelaku menyamar sebagai Customer Service bank dengan isu perubahan tarif transaksi, "
            "pemblokiran rekening, atau pembaruan sistem untuk memancing korban menyerahkan OTP/PIN."
        ),
        "red_flags": [
            "Menghubungi dari nomor HP biasa (+62 8xx) bukan hotline resmi bank.",
            "Menciptakan kepanikan (ancaman biaya Rp 150rb/bulan atau blokir akun).",
            "Meminta kode OTP, PIN, CVV kartu, atau password m-banking."
        ],
        "tip": "Kode OTP adalah kunci rahasia mutlak. Pihak bank resmi tidak pernah meminta OTP dalam kondisi apapun."
    },
    {
        "group": "Malware/Link",
        "icon": "🔗",
        "title": "3. Phishing Link, Undian & Email Kampus/Instansi Palsu",
        "summary": (
            "Korban diarahkan ke situs palsu bertema hadiah undian, verifikasi akun media sosial, "
            "atau portal kampus untuk mencuri username, password, dan data kartu."
        ),
        "red_flags": [
            "Domain gratisan/aneh (.weeblysite.com, .blogspot.com, .xyz, .web.id palsu).",
            "Menggunakan URL tanpa HTTPS atau meniru merek terkenal dengan sedikit salah ketik.",
            "Meminta login ulang atau membayar biaya administrasi klaim hadiah."
        ],
        "tip": "Selalu inspeksi domain asli sebelum klik tautan dan login hanya melalui situs/aplikasi resmi."
    },
    {
        "group": "Bank/Keuangan",
        "icon": "💼",
        "title": "4. Job Scam, Investasi Bodong & Pinjol Ilegal",
        "summary": (
            "Tawaran kerja paruh waktu (like/subscribe/data entry), trading profit pasti, atau pinjaman "
            "kilat tanpa syarat yang ujungnya meminta deposit uang muka atau menjebak bunga mencekik."
        ),
        "red_flags": [
            "Menjanjikan gaji atau imbal hasil tinggi dalam waktu singkat tanpa risiko.",
            "Mengharuskan pelamar mentransfer uang deposit/komisi terlebih dahulu.",
            "Pinjol ilegal menawarkan dana lewat SMS blast/link dan meminta akses seluruh kontak."
        ],
        "tip": "Perusahaan resmi tidak meminta uang deposit dari pelamar kerja, dan cek legalitas investasi/pinjol di OJK."
    },
    {
        "group": "Bank/Keuangan",
        "icon": "🧾",
        "title": "5. Penipuan QRIS & Paket COD Misterius",
        "summary": (
            "Penjual mengarahkan transaksi ke luar marketplace memakai QRIS palsu berkedok diskon besar, "
            "atau kurir fiktif menagih paket COD yang tidak pernah dipesan."
        ),
        "red_flags": [
            "Penjual meminta transfer langsung di luar sistem escrow marketplace.",
            "Nama merchant di aplikasi QRIS adalah akun pribadi, bukan nama toko resmi.",
            "Paket COD datang tanpa riwayat pesanan di aplikasi belanja atau anggota rumah."
        ],
        "tip": "Selalu bayar di dalam aplikasi marketplace resmi dan tolak paket COD yang tidak pernah dipesan."
    },
    {
        "group": "Sosial/AI",
        "icon": "🎭",
        "title": "6. Impersonation, Romance Scam & AI Deepfake/Voice Cloning",
        "summary": (
            "Pelaku memakai foto profil teman/keluarga, berpura-pura ganti nomor, atau memanfaatkan "
            "AI voice note dan video call deepfake untuk meminjam uang darurat."
        ),
        "red_flags": [
            "Mengaku kerabat/atasan dengan nomor baru dalam kondisi darurat mendesak.",
            "Voice note singkat atau video patah-patah dengan alasan sinyal buruk.",
            "Meminta transfer segera ke rekening atas nama orang lain."
        ],
        "tip": "Lakukan verifikasi lintas saluran: telepon nomor asli yang sudah tersimpan di kontak sebelum transfer."
    },
    {
        "group": "Sosial/AI",
        "icon": "🔐",
        "title": "7. Keamanan Wi-Fi Publik, Password & Pembajakan Akun",
        "summary": (
            "Serangan man-in-the-middle lewat Wi-Fi publik tanpa enkripsi, pencurian akun WhatsApp via "
            "kode verifikasi 6 digit, maupun kebocoran akibat memakai satu password untuk banyak akun."
        ),
        "red_flags": [
            "Melakukan transaksi m-banking saat terhubung ke Wi-Fi gratis tanpa password.",
            "Ada orang asing meminta 6 digit kode verifikasi WhatsApp yang masuk ke SMS.",
            "Mengabaikan peringatan kebocoran password (data breach) dari sistem."
        ],
        "tip": "Gunakan paket data seluler untuk transaksi finansial, aktifkan 2FA/PIN WhatsApp, dan bedakan password tiap akun."
    },
    {
        "group": "Pesan Sah",
        "icon": "✅",
        "title": "8. Membedakan Pesan Sah vs Penipuan (Anti-Paranoid)",
        "summary": (
            "Tidak semua pesan atau notifikasi adalah penipuan. Terlalu paranoid hingga memblokir "
            "teman, dosen, atau notifikasi transaksi nyata juga bisa merugikan aktivitas sehari-hari."
        ),
        "red_flags": [
            "Pesan sah dari teman/dosen biasanya tersimpan di kontak dan konteksnya wajar.",
            "Tautan sah seperti drive.google.com tetap aman dicek jika pengirim dikenal jelas.",
            "OTP yang muncul tepat saat KAMU sendiri bertransaksi adalah normal—cukup rahasiakan."
        ],
        "tip": "Bersikaplah kritis dengan mengecek identitas pengirim, domain tautan, dan konteks permintaan secara objektif."
    }
]

FILTER_TABS = ["Semua", "Malware/Link", "Bank/Keuangan", "Sosial/AI", "Pesan Sah"]


class EncyclopediaScreen(tk.Frame):
    """Layar referensi edukasi jenis modus penipuan digital dan pencegahannya."""

    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLOR_SCREEN_BG)
        self.controller = controller
        self.active_filter = "Semua"
        self.search_var = tk.StringVar()
        self.filter_buttons = {}
        self.cards_canvas = None
        self.scrollable_cards = None
        self.canvas_window = None
        self.lbl_result_count = None

        self.create_widgets()
        self.search_var.trace_add("write", lambda *_args: self.render_entries())
        self.render_entries()

    def create_widgets(self):
        container = tk.Frame(self, bg=COLOR_SCREEN_BG, padx=16, pady=16)
        container.pack(fill="both", expand=True)

        # Header
        lbl_title = tk.Label(
            container,
            text="📚 Ensiklopedia Anti-Scam",
            font=FONT_TITLE,
            fg=COLOR_PRIMARY,
            bg=COLOR_SCREEN_BG
        )
        lbl_title.pack(pady=(2, 2))

        lbl_subtitle = tk.Label(
            container,
            text="Pelajari pola kejahatan siber & tanda bahaya (red flags)",
            font=FONT_SMALL,
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_SCREEN_BG
        )
        lbl_subtitle.pack(pady=(0, 8))

        # [BARU] Kotak Pencarian Kata Kunci Real-Time
        search_box = tk.Frame(
            container,
            bg=COLOR_CARD,
            highlightbackground="#475569",
            highlightthickness=1,
            padx=8,
            pady=4
        )
        search_box.pack(fill="x", pady=(0, 8))

        tk.Label(
            search_box,
            text="🔍",
            font=FONT_SMALL,
            fg=COLOR_TEXT_MUTED,
            bg=COLOR_CARD
        ).pack(side="left", padx=(0, 6))

        self.search_entry = tk.Entry(
            search_box,
            textvariable=self.search_var,
            font=FONT_SMALL,
            bg=COLOR_CARD,
            fg=COLOR_TEXT_PRIMARY,
            insertbackground=COLOR_TEXT_PRIMARY,
            bd=0,
            relief="flat"
        )
        self.search_entry.pack(side="left", fill="x", expand=True)

        self.btn_clear_search = tk.Button(
            search_box,
            text="✕",
            font=FONT_TINY,
            fg=COLOR_TEXT_MUTED,
            bg=COLOR_CARD,
            activebackground=COLOR_CARD_LIGHT,
            activeforeground=COLOR_TEXT_PRIMARY,
            bd=0,
            relief="flat",
            cursor="hand2",
            command=self.clear_search
        )
        self.btn_clear_search.pack(side="right")

        # Bar Filter Kategori
        filter_frame = tk.Frame(container, bg=COLOR_SCREEN_BG)
        filter_frame.pack(fill="x", pady=(0, 4))

        for tab in FILTER_TABS:
            btn = tk.Button(
                filter_frame,
                text=tab,
                font=FONT_TINY,
                bd=0,
                relief="flat",
                cursor="hand2",
                padx=6,
                pady=4,
                command=lambda t=tab: self.set_filter(t)
            )
            btn.pack(side="left", expand=True, fill="x", padx=2)
            self.filter_buttons[tab] = btn

        # Indikator Jumlah Materi yang Ditampilkan
        self.lbl_result_count = tk.Label(
            container,
            text="",
            font=FONT_TINY,
            fg=COLOR_TEXT_MUTED,
            bg=COLOR_SCREEN_BG,
            anchor="w"
        )
        self.lbl_result_count.pack(fill="x", pady=(0, 6))

        # Scrollable Area untuk Kartu Edukasi
        scroll_wrapper = tk.Frame(container, bg=COLOR_SCREEN_BG)
        scroll_wrapper.pack(fill="both", expand=True, pady=(0, 10))

        self.cards_canvas = tk.Canvas(scroll_wrapper, bg=COLOR_SCREEN_BG, highlightthickness=0)
        scrollbar = tk.Scrollbar(scroll_wrapper, orient="vertical", command=self.cards_canvas.yview)
        self.scrollable_cards = tk.Frame(self.cards_canvas, bg=COLOR_SCREEN_BG)

        self.scrollable_cards.bind(
            "<Configure>",
            lambda _e: self.cards_canvas.configure(scrollregion=self.cards_canvas.bbox("all"))
        )

        self.canvas_window = self.cards_canvas.create_window((0, 0), window=self.scrollable_cards, anchor="nw")
        self.cards_canvas.bind(
            "<Configure>",
            lambda e: self.cards_canvas.itemconfig(self.canvas_window, width=e.width)
        )
        self.cards_canvas.configure(yscrollcommand=scrollbar.set)

        self.cards_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.cards_canvas.bind("<Enter>", self._bind_mousewheel)
        self.cards_canvas.bind("<Leave>", self._unbind_mousewheel)

        # Tombol Kembali
        btn_back = tk.Button(
            container,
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
        btn_back.pack(fill="x", ipady=8, side="bottom")

    def _on_mousewheel(self, event):
        if not self.cards_canvas or not self.cards_canvas.winfo_exists():
            return
        bbox = self.cards_canvas.bbox("all")
        if not bbox or (bbox[3] - bbox[1]) <= self.cards_canvas.winfo_height():
            return
        if getattr(event, "num", None) == 4:
            self.cards_canvas.yview_scroll(-1, "units")
        elif getattr(event, "num", None) == 5:
            self.cards_canvas.yview_scroll(1, "units")
        elif getattr(event, "delta", 0):
            self.cards_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _bind_mousewheel(self, _event=None):
        self.cards_canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self.cards_canvas.bind_all("<Button-4>", self._on_mousewheel)
        self.cards_canvas.bind_all("<Button-5>", self._on_mousewheel)

    def _unbind_mousewheel(self, _event=None):
        if self.cards_canvas and self.cards_canvas.winfo_exists():
            self.cards_canvas.unbind_all("<MouseWheel>")
            self.cards_canvas.unbind_all("<Button-4>")
            self.cards_canvas.unbind_all("<Button-5>")

    def clear_search(self):
        """Menghapus kata kunci pencarian."""
        self.search_var.set("")
        self.search_entry.focus_set()

    def set_filter(self, filter_name: str):
        """Mengubah filter kategori ensiklopedia."""
        self.active_filter = filter_name
        self.render_entries()

    def _matches_query(self, entry: dict, query: str) -> bool:
        """Memeriksa kecocokan entri dengan kata kunci pencarian."""
        if not query:
            return True
        searchable = " ".join([
            entry["title"],
            entry["summary"],
            entry["tip"],
            " ".join(entry["red_flags"])
        ]).lower()
        return query in searchable

    def render_entries(self):
        """Merender daftar kartu edukasi sesuai filter aktif dan kata kunci pencarian."""
        for tab, btn in self.filter_buttons.items():
            if tab == self.active_filter:
                btn.config(bg=COLOR_PRIMARY, fg="#0F172A", font=(FONT_TINY[0], FONT_TINY[1], "bold"))
            else:
                btn.config(bg=COLOR_CARD, fg=COLOR_TEXT_SECONDARY, font=FONT_TINY)

        for widget in self.scrollable_cards.winfo_children():
            widget.destroy()

        query = self.search_var.get().strip().lower()
        entries = [
            e for e in ENCYCLOPEDIA_ENTRIES
            if (self.active_filter == "Semua" or e["group"] == self.active_filter)
            and self._matches_query(e, query)
        ]

        if self.lbl_result_count:
            status_text = f"Menampilkan {len(entries)} dari {len(ENCYCLOPEDIA_ENTRIES)} materi"
            if query:
                status_text += f" untuk kata kunci \"{self.search_var.get().strip()}\""
            self.lbl_result_count.config(text=status_text)

        if not entries:
            empty_card = tk.Frame(self.scrollable_cards, bg=COLOR_CARD, padx=14, pady=18)
            empty_card.pack(fill="x", pady=8)
            tk.Label(
                empty_card,
                text="🔎 Materi tidak ditemukan",
                font=FONT_BODY_BOLD,
                fg=COLOR_TEXT_PRIMARY,
                bg=COLOR_CARD
            ).pack(pady=(0, 4))
            tk.Label(
                empty_card,
                text="Coba kata kunci lain (misal: OTP, QRIS, APK, Wi-Fi) atau pilih kategori 'Semua'.",
                font=FONT_SMALL,
                fg=COLOR_TEXT_SECONDARY,
                bg=COLOR_CARD,
                wraplength=340,
                justify="center"
            ).pack()
            return

        for entry in entries:
            card = tk.Frame(self.scrollable_cards, bg=COLOR_CARD, padx=12, pady=10)
            card.pack(fill="x", pady=(0, 8))

            # Judul Kartu
            header = tk.Label(
                card,
                text=f"{entry['icon']} {entry['title']}",
                font=FONT_BODY_BOLD,
                fg=COLOR_TEXT_PRIMARY,
                bg=COLOR_CARD,
                wraplength=365,
                justify="left",
                anchor="w"
            )
            header.pack(fill="x", pady=(0, 4))

            # Ringkasan
            summary = tk.Label(
                card,
                text=entry["summary"],
                font=FONT_SMALL,
                fg=COLOR_TEXT_SECONDARY,
                bg=COLOR_CARD,
                wraplength=365,
                justify="left",
                anchor="w"
            )
            summary.pack(fill="x", pady=(0, 6))

            # Red Flags
            rf_header = tk.Label(
                card,
                text="🚩 Ciri Bahaya / Indikator:",
                font=FONT_TINY,
                fg=COLOR_WARNING,
                bg=COLOR_CARD,
                anchor="w"
            )
            rf_header.pack(fill="x")

            for rf in entry["red_flags"]:
                rf_lbl = tk.Label(
                    card,
                    text=f"• {rf}",
                    font=FONT_TINY,
                    fg=COLOR_TEXT_SECONDARY,
                    bg=COLOR_CARD,
                    wraplength=355,
                    justify="left",
                    anchor="w"
                )
                rf_lbl.pack(fill="x", pady=1)

            # Tips
            tip_box = tk.Frame(card, bg="#0F172A", padx=8, pady=6)
            tip_box.pack(fill="x", pady=(6, 0))
            tip_lbl = tk.Label(
                tip_box,
                text=f"💡 Tips: {entry['tip']}",
                font=FONT_TINY,
                fg="#93C5FD",
                bg="#0F172A",
                wraplength=345,
                justify="left",
                anchor="w"
            )
            tip_lbl.pack(fill="x")

        if self.cards_canvas:
            self.cards_canvas.yview_moveto(0)
