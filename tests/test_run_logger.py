"""Kara kutu (JSONL) testleri."""

import json
import tempfile
import unittest
from pathlib import Path

from src.collabpersona.run_logger import RunLogger


class RunLoggerTests(unittest.TestCase):
    def test_appends_one_json_line_per_record(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            logger = RunLogger(tmp)
            logger.write("calls", {"match_id": "m1", "number": 42, "raw_response": "ğüş"})
            logger.write("calls", {"match_id": "m1", "number": None})
            lines = Path(tmp, "calls.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 2)
        first = json.loads(lines[0])
        self.assertEqual(first["number"], 42)
        self.assertEqual(first["raw_response"], "ğüş")
        self.assertIn("time", first)


if __name__ == "__main__":
    unittest.main()
