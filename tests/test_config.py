"""Persona ve takım ayarlarının tutarlılık testleri."""

import unittest

from src.collabpersona.config import PERSONAS, TEAMS


class ConfigTests(unittest.TestCase):
    def test_three_teams_of_two_known_personas(self) -> None:
        self.assertEqual(set(TEAMS), {"T1", "T2", "T3"})
        members = [name for team in TEAMS.values() for name in team]
        self.assertEqual(len(members), 6)
        self.assertEqual(set(members), set(PERSONAS))

    def test_every_persona_has_all_fields(self) -> None:
        for name, persona in PERSONAS.items():
            with self.subTest(name=name):
                self.assertEqual(
                    set(persona), {"occupation", "personality", "background"}
                )
                self.assertTrue(all(v.strip() for v in persona.values()))


if __name__ == "__main__":
    unittest.main()
