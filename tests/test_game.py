"""
Unit test untuk CyberShield: Phone Simulator menggunakan stdlib unittest.
Memvalidasi schema data/scenarios.json, logika GameState, dan utilitas audio.
"""

import json
import os
import tempfile
import unittest

import config
import models.game_state as game_state_module
from models.game_state import GameState, SCENARIOS_PER_GAME, TIMEOUT_PENALTY_MONEY, TIMEOUT_PENALTY_AWARENESS
from models.scenario import Choice, Scenario
from utils import sound_helper


class TestScenariosDataset(unittest.TestCase):
    """Validasi struktur dan kelengkapan data/scenarios.json."""

    @classmethod
    def setUpClass(cls):
        with open(config.DATA_SCENARIOS_PATH, "r", encoding="utf-8") as f:
            cls.raw_data = json.load(f)

    def test_dataset_is_non_empty_list_with_33_scenarios(self):
        self.assertIsInstance(self.raw_data, list)
        self.assertGreaterEqual(len(self.raw_data), 33)

    def test_unique_ids_and_valid_schema(self):
        seen_ids = set()
        valid_outcomes = {"success", "cautious", "trap"}
        valid_attachments = {"apk", "link", "image", "audio"}

        for item in self.raw_data:
            scenario_id = item.get("id")
            self.assertIsInstance(scenario_id, str)
            self.assertTrue(scenario_id.strip())
            self.assertNotIn(scenario_id, seen_ids, f"Duplicate scenario id: {scenario_id}")
            seen_ids.add(scenario_id)

            for required_str in ("category", "sender_name", "sender_number", "sender_tag", "avatar_icon"):
                self.assertIsInstance(item.get(required_str), str, f"{scenario_id} missing {required_str}")
                self.assertTrue(item.get(required_str).strip(), f"{scenario_id} empty {required_str}")

            messages = item.get("messages")
            self.assertIsInstance(messages, list)
            self.assertGreaterEqual(len(messages), 1, f"{scenario_id} has no messages")

            attachment = item.get("attachment")
            if attachment is not None:
                self.assertIsInstance(attachment, dict)
                self.assertIn(attachment.get("type"), valid_attachments, f"{scenario_id} invalid attachment type")
                self.assertTrue(attachment.get("name"))
                self.assertTrue(attachment.get("size"))

            choices = item.get("choices")
            self.assertIsInstance(choices, list)
            self.assertGreaterEqual(len(choices), 2, f"{scenario_id} needs at least 2 choices")

            for choice in choices:
                self.assertTrue(choice.get("text"))
                self.assertIn(choice.get("outcome_type"), valid_outcomes)
                self.assertTrue(choice.get("feedback_title"))
                self.assertTrue(choice.get("feedback_message"))
                self.assertIsInstance(choice.get("money_change"), int)
                self.assertIsInstance(choice.get("awareness_change"), int)
                self.assertIsInstance(choice.get("red_flags"), list)
                self.assertIsInstance(choice.get("safety_tip"), str)


class TestGameStateAndUtils(unittest.TestCase):
    """Pengujian logika GameState, Scenario/Choice, dan sound_helper."""

    def setUp(self):
        self._prev_muted = sound_helper.is_muted()
        sound_helper.set_muted(True)
        self._prev_highscores_path = game_state_module.DATA_HIGHSCORES_PATH
        self._temp_dir = tempfile.TemporaryDirectory()
        game_state_module.DATA_HIGHSCORES_PATH = os.path.join(self._temp_dir.name, "highscores.json")

    def tearDown(self):
        sound_helper.set_muted(self._prev_muted)
        game_state_module.DATA_HIGHSCORES_PATH = self._prev_highscores_path
        self._temp_dir.cleanup()

    def test_choice_clean_text_strips_numeric_prefix(self):
        c = Choice("1. Blokir pengirim sekarang", "success", "T", "M", 0, 10, [], "Tip")
        self.assertEqual(c.clean_text, "Blokir pengirim sekarang")

        c2 = Choice("Tanpa nomor di depan", "cautious", "T", "M", 0, 5, [], "Tip")
        self.assertEqual(c2.clean_text, "Tanpa nomor di depan")

    def test_initial_state_name_truncation_and_difficulty_validation(self):
        long_name = "   NamaPemainSangatPanjangSekali   "
        gs = GameState(player_name=long_name, difficulty="invalid_mode")
        self.assertEqual(gs.player_name, "NamaPemainSangatPa")
        self.assertEqual(len(gs.player_name), config.MAX_PLAYER_NAME_LENGTH)
        self.assertEqual(gs.difficulty, config.DEFAULT_DIFFICULTY)
        self.assertEqual(gs.savings, config.INITIAL_SAVINGS)
        self.assertEqual(gs.awareness, config.INITIAL_AWARENESS)
        self.assertEqual(gs.total_scenarios, SCENARIOS_PER_GAME)

        gs_blank = GameState(player_name="   ", difficulty=config.DIFFICULTY_AHLI)
        self.assertEqual(gs_blank.player_name, "Pemain")
        self.assertEqual(gs_blank.difficulty, config.DIFFICULTY_AHLI)

    def test_apply_choice_scoring_clamping_and_expert_bonus(self):
        gs_normal = GameState("Tester", difficulty=config.DIFFICULTY_NORMAL)
        success_choice = Choice("1. Aman", "success", "OK", "Bagus", 0, 50, [], "Tip")
        res_normal = gs_normal.apply_choice(success_choice)
        # awareness clamped: 70 + 50 -> 100, score = 100 + (100 // 2) = 150
        self.assertEqual(gs_normal.awareness, 100)
        self.assertEqual(res_normal["score_gain"], 150)
        self.assertEqual(gs_normal.correct_choices, 1)

        gs_ahli = GameState("Ahli", difficulty=config.DIFFICULTY_AHLI)
        res_ahli = gs_ahli.apply_choice(success_choice)
        self.assertEqual(res_ahli["score_gain"], 150 + config.EXPERT_BONUS_SCORE)

        cautious_choice = Choice("2. Ragu", "cautious", "C", "Hati-hati", 0, 5, [], "Tip")
        res_cautious = gs_normal.apply_choice(cautious_choice)
        self.assertEqual(res_cautious["score_gain"], 40)
        self.assertEqual(gs_normal.cautious_choices, 1)

        trap_choice = Choice("3. Klik", "trap", "Trap", "Bahaya", -10_000_000, -200, ["RF"], "Tip")
        res_trap = gs_normal.apply_choice(trap_choice)
        self.assertEqual(gs_normal.savings, 0)
        self.assertEqual(gs_normal.awareness, 0)
        self.assertTrue(res_trap["is_game_over"])
        self.assertEqual(res_trap["end_reason"], "bankrupt")
        self.assertEqual(len(gs_normal.history), 3)

    def test_apply_timeout_penalties_and_history(self):
        gs = GameState("TimerTest", difficulty=config.DIFFICULTY_AHLI)
        res = gs.apply_timeout()
        self.assertEqual(gs.savings, config.INITIAL_SAVINGS + TIMEOUT_PENALTY_MONEY)
        self.assertEqual(gs.awareness, config.INITIAL_AWARENESS + TIMEOUT_PENALTY_AWARENESS)
        self.assertEqual(gs.traps_triggered, 1)
        self.assertEqual(res["score_gain"], 0)
        self.assertEqual(gs.history[-1]["outcome_type"], "timeout")

    def test_next_scenario_completion_and_final_ratings(self):
        gs = GameState("Evaluator")
        gs.end_reason = "bankrupt"
        self.assertIn("Korban Penipuan Digital", gs.calculate_final_rating()[0])

        gs.end_reason = "zero_awareness"
        self.assertIn("Sangat Rentan", gs.calculate_final_rating()[0])

        gs.end_reason = "completed"
        gs.traps_triggered = 0
        gs.correct_choices = 6
        self.assertIn("Cyber Security Sentinel", gs.calculate_final_rating()[0])

        gs.traps_triggered = 1
        self.assertIn("Warga Digital Waspada", gs.calculate_final_rating()[0])

        gs.traps_triggered = 2
        self.assertIn("Perlu Banyak Belajar Waspada", gs.calculate_final_rating()[0])

        # Advance through all 8 scenarios
        gs2 = GameState("Runner")
        for _ in range(SCENARIOS_PER_GAME - 1):
            self.assertTrue(gs2.next_scenario())
        self.assertFalse(gs2.next_scenario())
        self.assertTrue(gs2.is_game_over)
        self.assertEqual(gs2.end_reason, "completed")

    def test_highscores_save_top10_sort_and_clear(self):
        for i in range(12):
            gs = GameState(f"User{i}")
            gs.score = i * 100
            gs.end_reason = "completed"
            gs.save_high_score()

        scores = GameState.get_high_scores()
        self.assertEqual(len(scores), 10)
        self.assertEqual(scores[0]["score"], 1100)
        self.assertEqual(scores[-1]["score"], 200)
        self.assertIn("difficulty", scores[0])
        self.assertIn("cautious", scores[0])

        self.assertTrue(GameState.clear_local_high_scores())
        self.assertEqual(GameState.get_high_scores(), [])

    def test_sound_helper_mute_toggle(self):
        sound_helper.set_muted(False)
        self.assertFalse(sound_helper.is_muted())
        self.assertTrue(sound_helper.toggle_mute())
        self.assertTrue(sound_helper.is_muted())
        self.assertFalse(sound_helper.toggle_mute())


if __name__ == "__main__":
    unittest.main()
