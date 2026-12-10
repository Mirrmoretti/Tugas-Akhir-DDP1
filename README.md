# CyberShield: Phone Simulator
### Game Simulasi Edukasi Kesadaran Anti-Penipuan Digital (Scam Awareness)
**Tugas Akhir Mata Kuliah: Dasar-Dasar Pemrograman 1 (DDP 1)**

---

## Latar Belakang & Deskripsi Proyek
Kejahatan siber berbasis manipulasi psikologis (*social engineering*) dan rekayasa perangkat lunak jahat (*malware*) semakin marak menyasar masyarakat Indonesia. Modus seperti pengiriman file berformat **.apk** berkedok kurir paket/undangan pernikahan/tilang ETLE, pencurian kode OTP perbankan (*phishing* & *vishing*), penipuan lowongan kerja berbayar, penipuan QRIS, jebakan salah transfer pinjol ilegal, hingga *deepfake video call* dan *AI voice cloning* telah merugikan ribuan korban.

**CyberShield: Phone Simulator** adalah permainan simulasi smartphone interaktif berbasis GUI (**Tkinter**) menggunakan Python standar (*built-in library* tanpa dependensi eksternal) yang dirancang untuk melatih naluri dan literasi keamanan digital publik. Pemain berperan sebagai pengguna ponsel (dengan saldo awal **Rp 5.000.000** dan tingkat kewaspadaan awal **70%**) yang menerima berbagai pesan masuk dan harus menentukan tindakan terbaik dengan menganalisis tanda-tanda bahaya (*red flags*). Setiap keputusan berdampak langsung pada **Saldo Tabungan**, **Tingkat Kewaspadaan (Awareness)**, dan **Skor Akhir** pemain.

---

## Fitur Utama
1. **Simulasi Tampilan Smartphone Modern & Interaktif:**
   - Status bar dinamis: Jam aktual, sinyal 4G, indikator baterai dinamis, tombol kembali ke menu, tombol kontrol audio (*mute/unmute*), saldo tabungan berwarna dinamis, *timer* (khusus mode Ahli), dan *awareness meter* berbentuk progress bar visual.
   - Animasi pesan masuk bertahap dengan indikator mengetik (*typing indicator*), bubble balasan pemain di sisi kanan (`Kamu ✓✓`), serta dukungan scroll menggunakan *mouse wheel*.
   - Tampilan kartu lampiran berbeda sesuai tipe: **.apk** (Aplikasi Android), **link** (Tautan Website), **image** (Gambar / Pratinjau QRIS), dan **audio** (Pesan Suara / *Voice Note*).
2. **Bank Skenario Acak & Beragam (33 Kasus — 8 Kasus Acak per Sesi):**
   - Setiap sesi permainan mengacak seluruh *pool* skenario (`random.shuffle`) dan memilih **8 kasus secara acak** serta mengacak urutan tombol pilihan di tiap kasus, sehingga pengalaman bermain selalu bervariasi.
   - Terdiri dari **27 kasus penipuan/ancaman siber** dan **6 kasus pesan sah & aman** lintas kategori:
     - **Modus File .APK:** Kurir ekspedisi resi palsu, undangan pernikahan digital, hingga surat tilang ETLE palsu.
     - **Phishing & Rekayasa Sosial:** CS bank palsu pemburu OTP, *voice phishing* (*vishing*) CS e-wallet, SMS tunggakan pajak palsu, email kampus palsu, hingga undian hadiah & *giveaway* palsu.
     - **Penipuan Keuangan & E-Commerce:** *Job scam* (*freelance* like/subscribe & data entry berbayar), investasi *crypto* bodong, pinjol ilegal & modus salah transfer pinjol, donasi/amal palsu, QRIS palsu di luar marketplace, dan paket COD fiktif.
     - **Ancaman Era AI, Pemerasan, & Keamanan Akun:** *Deepfake video call*, *AI voice cloning*, pencatutan identitas teman (*impersonation*), *romance scam*, pemerasan digital (*sextortion*), pembajakan akun WhatsApp/Instagram, *SIM swap fraud*, serangan Wi-Fi publik (*Evil Twin*), dan peringatan kebocoran *password* (*data breach*).
     - **Ujian Naluri (Pesan Sah & Aman):** Menguji kemampuan pemain membedakan komunikasi sah dari teman sekelas, dosen wali, notifikasi transaksi bank resmi, pembaruan aplikasi Google Play Store, hingga OTP transaksi milik sendiri tanpa menjadi paranoid berlebihan.
3. **Inspeksi Pengirim & Lampiran + 3 Mode Kesulitan:**
   - **Inspeksi Pengirim & Lampiran:** Pemain dapat mengklik header pengirim untuk melihat status kontak dan tipe saluran (nomor seluler pribadi, email, notifikasi sistem, dll.) serta mengklik kotak lampiran untuk memeriksa domain URL (`urllib.parse`), format berkas `.apk`, pratinjau QRIS, atau info pesan suara sebelum memilih tindakan.
   - **3 Mode Kesulitan:**
     - **Pemula:** Menampilkan petunjuk kategori kasus (*Hint*) pada bilah progres, tanpa timer.
     - **Normal:** Tanpa spoiler kategori maupun tag pengirim, tanpa timer.
     - **Ahli:** Tanpa spoiler kategori/tag, batas waktu **45 detik** per kasus, bonus **+25 poin** untuk setiap pilihan tepat, serta penalti waktu habis (**-Rp 500.000** saldo & **-15%** awareness) jika pemain tidak sempat merespons.
4. **Umpan Balik Edukatif & Ensiklopedia Anti-Scam:**
   - Setiap keputusan memunculkan modal analisis *scrollable* berisi dampak saldo/awareness, penjelasan kejadian, daftar *red flags*, dan *tips keamanan nyata*.
   - Menu **Ensiklopedia Anti-Scam** di layar awal menyajikan **8 topik materi** pola penipuan lengkap dengan **kotak pencarian kata kunci real-time** (beserta tombol bersihkan pencarian) dan **5 tab filter kategori** (`Semua`, `Malware/Link`, `Bank/Keuangan`, `Sosial/AI`, `Pesan Sah`).
5. **Sistem Skor, Rapor Akhir, Riwayat Kasus, & Efek Suara:**
   - Perhitungan poin: Keputusan **Tepat** memberi `100 + (awareness // 2)` poin (+25 poin di mode Ahli), keputusan **Hati-hati** memberi `40` poin, sedangkan **Jebakan** atau **Waktu Habis** memberi `0` poin.
   - Layar rapor akhir (*scrollable*) menampilkan status akhir (*completed*, *bankrupt*, atau *zero_awareness*), gelar literasi (*Cyber Security Sentinel*, *Warga Digital Waspada*, dll.), statistik lengkap termasuk mode kesulitan & keputusan hati-hati, rincian **Riwayat Kasus Sesi Ini**, dan **3 Prinsip Dasar Anti-Scam**.
   - Modul audio `utils/sound_helper.py` memutar efek suara secara *asynchronous* menggunakan `winsound` (dengan *fallback* aman lintas platform dan tombol *mute/unmute*).
6. **Penyimpanan Skor Permanen (File I/O Lokal & Offline):**
   - Menyimpan 10 skor tertinggi secara **100% lokal** di komputer pemain ke dalam berkas `data/local_highscores.json` (lengkap dengan nama, skor, sisa saldo, awareness, statistik keputusan, mode kesulitan, status, dan tanggal).
   - Bebas dari ketergantungan server/internet, mendukung tampilan Top 10 *scrollable* dengan ikon status di **Papan Skor**, dan dilengkapi fitur reset skor lokal.

---

## Penerapan Konsep Pemrograman DDP 1
Proyek ini mengimplementasikan konsep-konsep inti yang diajarkan pada mata kuliah Dasar-Dasar Pemrograman 1:

| Konsep DDP 1 | Implementasi dalam Kode |
| :--- | :--- |
| **Object-Oriented Programming (OOP)** | Pembuatan class `Choice`, `Scenario`, `GameState`, serta pewarisan (*inheritance*) class `tk.Frame` dan `tk.Tk` pada komponen antarmuka antarlayar. |
| **Modularitas & Abstraksi** | Pemisahan kode menjadi package `models`, `ui`, `screens`, `utils`, `tests`, dan file `config.py` agar bersih dan mudah dirawat. |
| **Struktur Data (`dict`, `list`, `tuple`, `set`)** | Pengelolaan kumpulan pilihan aksi, pengacakan skenario/opsi, daftar riwayat tindakan, data ensiklopedia, validasi himpunan mode kesulitan, dan parsing JSON ke objek Python. |
| **File I/O (JSON Handling)** | Membaca berkas skenario (`data/scenarios.json`) dan membaca/menulis data skor lokal (`data/local_highscores.json`). |
| **Kontrol Alur (Branching & Looping)** | Percabangan `if/elif/else` untuk validasi skor, mode kesulitan, *timer*, dan status permainan; perulangan `for` untuk merender daftar pesan chat, riwayat, materi ensiklopedia, dan tombol pilihan. |
| **Penanganan Eksepsi (`try-except`)** | Menangani error saat pembacaan file, pembatalan *scheduler* Tkinter, pemutaran audio, dan eksekusi antarmuka GUI. |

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
│   └── game_state.py             # Class GameState (pengacakan kasus, skor, saldo, timer timeout, File I/O)
│
├── data/                         # Penyimpanan berkas data (File I/O)
│   ├── scenarios.json            # Dataset 33 kasus (27 scam + 6 pesan sah)
│   └── local_highscores.json     # Penyimpanan Top 10 skor lokal offline pemain
│
├── utils/                        # Utilitas pendukung
│   └── sound_helper.py           # Efek suara asynchronous (winsound + kontrol mute)
│
├── tests/                        # Pengujian otomatis (unittest)
│   └── test_game.py              # Validasi schema scenarios.json, logika GameState, & sound_helper
│
└── ui/                           # Modul antarmuka GUI (Tkinter)
    ├── __init__.py
    ├── app.py                    # Window utama & pengatur perpindahan layar
    └── screens/
        ├── __init__.py
        ├── start_screen.py       # Layar awal, input nama (maks 18 karakter), & pemilih mode kesulitan
        ├── game_screen.py        # Layar simulasi ponsel, chat interaktif, timer, & inspeksi
        ├── end_screen.py         # Layar rapor hasil, riwayat kasus, & 3 prinsip anti-scam
        ├── leaderboard_screen.py # Layar papan peringkat Top 10 skor tertinggi lokal
        └── encyclopedia_screen.py# Layar ensiklopedia (pencarian kata kunci real-time & filter kategori)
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
2. Di setiap kasus (8 kasus acak per sesi), baca pesan masuk, ketuk **Info Pengirim** untuk mengecek identitas pengirim, serta ketuk kotak **lampiran** untuk menginspeksi domain URL, file `.apk`, pratinjau QRIS, atau pesan suara.
3. Pilih salah satu tindakan yang tersedia (urutan opsi diacak di setiap kasus):
   - Waspadai file berekstensi `.apk` dan tautan website gratisan/aneh.
   - Jangan pernah membagikan kode OTP, PIN, atau data sensitif (KTP/KK/Nama Ibu Kandung) kepada siapapun.
   - Jangan mudah tergiur tawaran kerja atau investasi dengan syarat deposit uang muka.
   - Tetap objektif pada pesan sah dari kontak yang benar-benar dikenal agar tidak salah memblokir.
4. Baca umpan balik (*feedback*) berisi analisis *red flags* dan tips keamanan nyata untuk setiap keputusan.
5. Selesaikan seluruh 8 kasus hingga akhir, tinjau riwayat kasusmu, periksa gelar kewaspadaanmu di **Rapor Hasil**, dan bandingkan skormu di **Papan Skor Lokal**!
