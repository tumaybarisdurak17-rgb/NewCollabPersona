"""Kara kutu: her model çağrısı, her tur ve her maç JSONL dosyalarına yazılır.

Bir çalıştırmanın klasöründe üç dosya olur (her satır bir JSON kaydı):
    calls.jsonl   — her çağrı denemesi (başarısızlar dahil)
    rounds.jsonl  — her turun sonucu
    matches.jsonl — her maçın sonucu (başarısız maçlar dahil)
"""

import json
from datetime import datetime
from pathlib import Path


class RunLogger:
    def __init__(self, out_dir: str | Path) -> None:
        self.out_dir = Path(out_dir)
        self.out_dir.mkdir(parents=True, exist_ok=True)

    def write(self, kind: str, record: dict) -> None:
        """`kind` = "calls", "rounds" veya "matches"."""
        record = {"time": datetime.now().isoformat(timespec="seconds"), **record}
        with open(self.out_dir / f"{kind}.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
