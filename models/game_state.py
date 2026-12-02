"""
Manajemen Status Permainan (Game State) & Logika Skor.
Mencakup File I/O untuk memuat skenario dan menyimpan leaderboard.
"""

import json
import os
import random
from datetime import datetime
from config import (
    INITIAL_SAVINGS, INITIAL_AWARENESS, MAX_AWARENESS, MIN_AWARENESS,
    MAX_PLAYER_NAME_LENGTH, DIFFICULTY_PEMULA, DIFFICULTY_NORMAL, DIFFICULTY_AHLI,
    DEFAULT_DIFFICULTY, EXPERT_BONUS_SCORE,
    DATA_SCENARIOS_PATH, DATA_HIGHSCORES_PATH
)
from models.scenario import Scenario, Choice
from utils.sound_helper import play_notification, play_success, play_trap

# Jumlah skenario yang dimainkan per sesi (dipilih acak dari seluruh pool)
SCENARIOS_PER_GAME = 8
VALID_DIFFICULTIES = {DIFFICULTY_PEMULA, DIFFICULTY_NORMAL, DIFFICULTY_AHLI}
TIMEOUT_PENALTY_MONEY = -500_000
TIMEOUT_PENALTY_AWARENESS = -15


class GameState:
    """Mengelola status pemain, alur permainan, dan persistensi data (File I/O)."""
    
    def __init__(self, player_name: str = "Pemain", difficulty: str = DEFAULT_DIFFICULTY):
        clean_name = (player_name or "").strip() or "Pemain"
        self.player_name = clean_name[:MAX_PLAYER_NAME_LENGTH]
        self.difficulty = difficulty if difficulty in VALID_DIFFICULTIES else DEFAULT_DIFFICULTY
        self.savings = INITIAL_SAVINGS
        self.awareness = INITIAL_AWARENESS
        self.score = 0
        
        self.current_index = 0
        self.scenarios = []
        self.history = []  # Menyimpan riwayat setiap keputusan pemain
        
        self.correct_choices = 0
        self.traps_triggered = 0
        self.cautious_choices = 0
        
        self.is_game_over = False
        self.end_reason = ""  # 'bankrupt', 'zero_awareness', 'completed'
        
        self.load_scenarios()

    def load_scenarios(self):
        """
        Membaca skenario kasus dari file JSON (Materi File I/O).
        Mengacak urutan dan memilih subset acak setiap sesi permainan baru
        agar pertanyaan selalu berbeda-beda setiap kali dimainkan.
        """
        if not os.path.exists(DATA_SCENARIOS_PATH):
            raise FileNotFoundError(f"File skenario tidak ditemukan di {DATA_SCENARIOS_PATH}")
            
        with open(DATA_SCENARIOS_PATH, "r", encoding="utf-8") as file:
            data = json.load(file)
            all_scenarios = [Scenario.from_dict(item) for item in data]

        # Acak urutan seluruh skenario
        random.shuffle(all_scenarios)

        # Pilih sejumlah SCENARIOS_PER_GAME skenario (atau semua jika pool lebih kecil)
        self.scenarios = all_scenarios[:SCENARIOS_PER_GAME]

    @property
    def current_scenario(self) -> Scenario | None:
        """Mengambil skenario yang sedang aktif."""
        if 0 <= self.current_index < len(self.scenarios):
            return self.scenarios[self.current_index]
        return

    @property
    def total_scenarios(self) -> int:
        return len(self.scenarios)

    def _check_game_over(self):
        """Memeriksa kondisi game over akibat saldo atau kewaspadaan habis."""
        if self.savings <= 0:
            self.is_game_over = True
            self.end_reason = "bankrupt"
        elif self.awareness <= 0:
            self.is_game_over = True
            self.end_reason = "zero_awareness"

    def apply_choice(self, choice: Choice) -> dict:
        """
        Mengeksekusi pilihan pemain, menghitung dampak saldo, awareness, dan skor.
        Mengembalikan ringkasan hasil tindakan.
        """
        # Update Saldo
        self.savings = max(0, self.savings + choice.money_change)

        # Update Awareness
        self.awareness = max(MIN_AWARENESS, min(MAX_AWARENESS, self.awareness + choice.awareness_change))

        # Hitung Penambahan Skor & Putar Efek Suara
        score_gain = 0
        if choice.outcome_type == "success":
            self.correct_choices += 1
            score_gain = 100 + (self.awareness // 2)
            if self.difficulty == DIFFICULTY_AHLI:
                score_gain += EXPERT_BONUS_SCORE
            play_success()
        elif choice.outcome_type == "cautious":
            self.cautious_choices += 1
            score_gain = 40
            play_notification()
        else:  # trap
            self.traps_triggered += 1
            score_gain = 0
            play_trap()

        self.score += score_gain

        # Catat Riwayat
        scenario = self.current_scenario
        log_entry = {
            "scenario_id": scenario.id if scenario else "",
            "category": scenario.category if scenario else "",
            "sender_name": scenario.sender_name if scenario else "",
            "choice_text": choice.text,
            "choice_clean_text": choice.clean_text,
            "outcome_type": choice.outcome_type,
            "money_delta": choice.money_change,
            "awareness_delta": choice.awareness_change,
            "score_gain": score_gain
        }
        self.history.append(log_entry)

        self._check_game_over()

        return {
            "choice": choice,
            "score_gain": score_gain,
            "is_game_over": self.is_game_over,
            "end_reason": self.end_reason
        }

    def apply_timeout(self) -> dict:
        """
        Menerapkan penalti saat timer mode Ahli habis sebelum pemain memilih.
        Mengembalikan ringkasan hasil yang kompatibel dengan feedback modal.
        """
        self.savings = max(0, self.savings + TIMEOUT_PENALTY_MONEY)
        self.awareness = max(MIN_AWARENESS, min(MAX_AWARENESS, self.awareness + TIMEOUT_PENALTY_AWARENESS))
        self.traps_triggered += 1
        play_trap()

        scenario = self.current_scenario
        log_entry = {
            "scenario_id": scenario.id if scenario else "",
            "category": scenario.category if scenario else "",
            "sender_name": scenario.sender_name if scenario else "",
            "choice_text": "Tidak sempat merespons (Waktu Habis)",
            "choice_clean_text": "Waktu Habis",
            "outcome_type": "timeout",
            "money_delta": TIMEOUT_PENALTY_MONEY,
            "awareness_delta": TIMEOUT_PENALTY_AWARENESS,
            "score_gain": 0
        }
        self.history.append(log_entry)

        self._check_game_over()

        timeout_choice = Choice(
            text="Waktu Habis",
            outcome_type="trap",
            feedback_title="⏰ Waktu Habis! Kamu Terlalu Lama Ragu",
            feedback_message=(
                "Penipu sering memanfaatkan batas waktu atau kepanikan agar korban lengah. "
                "Karena kamu tidak mengambil tindakan sebelum batas waktu berakhir, sistem mencatat kerugian akibat keterlambatan respons."
            ),
            money_change=TIMEOUT_PENALTY_MONEY,
            awareness_change=TIMEOUT_PENALTY_AWARENESS,
            red_flags=[
                "Tekanan waktu dan rasa panik sering dipakai pelaku social engineering",
                "Menunda pemblokiran atau verifikasi pada pesan berbahaya memperbesar risiko"
            ],
            safety_tip=(
                "Latih keputusan tegas: jika ragu pada nomor asing, jangan klik apapun—tutup pesan dan verifikasi lewat kanal resmi."
            )
        )

        return {
            "choice": timeout_choice,
            "score_gain": 0,
            "is_game_over": self.is_game_over,
            "end_reason": self.end_reason
        }

    def next_scenario(self) -> bool:
        """Pindah ke skenario berikutnya. Return True jika masih ada skenario."""
        self.current_index += 1
        if self.current_index >= len(self.scenarios):
            self.is_game_over = True
            self.end_reason = "completed"
            return False
        play_notification()
        return True

    def calculate_final_rating(self) -> tuple:
        """Menghitung evaluasi gelar literasi keamanan digital pemain."""
        if self.end_reason == "bankrupt":
            return ("Korban Penipuan Digital", "🔴 Kamu kehilangan seluruh tabungan karena tergiur atau tertipu modus siber.")
        elif self.end_reason == "zero_awareness":
            return ("Sangat Rentan Kejahatan Siber", "🟠 Kewaspadaanmu habis dan terlalu mudah mempercayai pesan asing.")
        elif self.traps_triggered == 0 and self.correct_choices >= 6:
            return ("Cyber Security Sentinel (Ahli Anti-Scam)", "🌟 Sempurna! Kamu memiliki insting tajam dan tidak terkecoh oleh modus apapun.")
        elif self.traps_triggered <= 1:
            return ("Warga Digital Waspada", "🟢 Sangat baik! Kamu mengenali sebagian besar red flags dengan cerdas.")
        else:
            return ("Perlu Banyak Belajar Waspada", "🟡 Kamu masih sempat terjebak pada beberapa modus penipuan.")

    def save_high_score(self):
        """
        Menyimpan skor secara LOKAL ke file data/local_highscores.json (File I/O).
        100% tersimpan di komputer pengguna tanpa server / koneksi internet.
        """
        scores = self.get_high_scores()
        
        new_entry = {
            "name": self.player_name,
            "score": self.score,
            "savings": self.savings,
            "awareness": self.awareness,
            "correct": self.correct_choices,
            "cautious": self.cautious_choices,
            "traps": self.traps_triggered,
            "difficulty": self.difficulty,
            "status": self.end_reason,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M")
        }
        scores.append(new_entry)
        # Urutkan berdasarkan skor tertinggi
        scores.sort(key=lambda x: x["score"], reverse=True)
        
        # Simpan maksimal 10 skor teratas
        scores = scores[:10]
        
        os.makedirs(os.path.dirname(DATA_HIGHSCORES_PATH), exist_ok=True)
        with open(DATA_HIGHSCORES_PATH, "w", encoding="utf-8") as file:
            json.dump(scores, file, indent=4, ensure_ascii=False)

    @staticmethod
    def get_high_scores() -> list:
        """
        Membaca daftar skor dari file lokal data/local_highscores.json.
        """
        if not os.path.exists(DATA_HIGHSCORES_PATH):
            return []
        try:
            with open(DATA_HIGHSCORES_PATH, "r", encoding="utf-8") as file:
                return json.load(file)
        except Exception:
            return []

    @staticmethod
    def clear_local_high_scores() -> bool:
        """
        Menghapus riwayat skor lokal dari komputer pengguna.
        """
        try:
            if os.path.exists(DATA_HIGHSCORES_PATH):
                with open(DATA_HIGHSCORES_PATH, "w", encoding="utf-8") as file:
                    json.dump([], file, indent=4)
            return True
        except Exception:
            return False
