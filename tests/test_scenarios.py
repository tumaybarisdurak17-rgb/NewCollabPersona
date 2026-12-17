"""Maç yürütücüsü testleri (sahte model ile, Ollama'sız)."""

import json
import tempfile
import unittest
from pathlib import Path

from src.collabpersona.ollama_client import LLMCallError
from src.collabpersona.run_logger import RunLogger
from src.collabpersona.scenarios import run_match


def fake_chat(system: str, user: str, seed: int) -> tuple[str, dict]:
    """A takımı hep 20, B takımı hep 60 der; yorum isteğine metin döner."""
    if "brief feedback" in user:
        return "Looks reasonable.", {"done_reason": "stop"}
    bid = 20 if "You are on Team A" in system else 60
    phrase = "I propose the number" if "I propose the number X" in user else "My final bid is"
    return f"Some reasoning. {phrase} {bid}", {"done_reason": "stop"}


def read_jsonl(folder: str, kind: str) -> list[dict]:
    path = Path(folder, f"{kind}.jsonl")
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


class S1Tests(unittest.TestCase):
    def test_full_s1_match_is_played_and_logged(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            summary = run_match("T1", "T3", "S1", 7, RunLogger(tmp), fake_chat)
            calls = read_jsonl(tmp, "calls")
            rounds = read_jsonl(tmp, "rounds")
            matches = read_jsonl(tmp, "matches")
        self.assertEqual(summary["winner_team"], "T1")
        self.assertEqual(summary["hp"], {"A": 10, "B": 0})
        self.assertEqual(len(calls), 40)  # 10 tur x 4 ajan
        self.assertEqual(len(rounds), 10)
        self.assertEqual(matches[0]["status"], "ok")
        first = calls[0]
        for key in ("match_id", "scenario", "seed", "round", "agent", "phase",
                    "prompt", "raw_response", "number", "duration_s", "call_seed"):
            self.assertIn(key, first)
        self.assertEqual(first["agent"], "Rachel Stein")

    def test_full_s2_match_with_feedback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            summary = run_match("T2", "T3", "S2", 3, RunLogger(tmp), fake_chat)
            calls = read_jsonl(tmp, "calls")
            rounds = read_jsonl(tmp, "rounds")
        self.assertEqual(summary["winner_team"], "T2")
        self.assertEqual(len(calls), 120)  # 10 tur x 4 ajan x 3 aşama
        self.assertEqual([c["phase"] for c in calls[:12]],
                         ["initial"] * 4 + ["feedback"] * 4 + ["final"] * 4)
        # A1'in teklifine yorumu takım arkadaşı A2 yazar
        self.assertEqual(calls[4]["slot"], "A2")
        self.assertEqual(rounds[0]["initial"]["A1"], 20)
        self.assertEqual(rounds[0]["feedback"]["A1"], "Looks reasonable.")
        # 2. turun prompt'unda önceki yorum geçmişte yer alır (F_i,1:n-1)
        self.assertIn("Feedback you received from your teammate", calls[12]["prompt"]["system"])

    def test_failed_call_marks_match_failed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(LLMCallError):
                run_match("T1", "T2", "S1", 1, RunLogger(tmp), lambda s, u, seed: ("no bid", {"done_reason": "stop"}))
            matches = read_jsonl(tmp, "matches")
        self.assertEqual(matches[0]["status"], "failed")


if __name__ == "__main__":
    unittest.main()
