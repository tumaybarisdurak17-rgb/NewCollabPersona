"""Deney çalıştırıcı.

Örnek:
    python main.py --scenarios S1 S2 --matchups T1-T3 --seeds 1 2 3

Her çalıştırma results/<zaman>/ altına meta.json, calls.jsonl, rounds.jsonl
ve matches.jsonl yazar. Döngü sırası seed -> senaryo -> eşleşme; böylece
çalıştırma yarıda kesilse de S1 ve S2 maçları dengeli kalır.
"""

import argparse
import json
import subprocess
from datetime import datetime
from pathlib import Path

import ollama

from src.collabpersona import config
from src.collabpersona.ollama_client import LLMCallError
from src.collabpersona.run_logger import RunLogger
from src.collabpersona.scenarios import run_match


def write_meta(out_dir: Path, args: argparse.Namespace) -> None:
    """Tekrarlanabilirlik için çalıştırma bilgisini kaydeder (K8: temperature)."""
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                            capture_output=True, text=True).stdout.strip()
    meta = {
        "started": datetime.now().isoformat(timespec="seconds"),
        "git_commit": commit,
        "args": vars(args),
        "model": config.MODEL,
        "model_parameters": ollama.show(config.MODEL).parameters,  # temperature dahil
        "num_ctx": config.NUM_CTX,
        "timeout_s": config.TIMEOUT_S,
        "max_retries": config.MAX_RETRIES,
        "starting_hp": config.STARTING_HP,
        "num_rounds": config.NUM_ROUNDS,
        "hp_warning_threshold": config.HP_WARNING_THRESHOLD,
    }
    (out_dir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2),
                                       encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="CollabPersona deneyi")
    parser.add_argument("--scenarios", nargs="+", default=["S1", "S2"], choices=["S1", "S2"])
    parser.add_argument("--matchups", nargs="+", default=["T1-T3"],
                        help="Örn. T1-T1 T1-T2 T1-T3")
    parser.add_argument("--seeds", nargs="+", type=int, default=[1])
    parser.add_argument("--out", default=None, help="Çıktı klasörü (varsayılan: results/<zaman>)")
    args = parser.parse_args()

    out_dir = Path(args.out or Path(config.RESULTS_DIR) / datetime.now().strftime("%Y%m%d_%H%M%S"))
    logger = RunLogger(out_dir)
    write_meta(out_dir, args)
    print(f"Çıktı klasörü: {out_dir}")

    for seed in args.seeds:
        for scenario in args.scenarios:
            for matchup in args.matchups:
                team_a, team_b = matchup.split("-")
                start = datetime.now()
                try:
                    s = run_match(team_a, team_b, scenario, seed, logger)
                    result = f"turlar {s['rounds_won']}, HP {s['hp']}, kazanan {s['winner_team'] or 'berabere'}"
                except LLMCallError as error:
                    result = f"BAŞARISIZ: {error}"
                minutes = (datetime.now() - start).total_seconds() / 60
                print(f"{scenario} {matchup} seed={seed}: {result} ({minutes:.1f} dk)", flush=True)


if __name__ == "__main__":
    main()
