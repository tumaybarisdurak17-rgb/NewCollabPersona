"""Oyun motoru hesaplama testleri."""

import unittest

from src.collabpersona.game_engine import closest_teams, compute_target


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


if __name__ == "__main__":
    unittest.main()
