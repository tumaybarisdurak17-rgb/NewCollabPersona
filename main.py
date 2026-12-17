"""Deney çalıştırıcı.

Örnek:
    python main.py --scenarios S1 S2 --matchups T1-T3 --seeds 1 2 3 --out results/exp02

Her çalıştırma --out klasörüne (varsayılan results/<zaman>/) meta.json,
calls.jsonl, rounds.jsonl ve matches.jsonl yazar. Döngü sırası seed -> senaryo
-> eşleşme; böylece çalıştırma yarıda kesilse de S1 ve S2 maçları dengeli kalır.

Kaldığı yerden devam: Aynı --out ile yeniden çalıştırılınca matches.jsonl'da
status=ok olan maçlar tekrar oynatılmaz. Her maç denemesi bir deneme
kimliği (match_attempt) taşır. Sonu gelmemiş denemeler (süreç kesilmiş) matches.jsonl'a
status=incomplete olarak yazılır. Analiz yalnızca status=ok denemeleri kullanır.
"""

import argparse
import json
import socket
import subprocess
from datetime import datetime
from pathlib import Path

import ollama

from src.collabpersona import config
from src.collabpersona.ollama_client import LLMCallError
from src.collabpersona.run_logger import RunLogger
from src.collabpersona.scenarios import run_match


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def gpu_info() -> str | None:
    """NVIDIA GPU adı, belleği ve sürücüsü; nvidia-smi yoksa None."""
    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.total,driver_version",
             "--format=csv,noheader"], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return out.stdout.strip() or None


def write_meta(out_dir: Path, args: argparse.Namespace) -> None:
    """Tekrarlanabilirlik için çalıştırma bilgisini kaydeder (K8: temperature).

    Klasörde meta.json varsa (devam eden çalıştırma) ezilmez; yeni bilgi
    meta_<zaman>.json dosyasına yazılır.
    """
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                            capture_output=True, text=True).stdout.strip()
    now = datetime.now()
    meta = {
        "started": now.isoformat(timespec="seconds"),
        "git_commit": commit,
        "hostname": socket.gethostname(),
        "gpu": gpu_info(),
        "args": vars(args),
        "model": config.MODEL,
        "model_parameters": ollama.show(config.MODEL).parameters,  # temperature dahil
        "num_ctx": config.NUM_CTX,
        "num_predict": config.NUM_PREDICT,
        "timeout_s": config.TIMEOUT_S,
        "max_retries": config.MAX_RETRIES,
        "starting_hp": config.STARTING_HP,
        "num_rounds": config.NUM_ROUNDS,
        "hp_warning_threshold": config.HP_WARNING_THRESHOLD,
    }
    path = out_dir / "meta.json"
    if path.exists():
        path = out_dir / f"meta_{now:%Y%m%d_%H%M%S}.json"
    path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")


def mark_incomplete(out_dir: Path, logger: RunLogger) -> set[str]:
    """Kesilmiş denemeleri işaretler; status=ok olan match_id'leri döndürür.

    Turu yazılmış ama matches.jsonl'da kaydı olmayan her (match_id, match_attempt)
    çifti için status=incomplete kaydı eklenir.
    """
    matches = read_jsonl(out_dir / "matches.jsonl")
    closed = {(m["match_id"], m.get("match_attempt")) for m in matches}
    open_attempts: dict[tuple, dict] = {}
    for r in read_jsonl(out_dir / "rounds.jsonl"):
        key = (r["match_id"], r.get("match_attempt"))
        if key not in closed:
            open_attempts[key] = r  # son yazılan tur kalır
    for (match_id, attempt), r in open_attempts.items():
        logger.write("matches", {"match_id": match_id, "match_attempt": attempt,
                                 "scenario": r["scenario"], "seed": r["seed"],
                                 "teams": r["teams"], "status": "incomplete",
                                 "rounds_played": r["round"]})
        print(f"Yarım kalmış deneme işaretlendi: {match_id} ({attempt})")
    return {m["match_id"] for m in matches if m["status"] == "ok"}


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
    done = mark_incomplete(out_dir, logger)
    print(f"Çıktı klasörü: {out_dir} (tamamlanmış maç: {len(done)})")
    host = socket.gethostname()

    for seed in args.seeds:
        for scenario in args.scenarios:
            for matchup in args.matchups:
                team_a, team_b = matchup.split("-")
                match_id = f"{scenario}_{team_a}v{team_b}_seed{seed}"
                if match_id in done:
                    print(f"{match_id}: zaten tamamlanmış, atlandı", flush=True)
                    continue
                start = datetime.now()
                attempt = f"{host}_{start:%Y%m%d_%H%M%S}"
                try:
                    s = run_match(team_a, team_b, scenario, seed, logger, attempt=attempt)
                    result = f"turlar {s['rounds_won']}, HP {s['hp']}, kazanan {s['winner_team'] or 'berabere'}"
                except LLMCallError as error:
                    result = f"BAŞARISIZ: {error}"
                minutes = (datetime.now() - start).total_seconds() / 60
                print(f"{scenario} {matchup} seed={seed}: {result} ({minutes:.1f} dk)", flush=True)


if __name__ == "__main__":
    main()
