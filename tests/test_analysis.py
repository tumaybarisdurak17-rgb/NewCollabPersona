"""Analiz testleri: ki-kare uyum testi (K16)."""

import unittest

from analysis import chi2_equal_split, chi2_tests


def fake_round(scenario: str, teams: tuple[str, str], winner: str | None) -> dict:
    return {"scenario": scenario, "teams": {"A": teams[0], "B": teams[1]}, "winner": winner}


class Chi2Tests(unittest.TestCase):
    def test_equal_wins_give_p_one(self) -> None:
        self.assertEqual(chi2_equal_split(50, 50), (0.0, 1.0))

    def test_known_value(self) -> None:
        # 60/40: χ² = 20² / 100 = 4; df = 1'de p = 0,0455
        chi2, p = chi2_equal_split(60, 40)
        self.assertAlmostEqual(chi2, 4.0)
        self.assertAlmostEqual(p, 0.04550026, places=6)

    def test_critical_value_gives_p_005(self) -> None:
        # df = 1, α = 0,05 için kritik değer 3,841459
        chi2 = 3.841459
        n = 100
        a = (n + (chi2 * n) ** 0.5) / 2
        self.assertAlmostEqual(chi2_equal_split(a, n - a)[1], 0.05, places=6)

    def test_symmetric(self) -> None:
        self.assertEqual(chi2_equal_split(70, 30), chi2_equal_split(30, 70))

    def test_no_decisive_rounds(self) -> None:
        self.assertEqual(chi2_equal_split(0, 0), (0.0, 1.0))

    def test_ties_are_excluded_and_counted(self) -> None:
        rounds = ([fake_round("S1", ("T1", "T2"), "A")] * 60
                  + [fake_round("S1", ("T1", "T2"), "B")] * 40
                  + [fake_round("S1", ("T1", "T2"), None)] * 7)
        t = chi2_tests(rounds)[("S1", "T1-T2")]
        self.assertEqual((t["A"], t["B"], t["ties"]), (60, 40, 7))
        self.assertAlmostEqual(t["chi2"], 4.0)
        self.assertTrue(t["significant"])
        self.assertTrue(t["paper_significant"])  # makalede S1 T1-T2 yıldızlı

    def test_groups_by_scenario_and_matchup(self) -> None:
        rounds = [fake_round("S1", ("T2", "T2"), "A"), fake_round("S2", ("T2", "T2"), "B")]
        tests = chi2_tests(rounds)
        self.assertEqual(set(tests), {("S1", "T2-T2"), ("S2", "T2-T2")})
        self.assertFalse(tests[("S1", "T2-T2")]["paper_significant"])


if __name__ == "__main__":
    unittest.main()
