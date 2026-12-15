"""Oyun motoru hesaplama testleri."""

import unittest

from src.collabpersona.game_engine import Match, closest_teams, compute_target

A_WINS = {"A": [20, 30], "B": [40, 60]}  # hedef 30 -> A ort. 25 daha yakın
B_WINS = {"A": [40, 60], "B": [20, 30]}
TIE = {"A": [40, 60], "B": [50, 50]}  # iki ortalama da 50


class GameEngineTests(unittest.TestCase):
    def test_target_is_eighty_percent_of_mean(self) -> None:
        self.assertAlmostEqual(compute_target([10, 20, 30, 40]), 20.0)

    def test_empty_bids_raise(self) -> None:
        with self.assertRaises(ValueError):
            compute_target([])

    def test_closest_team_wins(self) -> None:
        # Ortalama 37.5, hedef 30; A ort. 25 (fark 5), B ort. 50 (fark 20)
        target, winners = closest_teams({"A": [20, 30], "B": [40, 60]})
        self.assertAlmostEqual(target, 30.0)
        self.assertEqual(winners, ["A"])

    def test_tie_returns_all_tied_teams(self) -> None:
        # İki takımın ortalaması da 50, hedef 40 -> ikisi de 10 uzakta
        _, winners = closest_teams({"A": [40, 60], "B": [50, 50]})
        self.assertEqual(winners, ["A", "B"])


class MatchTests(unittest.TestCase):
    def test_full_match_with_fixed_bids(self) -> None:
        match = Match()
        for bids in [A_WINS] * 7 + [B_WINS] * 2 + [TIE]:
            match.play_round(bids)
        self.assertTrue(match.is_over)
        self.assertEqual(len(match.rounds), 10)
        self.assertEqual(match.hp, {"A": 8, "B": 3})  # A 2 tur, B 7 tur kaybetti
        self.assertEqual(match.rounds_won(), {"A": 7, "B": 2})
        self.assertEqual(match.winner(), "A")  # K9
        with self.assertRaises(RuntimeError):
            match.play_round(A_WINS)  # 11. tur yok

    def test_tie_round_costs_no_hp(self) -> None:  # K2
        match = Match()
        result = match.play_round(TIE)
        self.assertIsNone(result.winner)
        self.assertEqual(match.hp, {"A": 10, "B": 10})

    def test_equal_round_wins_is_a_drawn_match(self) -> None:  # K9
        match = Match(num_rounds=2)
        match.play_round(A_WINS)
        match.play_round(B_WINS)
        self.assertIsNone(match.winner())


if __name__ == "__main__":
    unittest.main()
