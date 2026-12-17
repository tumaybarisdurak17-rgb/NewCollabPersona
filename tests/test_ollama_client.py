"""Yeniden denemeli model çağrısı testleri (gerçek Ollama kullanılmaz)."""

import random
import unittest

from src.collabpersona.config import MAX_RETRIES
from src.collabpersona.ollama_client import LLMCallError, call_with_retry
from src.collabpersona.response_validator import InvalidNumberError, extract_bid


def fake_chat(replies: list):
    """Sırayla verilen yanıtları döndüren sahte model; Exception ise fırlatır."""
    it = iter(replies)

    def chat_fn(system: str, user: str, seed: int) -> tuple[str, dict]:
        reply = next(it)
        if isinstance(reply, Exception):
            raise reply
        if isinstance(reply, tuple):  # (metin, done_reason)
            return reply[0], {"done_reason": reply[1]}
        return reply, {"done_reason": "stop"}

    return chat_fn


class ExtractBidTests(unittest.TestCase):
    def test_takes_last_bid_phrase(self) -> None:
        text = "Last time I would propose the number 60, but now... My final bid is **33**"
        self.assertEqual(extract_bid(text), 33)
        self.assertEqual(extract_bid("Reasoning. I propose the number 45."), 45)

    def test_rejects_missing_or_out_of_range(self) -> None:
        for text in ("I think 45 is good.", "My final bid is 0", "My final bid is 150"):
            with self.subTest(text=text), self.assertRaises(InvalidNumberError):
                extract_bid(text)


class CallWithRetryTests(unittest.TestCase):
    def test_retries_until_valid_and_logs_each_attempt(self) -> None:
        logs: list[dict] = []
        chat_fn = fake_chat([TimeoutError("yavaş"), "no number", "My final bid is 21"])
        text, bid = call_with_retry("S", "U", random.Random(1), extract_bid, logs.append, chat_fn)
        self.assertEqual(bid, 21)
        self.assertEqual([r["attempt"] for r in logs], [0, 1, 2])
        self.assertIsNotNone(logs[0]["error"])
        self.assertIsNone(logs[2]["error"])
        # her denemede farklı seed
        self.assertEqual(len({r["call_seed"] for r in logs}), 3)

    def test_truncated_response_is_logged_and_retried(self) -> None:
        logs: list[dict] = []
        chat_fn = fake_chat([("My final bid is 40 and then", "length"), "My final bid is 22"])
        _, bid = call_with_retry("S", "U", random.Random(1), extract_bid, logs.append, chat_fn)
        self.assertEqual(bid, 22)  # kesik yanıttaki 40 kullanılmadı
        self.assertEqual(logs[0]["done_reason"], "length")
        self.assertEqual(logs[0]["raw_response"], "My final bid is 40 and then")
        self.assertIsNone(logs[0]["number"])
        self.assertIn("length", logs[0]["error"])
        self.assertEqual(logs[1]["done_reason"], "stop")

    def test_raises_after_all_attempts_fail(self) -> None:
        logs: list[dict] = []
        chat_fn = fake_chat(["bad"] * (MAX_RETRIES + 1))
        with self.assertRaises(LLMCallError):
            call_with_retry("S", "U", random.Random(1), extract_bid, logs.append, chat_fn)
        self.assertEqual(len(logs), MAX_RETRIES + 1)


if __name__ == "__main__":
    unittest.main()
