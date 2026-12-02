# CyberShield: Phone Simulator
### Game Simulasi Edukasi Kesadaran Anti-Penipuan Digital (Scam Awareness)
**Tugas Akhir Mata Kuliah: Dasar-Dasar Pemrograman 1 (DDP 1)**

---

## Latar Belakang & Deskripsi Proyek
Kejahatan siber berbasis manipulasi psikologis (*social engineering*) dan rekayasa perangkat lunak jahat (*malware*) semakin marak menyasar masyarakat Indonesia. Modus seperti pengiriman file berformat **.apk** berkedok kurir paket/undangan pernikahan, pencurian kode OTP perbankan, penipuan lowongan kerja paruh waktu berbayar, penipuan QRIS, hingga *AI voice cloning* dan tautan phishing undian palsu telah merugikan ribuan korban.

**CyberShield: Phone Simulator** adalah permainan simulasi smartphone interaktif berbasis GUI (**Tkinter**) menggunakan Python murni tanpa library eksternal yang dirancang untuk melatih naluri dan literasi keamanan digital publik. Pemain berperan sebagai pengguna ponsel yang menerima berbagai pesan masuk dan harus menentukan tindakan terbaik dengan menganalisis tanda-tanda bahaya (*red flags*). Setiap keputusan berdampak langsung pada **Saldo Tabungan** dan **Tingkat Kewaspadaan (Awareness)** pemain.

---

## Fitur Utama
1. **Simulasi Tampilan Smartphone Modern & Interaktif:**
   - Status bar dinamis: Jam aktual, sinyal 4G, baterai dinamis, tombol kembali ke menu, kontrol audio (*mute/unmute*), saldo tabungan, dan *awareness meter* berbentuk progress bar visual.
   - Animasi pesan masuk dengan indikator mengetik (*typing indicator*), bubble balasan pemain di sisi kanan, serta dukungan scroll menggunakan *mouse wheel*.
   - Tampilan lampiran berbeda untuk tipe **.apk**, **tautan website**, **gambar/QRIS**, dan **pesan suara (audio)**.
2. **Bank Skenario Kasus Nyata (33 Kasus — 8 Kasus Acak per Sesi):**
   - **Modus File .APK:** Kurir ekspedisi resi palsu, undangan pernikahan digital, hingga surat tilang ETLE palsu.
   - **Phishing & Rekayasa Sosial:** CS bank palsu pemburu OTP, SMS pajak palsu, email kampus palsu, hingga undian hadiah & giveaway.
   - **Penipuan Keuangan & E-Commerce:** Job scam freelance, investasi bodong, pinjol ilegal, salah transfer, QRIS palsu, dan COD fiktif.
   - **Ancaman Era AI & Keamanan Akun:** Deepfake video call, AI voice cloning, impersonation kerabat, romance scam, pembajakan WhatsApp/IG, SIM swap, Wi-Fi publik, dan kebocoran password.
   - **Pesan Sah / Aman:** Menguji kemampuan pemain membedakan pesan asli dari teman, dosen, notifikasi bank resmi, dan OTP transaksi sendiri tanpa menjadi paranoid berlebihan.
3. **Inspeksi Pengirim & Lampiran + 3 Mode Kesulitan:**
   - Pemain dapat mengklik header pengirim dan kotak lampiran untuk memeriksa nomor, tipe saluran, domain URL asli, atau format berkas sebelum mengambil keputusan.
   - Tersedia mode **Pemula** (dengan petunjuk kategori kasus), **Normal** (tanpa spoiler kategori/tag), dan **Ahli** (tanpa spoiler, timer 45 detik per kasus, dan bonus skor).
4. **Umpan Balik Edukatif & Ensiklopedia Anti-Scam:**
   - Setiap keputusan memunculkan modal analisis scrollable berisi dampak saldo/awareness, daftar *red flags*, dan *tips keamanan nyata*.
   - Menu **Ensiklopedia Anti-Scam** di layar awal untuk mempelajari pola penipuan beserta filter kategori.
5. **Rapor Akhir, Riwayat Kasus, & Efek Suara:**
   - Menampilkan gelar literasi pemain (*Cyber Security Sentinel*, *Warga Digital Waspada*, dll.), statistik lengkap termasuk keputusan hati-hati, serta rincian riwayat seluruh kasus yang dimainkan.
   - Modul audio `utils/sound_helper.py` menggunakan `winsound` (dengan fallback aman lintas platform dan tombol *mute/unmute*).
6. **Penyimpanan Skor Permanen (File I/O Lokal & Offline):**
   - Menyimpan 10 skor tertinggi secara **100% lokal** di komputer pemain ke dalam berkas `data/local_highscores.json`.
   - Bebas dari ketergantungan server/internet, mendukung tampilan Top 10 scrollable, dan dilengkapi fitur reset skor lokal.

---

## Penerapan Konsep Pemrograman DDP 1
Proyek ini mengimplementasikan konsep-konsep inti yang diajarkan pada mata kuliah Dasar-Dasar Pemrograman 1:

| Konsep DDP 1 | Implementasi dalam Kode |
| :--- | :--- |
| **Object-Oriented Programming (OOP)** | Pembuatan class `Choice`, `Scenario`, `GameState`, serta pewarisan (*inheritance*) class `tk.Frame` dan `tk.Tk` pada komponen antarmuka antarlayar. |
| **Modularitas & Abstraksi** | Pemisahan kode menjadi package `models`, `ui`, `screens`, `utils`, `tests`, dan file `config.py` agar bersih dan mudah dirawat. |
| **Struktur Data (`dict`, `list`, `tuple`)** | Pengelolaan kumpulan pilihan aksi, daftar riwayat tindakan, data ensiklopedia, dan parsing JSON ke objek Python. |
| **File I/O (JSON Handling)** | Membaca berkas skenario (`data/scenarios.json`) dan membaca/menulis data skor lokal (`data/local_highscores.json`). |
| **Kontrol Alur (Branching & Looping)** | Percabangan `if/elif/else` untuk validasi skor, mode kesulitan, dan status permainan; perulangan `for` untuk merender daftar pesan chat, riwayat, dan tombol pilihan. |
| **Penanganan Eksepsi (`try-except`)** | Menangani error saat pembacaan file, pemutaran audio, dan eksekusi antarmuka GUI. |

---

## Struktur Direktori Proyek

```text
Tugas-Akhir-DDP1/
│
├── main.py                       # Entry point utama aplikasi
├── config.py                     # Konstanta warna, font, mode kesulitan, & konfigurasi HP
├── README.md                     # Dokumentasi lengkap proyek
│
├── models/                       # Modul logika bisnis (OOP)
│   ├── __init__.py
│   ├── scenario.py               # Class Scenario dan Choice
│   └── game_state.py             # Class GameState (skor, saldo, timer timeout, File I/O)
│
├── data/                         # Penyimpanan berkas data (File I/O)
│   ├── scenarios.json            # Dataset 33 kasus penipuan siber & pesan sah
│   └── local_highscores.json     # Penyimpanan Top 10 skor lokal offline pemain
│
├── utils/                        # Utilitas pendukung
│   └── sound_helper.py           # Efek suara asynchronous (winsound + kontrol mute)
│
├── tests/                        # Pengujian otomatis (unittest)
│   └── test_game.py              # Validasi schema scenarios.json & logika GameState
│
└── ui/                           # Modul antarmuka GUI (Tkinter)
    ├── __init__.py
    ├── app.py                    # Window utama & pengatur perpindahan layar
    └── screens/
        ├── __init__.py
        ├── start_screen.py       # Layar awal, nama pemain, & pemilih mode kesulitan
        ├── game_screen.py        # Layar simulasi ponsel, chat interaktif, & inspeksi
        ├── end_screen.py         # Layar rapor hasil, riwayat kasus, & rangkuman edukasi
        ├── leaderboard_screen.py # Layar papan peringkat Top 10 skor tertinggi
        └── encyclopedia_screen.py# Layar ensiklopedia referensi modus anti-scam
```

---

## Cara Menjalankan Game

### Opsi 1: Lewat PyCharm
1. Buka folder proyek `Tugas-Akhir-DDP1` di **PyCharm**.
2. Pastikan Python Interpreter sudah terkonfigurasi (Python 3.10+).
3. Klik kanan pada file `main.py` lalu pilih **Run 'main'**.

### Opsi 2: Lewat Terminal / Command Prompt
Buka terminal di direktori proyek dan ketik:
```bash
py main.py
```
*(atau `python main.py` tergantung konfigurasi PATH sistem).*

### Menjalankan Unit Test
```bash
py -m unittest discover -s tests -v
```

---

## Panduan Bermain
1. Masukkan nama kamu di halaman depan (maksimal 18 karakter), pilih mode kesulitan (**Pemula**, **Normal**, atau **Ahli**), lalu tekan **Enter** atau klik **Mulai Simulasi Ponsel**.
2. Di setiap kasus, baca pesan teks, ketuk **Info Pengirim** untuk mengecek identitas pengirim, serta ketuk kotak **lampiran** untuk menginspeksi domain URL atau detail berkas.
3. Pilih salah satu dari tindakan yang tersedia (urutan opsi diacak di setiap kasus):
   - Waspadai file berekstensi `.apk` dan tautan website gratisan/aneh.
   - Jangan pernah membagikan kode OTP atau PIN kepada siapapun.
   - Jangan mudah tergiur tawaran kerja atau investasi dengan syarat deposit uang muka.
   - Tetap objektif pada pesan sah dari kontak yang benar-benar dikenal.
4. Baca umpan balik (*feedback*) untuk memahami mengapa tindakanmu aman atau berbahaya.
5. Selesaikan seluruh 8 kasus hingga akhir, tinjau riwayat kasusmu, dan periksa gelar kewaspadaanmu di **Rapor Hasil**!
