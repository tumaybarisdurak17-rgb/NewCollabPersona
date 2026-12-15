"""Prompt (S + P_i + T_i + H) kurulum testleri."""

import unittest

from src.collabpersona.memory import build_system_prompt, teammate_of

PLAYERS = {"A1": "Rachel Stein", "A2": "Paola Wei", "B1": "Graham Wood", "B2": "Robbie Cruz"}
ROUND1 = {
    "round": 1,
    "final": {"A1": 30, "A2": 34, "B1": 40, "B2": 80},
    "initial": None,
    "feedback": None,
    "target": 36.8,
    "averages": {"A": 32.0, "B": 60.0},
    "winner": "A",
    "hp": {"A": 10, "B": 9},
}


class MemoryTests(unittest.TestCase):
    def test_teammate_slot(self) -> None:
        self.assertEqual(teammate_of("A1"), "A2")
        self.assertEqual(teammate_of("B2"), "B1")

    def test_prompt_contains_rules_personas_and_history(self) -> None:
        text = build_system_prompt("B2", PLAYERS, [ROUND1], {"A": 10, "B": 9}, "S1")
        self.assertIn("0.8 times the average", text)  # S
        self.assertIn("Name: Robbie Cruz", text)  # P_i
        self.assertIn("Name: Graham Wood", text)  # T_i
        self.assertIn("Your bid: 80", text)  # kendi teklifi
        self.assertIn("Rachel Stein: 30", text)  # tüm teklifler
        self.assertIn("Target: 36.80", text)
        self.assertIn("Robbie Cruz (you): 43.20", text)  # sapma
        self.assertIn("your team lost the round", text)
        self.assertIn("Current round: 2 of 10", text)
        self.assertNotIn("WARNING", text)

    def test_low_hp_warning(self) -> None:  # K5
        text = build_system_prompt("A1", PLAYERS, [], {"A": 3, "B": 10}, "S1")
        self.assertIn("WARNING", text)
        self.assertIn("No rounds have been played yet.", text)

    def test_s2_history_shows_initial_bid_and_feedback(self) -> None:
        r = {**ROUND1, "initial": {"A1": 25, "A2": 30, "B1": 40, "B2": 70},
             "feedback": {"A1": "Go a bit higher.", "A2": "x", "B1": "y", "B2": "z"}}
        text = build_system_prompt("A1", PLAYERS, [r], {"A": 10, "B": 9}, "S2")
        self.assertIn("Your initial bid: 25, your final bid: 30", text)
        self.assertIn('Feedback you received from your teammate: "Go a bit higher."', text)


if __name__ == "__main__":
    unittest.main()
