"""Deney sonuçlarının analizi (Bölüm 4.3 metrikleri).

Örnek:
    python analysis.py results/exp01_T1T3 results/exp02 --out results/analysis

Birden fazla sonuç klasörünü birlikte okur. Yalnızca matches.jsonl'da
status=ok olan maç denemelerinin (match_id, match_attempt) turları kullanılır;
failed ve incomplete denemeler dışlanır. Aynı match_id iki klasörde de
tamamlanmışsa hata verir (aynı maç iki kez sayılmasın).

Çıktılar (--out):
    summary.csv / summary.md — bizim değerler ve makale değerleri yan yana
    itsd_by_round.csv        — tur tur ITSD (Şekil 3 için)

Metrikler:
    Win Rate (K1): tur bazında ve maç bazında, yüzde. Beraberlikler (K2, K9)
        paydada sayılır ve ayrı satırda verilir.
    ITSD (Denklem 5, K3): her turda iki takım arkadaşının nihai tekliflerinin
        popülasyon standart sapması (S2'de nihai teklif = yorumdan sonraki teklif).
    Varyans (Denklem 6, 1/n), aralık (Denklem 7) ve CV = popülasyon std / ortalama:
        her ajan için bir maçtaki 10 nihai tekliften hesaplanır, sonra maçlar
        (seed'ler) üzerinden ortalaması alınır.
"""

import argparse
import csv
import json
import statistics
from collections import defaultdict
from pathlib import Path

# Makale değerleri (Tamer & Gümüş 2025). Anahtar: (metrik, senaryo, eşleşme, kim).
# Win Rate'in paydası makalede belirsiz (K1): değer iki satıra da yazılır.
PAPER = {
    ("Varyans", "S1", "T1-T3", "Robbie Cruz"): 470.15,
    ("Aralık", "S1", "T1-T3", "Robbie Cruz"): 67.2,
    ("CV", "S1", "T1-T3", "Robbie Cruz"): 0.895,
    ("CV", "S2", "T1-T3", "Robbie Cruz"): 0.283,
    ("CV", "S1", "T1-T3", "Rachel Stein"): 0.473,
    ("CV", "S2", "T1-T3", "Rachel Stein"): 0.163,
    ("Win Rate tur (%)", "S1", "T1-T3", "T1"): 63,
    ("Win Rate tur (%)", "S2", "T1-T3", "T1"): 53,
    ("Win Rate maç (%)", "S1", "T1-T3", "T1"): 63,
    ("Win Rate maç (%)", "S2", "T1-T3", "T1"): 53,
}
SIDES = ("A", "B")


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def load(folders: list[Path]) -> tuple[list[dict], list[dict]]:
    """Tamamlanmış maçları ve onların turlarını döndürür."""
    matches, rounds, seen = [], [], {}
    for folder in folders:
        ok = [m for m in read_jsonl(folder / "matches.jsonl") if m["status"] == "ok"]
        for m in ok:
            if m["match_id"] in seen:
                raise ValueError(f"{m['match_id']} hem {seen[m['match_id']]} hem {folder} içinde tamamlanmış.")
            seen[m["match_id"]] = folder
        keys = {(m["match_id"], m.get("match_attempt")) for m in ok}
        matches += ok
        rounds += [r for r in read_jsonl(folder / "rounds.jsonl")
                   if (r["match_id"], r.get("match_attempt")) in keys]
    return matches, rounds


def matchup(record: dict) -> str:
    return f"{record['teams']['A']}-{record['teams']['B']}"


def win_rates(matches: list[dict], rounds: list[dict]) -> list[dict]:
    rows = []
    groups = defaultdict(lambda: {"m": [], "r": []})
    for m in matches:
        groups[(m["scenario"], matchup(m))]["m"].append(m)
    for r in rounds:
        groups[(r["scenario"], matchup(r))]["r"].append(r)
    for (scenario, mu), g in sorted(groups.items()):
        n, teams = len(g["m"]), g["m"][0]["teams"]
        for side in SIDES:
            team = teams[side]
            round_wr = 100 * sum(r["winner"] == side for r in g["r"]) / len(g["r"])
            match_wr = 100 * sum(m["winner_side"] == side for m in g["m"]) / n
            rows.append(row("Win Rate tur (%)", scenario, mu, team, round_wr, n))
            rows.append(row("Win Rate maç (%)", scenario, mu, team, match_wr, n))
        rows.append(row("Beraberlik tur (%)", scenario, mu, "-",
                        100 * sum(r["winner"] is None for r in g["r"]) / len(g["r"]), n))
        rows.append(row("Beraberlik maç (%)", scenario, mu, "-",
                        100 * sum(m["winner_side"] is None for m in g["m"]) / n, n))
    return rows


def itsd(rounds: list[dict]) -> tuple[list[dict], list[dict]]:
    """Özet satırları (tüm turların ortalaması) ve tur tur tabloyu döndürür."""
    values = defaultdict(list)  # (senaryo, eşleşme, takım, tur) -> seed'ler üzerinden ITSD
    for r in rounds:
        for side in SIDES:
            sd = statistics.pstdev([r["final"][f"{side}1"], r["final"][f"{side}2"]])
            values[(r["scenario"], matchup(r), r["teams"][side], r["round"])].append(sd)
    by_round = [{"scenario": s, "matchup": mu, "team": t, "round": rn,
                 "itsd_mean": statistics.mean(v), "n": len(v)}
                for (s, mu, t, rn), v in sorted(values.items())]
    overall = defaultdict(list)
    for (s, mu, t, _), v in values.items():
        overall[(s, mu, t)] += v
    n_matches = {(s, mu, t): max(x["n"] for x in by_round
                                 if (x["scenario"], x["matchup"], x["team"]) == (s, mu, t))
                 for (s, mu, t) in overall}
    summary = [row("ITSD", s, mu, t, statistics.mean(v), n_matches[(s, mu, t)])
               for (s, mu, t), v in sorted(overall.items())]
    return summary, by_round


def agent_stats(rounds: list[dict]) -> list[dict]:
    bids = defaultdict(list)  # (senaryo, eşleşme, slot, ajan, maç) -> nihai teklifler
    for r in sorted(rounds, key=lambda r: (r["match_id"], r["round"])):
        for slot, bid in r["final"].items():
            bids[(r["scenario"], matchup(r), slot, r["players"][slot], r["match_id"])].append(bid)
    per_agent = defaultdict(lambda: {"Varyans": [], "Aralık": [], "CV": []})
    for (s, mu, slot, agent, _), b in bids.items():
        stats = per_agent[(s, mu, slot, agent)]
        stats["Varyans"].append(statistics.pvariance(b))
        stats["Aralık"].append(max(b) - min(b))
        stats["CV"].append(statistics.pstdev(b) / statistics.mean(b))
    return [row(metric, s, mu, agent, statistics.mean(v), len(v))
            for (s, mu, slot, agent), stats in sorted(per_agent.items())
            for metric, v in stats.items()]


def row(metric: str, scenario: str, mu: str, who: str, value: float, n: int) -> dict:
    return {"metric": metric, "scenario": scenario, "matchup": mu, "who": who,
            "ours": round(value, 3), "paper": PAPER.get((metric, scenario, mu, who), ""),
            "n_seeds": n}


def write_outputs(out: Path, rows: list[dict], by_round: list[dict]) -> None:
    out.mkdir(parents=True, exist_ok=True)
    for name, data in (("summary.csv", rows), ("itsd_by_round.csv", by_round)):
        with open(out / name, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(data[0]))
            writer.writeheader()
            writer.writerows(data)
    lines = ["| Metrik | Senaryo | Eşleşme | Kim | Bizim | Makale | n (seed) |",
             "|---|---|---|---|---|---|---|"]
    lines += [f"| {r['metric']} | {r['scenario']} | {r['matchup']} | {r['who']} | "
              f"{r['ours']} | {r['paper']} | {r['n_seeds']} |" for r in rows]
    lines += ["", "Win Rate'in paydası makalede belirsiz (K1); makale değeri iki satıra da yazıldı.",
              "Makale 10 seed kullanır; bizim n sütununa bakın."]
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="CollabPersona analizi")
    parser.add_argument("folders", nargs="+", type=Path, help="Sonuç klasörleri")
    parser.add_argument("--out", type=Path, default=Path("results/analysis"))
    args = parser.parse_args()

    matches, rounds = load(args.folders)
    itsd_rows, by_round = itsd(rounds)
    rows = win_rates(matches, rounds) + itsd_rows + agent_stats(rounds)
    write_outputs(args.out, rows, by_round)
    print(f"{len(matches)} maç, {len(rounds)} tur okundu -> {args.out}")
    for r in rows:
        print(f"{r['scenario']} {r['matchup']} {r['metric']:<20} {r['who']:<14} "
              f"{r['ours']:>8}  makale: {r['paper']!s:<7} n={r['n_seeds']}")


if __name__ == "__main__":
    main()
