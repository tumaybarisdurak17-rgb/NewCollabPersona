"""Deney sonuçlarının analizi (Bölüm 4.3 metrikleri).

Örnek:
    python analysis.py results/exp01_T1T3 results/exp02 --out results/analysis

Birden fazla sonuç klasörünü birlikte okur. Yalnızca matches.jsonl'da
status=ok olan maç denemelerinin (match_id, match_attempt) turları kullanılır;
failed ve incomplete denemeler dışlanır. Aynı match_id iki klasörde de
tamamlanmışsa hata verir (aynı maç iki kez sayılmasın).

Çıktılar (--out):
    summary.csv / summary.md — bizim değerler ve makale değerleri yan yana;
                               summary.md başında Tablo 1 ve ITSD (S1/S2) tabloları
    itsd_by_round.csv        — tur tur ITSD (Şekil 3 için)
    --figures                — eşleşme başına grafikler ve fig3_itsd_by_round_all.png

Metrikler:
    Win Rate (K1): tur bazında ve maç bazında, yüzde. Beraberlikler (K2, K9)
        paydada sayılır ve ayrı satırda verilir.
    Ki-kare (K16): her senaryo ve eşleşmede A ve B'nin tur kazanımları (beraberlikler
        hariç), eşit güç (50/50) varsayımına karşı uyum testi, df = 1, p < 0,05.
    ITSD (Denklem 5, K3): her turda iki takım arkadaşının nihai tekliflerinin
        popülasyon standart sapması (S2'de nihai teklif = yorumdan sonraki teklif).
    Varyans (Denklem 6, 1/n), aralık (Denklem 7) ve CV = popülasyon std / ortalama:
        her ajan için bir maçtaki 10 nihai tekliften hesaplanır, sonra maçlar
        (seed'ler) üzerinden ortalaması alınır.
"""

import argparse
import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

# Makale değerleri (Tamer & Gümüş 2025). Anahtar: (metrik, senaryo, eşleşme, kim).
PAPER = {
    ("Varyans", "S1", "T1-T3", "Robbie Cruz"): 470.15,
    ("Aralık", "S1", "T1-T3", "Robbie Cruz"): 67.2,
    ("CV", "S1", "T1-T3", "Robbie Cruz"): 0.895,
    ("CV", "S2", "T1-T3", "Robbie Cruz"): 0.283,
    ("CV", "S1", "T1-T3", "Rachel Stein"): 0.473,
    ("CV", "S2", "T1-T3", "Rachel Stein"): 0.163,
}
TEAMS = ("T1", "T2", "T3")
SIDES = ("A", "B")

# Tablo 1 (makale s. 6): satır takımının sütun takımına karşı Win Rate'i (%).
# Makalede * (χ² ile anlamlı, p < 0,05) yalnızca T1 satırında; eşleşme düzeyinde okunur (K16).
PAPER_SIGNIFICANT = {("S1", "T1-T2"), ("S1", "T1-T3"), ("S2", "T1-T2")}
ALPHA = 0.05  # K16
TABLE1 = {
    "S1": {"T1": {"T1": 46, "T2": 58, "T3": 63},
           "T2": {"T1": 25, "T2": 46, "T3": 48},
           "T3": {"T1": 28, "T2": 43, "T3": 38}},
    "S2": {"T1": {"T1": 51, "T2": 54, "T3": 53},
           "T2": {"T1": 34, "T2": 41, "T3": 34},
           "T3": {"T1": 35, "T2": 44, "T3": 53}},
}


def table1_key(team: str, opponent: str) -> tuple[str, str]:
    """Bizim kayıtlarda eşleşme küçük numaralı takım önde yazılır (ör. T1-T3; T3 B tarafı).
    Kendi kendine eşleşmede makale tek değer verir; A tarafına yazılır (K15)."""
    mu = "-".join(sorted((team, opponent)))
    return mu, f"{team} (A)" if team == opponent else team


# Win Rate'in paydası makalede belirsiz (K1); tur bazlı değer ana ölçüdür, makale değeri
# maç satırına da yazılır.
PAPER.update({(metric, s, *table1_key(team, opp)): value
              for s, by_team in TABLE1.items()
              for team, by_opp in by_team.items()
              for opp, value in by_opp.items()
              for metric in ("Win Rate tur (%)", "Win Rate maç (%)")})

# K14: kesik yanıt (done_reason=length) içeren S2 maçları analizden dışlanır;
# kayıtlar silinmez, maçlar results/exp03_S2_rerun içinde yeniden oynanır.
EXCLUDED = {
    ("exp01_T1T3", "S2_T1vT3_seed1"),
    ("exp01_T1T3", "S2_T1vT3_seed3"),
    ("exp02_T1T3", "S2_T1vT3_seed4"),
    ("exp02_T1T3", "S2_T1vT3_seed5"),
    ("exp02_T1T3", "S2_T1vT3_seed6"),
    ("exp02_T1T3", "S2_T1vT3_seed10"),
}


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def load(folders: list[Path]) -> tuple[list[dict], list[dict]]:
    """Tamamlanmış maçları ve onların turlarını döndürür (EXCLUDED hariç)."""
    matches, rounds, seen = [], [], {}
    for folder in folders:
        ok = [m for m in read_jsonl(folder / "matches.jsonl")
              if m["status"] == "ok" and (folder.name, m["match_id"]) not in EXCLUDED]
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


def label(record: dict, side: str, name: str) -> str:
    """İki takım aynıysa (ör. T1-T1) tarafları ayırmak için adın sonuna (A)/(B) eklenir."""
    teams = record["teams"]
    return f"{name} ({side})" if teams["A"] == teams["B"] else name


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
            team = label(g["m"][0], side, teams[side])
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
            values[(r["scenario"], matchup(r), label(r, side, r["teams"][side]), r["round"])].append(sd)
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
            bids[(r["scenario"], matchup(r), slot, label(r, slot[0], r["players"][slot]),
                  r["match_id"])].append(bid)
    per_agent = defaultdict(lambda: {"Varyans": [], "Aralık": [], "CV": [],
                                     "Std": [], "Ortalama teklif": []})
    for (s, mu, slot, agent, _), b in bids.items():
        stats = per_agent[(s, mu, slot, agent)]
        stats["Varyans"].append(statistics.pvariance(b))
        stats["Aralık"].append(max(b) - min(b))
        stats["CV"].append(statistics.pstdev(b) / statistics.mean(b))  # K12
        stats["Std"].append(statistics.pstdev(b))
        stats["Ortalama teklif"].append(statistics.mean(b))
    return [row(metric, s, mu, agent, statistics.mean(v), len(v))
            for (s, mu, slot, agent), stats in sorted(per_agent.items())
            for metric, v in stats.items()]


def chi2_equal_split(a: int, b: int) -> tuple[float, float]:
    """K16: iki sayının eşit güç (50/50) varsayımına karşı ki-kare uyum testi, df = 1.
    χ² = Σ (gözlenen − beklenen)² / beklenen = (a − b)² / (a + b);
    df = 1'de p = P(X ≥ χ²) = erfc(√(χ² / 2))."""
    n = a + b
    if n == 0:
        return 0.0, 1.0
    chi2 = (a - b) ** 2 / n
    return chi2, math.erfc(math.sqrt(chi2 / 2))


def chi2_tests(rounds: list[dict]) -> dict[tuple[str, str], dict]:
    """K16: her senaryo ve eşleşmede A ve B'nin tur kazanımları (beraberlikler hariç)."""
    wins = defaultdict(lambda: {"A": 0, "B": 0, "ties": 0})
    for r in rounds:
        wins[(r["scenario"], matchup(r))][r["winner"] or "ties"] += 1
    out = {}
    for key, w in sorted(wins.items()):
        chi2, p = chi2_equal_split(w["A"], w["B"])
        out[key] = {**w, "chi2": chi2, "p": p, "significant": p < ALPHA,
                    "paper_significant": key in PAPER_SIGNIFICANT}
    return out


def lower_mean_exceptions(rounds: list[dict]) -> list[dict]:
    """Ortalaması düşük olan takımın kazanmadığı turlar. İki takımda hedef 0,8 x genel
    ortalama olduğundan düşük ortalama her zaman hedefe daha yakındır; liste boş olmalı."""
    out = []
    for r in rounds:
        a, b = r["averages"]["A"], r["averages"]["B"]
        expected = None if a == b else ("A" if a < b else "B")
        if r["winner"] != expected:
            out.append({"match_id": r["match_id"], "round": r["round"], "averages": r["averages"],
                        "target": r["target"], "winner": r["winner"], "expected": expected})
    return out


def row(metric: str, scenario: str, mu: str, who: str, value: float, n: int) -> dict:
    return {"metric": metric, "scenario": scenario, "matchup": mu, "who": who,
            "ours": round(value, 3), "paper": PAPER.get((metric, scenario, mu, who), ""),
            "n_seeds": n}


def write_outputs(out: Path, rows: list[dict], by_round: list[dict],
                  tests: dict[tuple[str, str], dict]) -> None:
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
              "Makale 10 seed kullanır; bizim n sütununa bakın.", ""] + s1_s2_lines(rows)
    lines = (table1_lines(rows, tests) + chi2_lines(tests) + itsd_lines(rows)
             + ["## Tüm metrikler", ""] + lines)
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def table1_lines(rows: list[dict], tests: dict[tuple[str, str], dict]) -> list[str]:
    """Tablo 1 biçiminde tur bazlı Win Rate (K1): satır takımının sütun takımına karşı
    kazandığı turların yüzdesi; her hücrede bizim / makale. Kendi kendine eşleşmede
    A ve B tarafı ayrı verilir (K15). Yıldız (K16), makaledeki gibi eşleşmede çok tur
    kazanan takımın hücresine konur; kendi kendine eşleşmede hücrenin sonuna."""
    value = {(r["scenario"], r["matchup"], r["who"]): r["ours"]
             for r in rows if r["metric"] == "Win Rate tur (%)"}
    ties = {(r["scenario"], r["matchup"]): r["ours"]
            for r in rows if r["metric"] == "Beraberlik tur (%)"}

    def fmt(v: float | None) -> str:
        return "—" if v is None else f"{v:.0f}"

    def our_star(s: str, team: str, opp: str) -> str:
        mu = table1_key(team, opp)[0]
        t = tests.get((s, mu))
        if not t or not t["significant"]:
            return ""
        side, other = ("A", "B") if team == mu.split("-")[0] else ("B", "A")
        return "*" if team == opp or t[side] > t[other] else ""

    def paper_star(s: str, team: str, opp: str) -> str:
        key = (s, table1_key(team, opp)[0])
        return "*" if key in PAPER_SIGNIFICANT and TABLE1[s][team][opp] > TABLE1[s][opp][team] else ""

    lines = ["## Tablo 1 — tur bazlı Win Rate (%), bizim / makale", ""]
    for s in SCENARIOS:
        lines += [f"**{s}**", "", "| Takım | " + " | ".join(f"vs {t}" for t in TEAMS) + " |",
                  "|---|" + "---|" * len(TEAMS)]
        for team in TEAMS:
            cells = []
            for opp in TEAMS:
                mu, who = table1_key(team, opp)
                if team == opp:
                    ours = (f"A {fmt(value.get((s, mu, f'{team} (A)')))} · "
                            f"B {fmt(value.get((s, mu, f'{team} (B)')))}")
                else:
                    ours = fmt(value.get((s, mu, who)))
                cells.append(f"{ours}{our_star(s, team, opp)} / "
                             f"{TABLE1[s][team][opp]}{paper_star(s, team, opp)}")
            lines.append(f"| {team} | " + " | ".join(cells) + " |")
        tie_text = ", ".join(f"{mu} {fmt(v)}" for (sc, mu), v in sorted(ties.items()) if sc == s)
        lines += ["", f"Beraber biten turlar (%): {tie_text}", ""]
    lines += ["Kendi kendine eşleşmede makalenin tek değeri A tarafıyla karşılaştırılır (K15).",
              f"* = eşit güç (50/50) varsayımına karşı ki-kare uyum testi, p < {ALPHA} (K16). "
              "Makalenin yıldızları makaledeki gibi gösterilir.", ""]
    return lines


def fmt_p(p: float) -> str:
    return "< 0.0001" if p < 0.0001 else f"{p:.4f}"


def chi2_lines(tests: dict[tuple[str, str], dict]) -> list[str]:
    """K16: eşleşme başına ki-kare testi ve makalenin yıldızıyla karşılaştırma."""
    lines = ["## Ki-kare testi — tur kazanımları, beraberlikler hariç, 50/50 varsayımı (K16)", "",
             "| Senaryo | Eşleşme | A kazandı | B kazandı | Berabere | χ² (df=1) | p | Bizim * | Makale * |",
             "|---|---|---|---|---|---|---|---|---|"]
    for (s, mu), t in tests.items():
        lines.append(f"| {s} | {mu} | {t['A']} | {t['B']} | {t['ties']} | {t['chi2']:.2f} | "
                     f"{fmt_p(t['p'])} | {'*' if t['significant'] else ''} | "
                     f"{'*' if t['paper_significant'] else ''} |")
    agree = sum(t["significant"] == t["paper_significant"] for t in tests.values())
    return lines + ["", f"Makaleyle aynı sonuç: {agree}/{len(tests)} eşleşme. Çoklu karşılaştırma "
                        "düzeltmesi yapılmaz; turlar bağımsız sayılır (K16).", ""]


def itsd_lines(rows: list[dict]) -> list[str]:
    """Takım başına ortalama ITSD (tüm turlar ve seed'ler), S1 ve S2 yan yana."""
    value = {(r["scenario"], r["matchup"], r["who"]): r for r in rows if r["metric"] == "ITSD"}
    keys = sorted({(mu, who) for (_, mu, who) in value})
    lines = ["## ITSD — takım başına ortalama (pop. std, tüm turlar ve seed'ler)", "",
             "| Eşleşme | Takım | S1 | S2 | S2 − S1 | n (seed) S1/S2 |", "|---|---|---|---|---|---|"]
    for mu, who in keys:
        s1, s2 = value.get(("S1", mu, who)), value.get(("S2", mu, who))
        diff = f"{s2['ours'] - s1['ours']:.2f}" if s1 and s2 else ""
        lines.append(f"| {mu} | {who} | {s1['ours'] if s1 else ''} | {s2['ours'] if s2 else ''} | "
                     f"{diff} | {s1['n_seeds'] if s1 else ''}/{s2['n_seeds'] if s2 else ''} |")
    return lines + ["", "Makale ITSD için sayısal değer vermez (yalnızca Şekil 3, T1 eşleşmeleri).", ""]


def s1_s2_lines(rows: list[dict]) -> list[str]:
    """Ajan başına S1 ve S2 yan yana: CV = std / ortalama değişimini ayrıştırmak için."""
    metrics = ("Varyans", "Std", "Ortalama teklif", "CV")
    value = {(r["metric"], r["scenario"], r["matchup"], r["who"]): r["ours"] for r in rows}
    agents = sorted({(r["matchup"], r["who"]) for r in rows if r["metric"] == "CV"})
    lines = ["## Ajan başına S1 ve S2 (CV = std / ortalama, K12)", "",
             "| Eşleşme | Ajan | " + " | ".join(f"{m} S1 | {m} S2" for m in metrics) + " |",
             "|---|---|" + "---|" * (2 * len(metrics))]
    for mu, agent in agents:
        cells = [str(value.get((m, s, mu, agent), "")) for m in metrics for s in ("S1", "S2")]
        lines.append(f"| {mu} | {agent} | " + " | ".join(cells) + " |")
    return lines


# Grafikler: varsayılan doğrulanmış kategorik palet, sabit sırayla.
COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
INK, INK2, GRID = "#1a1a1a", "#666666", "#e7e7e7"
SCENARIOS = ("S1", "S2")


def style(ax, title: str, xlabel: str, ylabel: str) -> None:
    ax.set_title(title, color=INK, fontsize=11, loc="left")
    ax.set_xlabel(xlabel, color=INK2)
    ax.set_ylabel(ylabel, color=INK2)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=INK2)


def plot_figures(fig_dir: Path, rows: list[dict], by_round: list[dict], rounds: list[dict]) -> list[Path]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig_dir.mkdir(parents=True, exist_ok=True)
    saved = []
    team_color = {f"T{i}": COLORS[i - 1] for i in range(1, 4)}  # renk takımı izler
    mean_bid = defaultdict(list)  # (eşleşme, senaryo, slot, ajan, tur) -> seed'ler
    for r in rounds:
        for slot, bid in r["final"].items():
            mean_bid[(matchup(r), r["scenario"], slot, label(r, slot[0], r["players"][slot]),
                      r["round"])].append(bid)

    for mu in sorted({r["matchup"] for r in by_round}):
        # Grafik 1 (Şekil 3): turlara göre ITSD
        fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
        for ax, s in zip(axes, SCENARIOS):
            data = [x for x in by_round if x["matchup"] == mu and x["scenario"] == s]
            for team in sorted({x["team"] for x in data}):
                pts = [(x["round"], x["itsd_mean"]) for x in data if x["team"] == team]
                ax.plot(*zip(*pts), marker="o", markersize=5, linewidth=2,
                        color=team_color[team.split()[0]],
                        linestyle="--" if team.endswith("(B)") else "-", label=team)
            n = max((x["n"] for x in data), default=0)
            style(ax, f"{s} (n={n} seed)", "Tur", "ITSD (pop. std)")
            ax.set_xticks(range(1, 11))
        axes[0].legend(frameon=False)
        fig.suptitle(f"Turlara göre ITSD — {mu}", color=INK, x=0.01, ha="left")
        saved.append(save(fig, fig_dir / f"fig3_itsd_by_round_{mu}.png", plt))

        # Grafik 2 (Şekil 4): ajan başına varyans ve aralık, S1 ve S2
        agents = [r["who"] for r in rows if r["metric"] == "Varyans"
                  and r["matchup"] == mu and r["scenario"] == "S1"]
        fig, axes = plt.subplots(1, 2, figsize=(11, 4))
        for ax, metric in zip(axes, ("Varyans", "Aralık")):
            width = 0.38
            for j, s in enumerate(SCENARIOS):
                vals = {r["who"]: r["ours"] for r in rows
                        if r["metric"] == metric and r["matchup"] == mu and r["scenario"] == s}
                xs = [k + (j - 0.5) * (width + 0.02) for k in range(len(agents))]
                ax.bar(xs, [vals.get(a, 0) for a in agents], width, color=COLORS[j], label=s)
            ax.set_xticks(range(len(agents)), agents)
            style(ax, metric, "", metric)
        axes[0].legend(frameon=False)
        fig.suptitle(f"Ajan başına teklif varyansı ve aralığı (maç içi, seed ortalaması) — {mu}",
                     color=INK, x=0.01, ha="left")
        saved.append(save(fig, fig_dir / f"fig4_variance_range_{mu}.png", plt))

        # Grafik 3 (Şekil 5): ajanların tur tur ortalama teklifi
        fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
        for ax, s in zip(axes, SCENARIOS):
            keys = sorted({k[2:4] for k in mean_bid if k[0] == mu and k[1] == s})
            for i, (slot, agent) in enumerate(keys):
                pts = sorted((k[4], statistics.mean(v)) for k, v in mean_bid.items()
                             if k[:4] == (mu, s, slot, agent))
                ax.plot(*zip(*pts), marker="o", markersize=5, linewidth=2,
                        color=COLORS[i], label=agent)
            style(ax, s, "Tur", "Ortalama nihai teklif")
            ax.set_xticks(range(1, 11))
        axes[0].legend(frameon=False, fontsize=9)
        fig.suptitle(f"Ajanların tur tur ortalama teklifi (seed ortalaması) — {mu}",
                     color=INK, x=0.01, ha="left")
        saved.append(save(fig, fig_dir / f"fig5_mean_bid_by_round_{mu}.png", plt))

    # Grafik 4 (Şekil 3 düzeni): bütün eşleşmeler; üst satır S1, alt satır S2.
    # Renk takımı izler; kendi kendine eşleşmede B tarafı kesikli çizgi. Satır içinde ortak y.
    mus = sorted({r["matchup"] for r in by_round})
    fig, axes = plt.subplots(2, len(mus), figsize=(3.2 * len(mus), 6.5), sharey="row", squeeze=False)
    for i, s in enumerate(SCENARIOS):
        for j, mu in enumerate(mus):
            ax = axes[i][j]
            data = [x for x in by_round if x["matchup"] == mu and x["scenario"] == s]
            for team in sorted({x["team"] for x in data}):
                pts = [(x["round"], x["itsd_mean"]) for x in data if x["team"] == team]
                ax.plot(*zip(*pts), marker="o", markersize=3, linewidth=1.8,
                        color=team_color[team.split()[0]],
                        linestyle="--" if team.endswith("(B)") else "-", label=team)
            style(ax, f"{s} · {mu}", "Tur" if i == 1 else "", "ITSD" if j == 0 else "")
            ax.set_xticks(range(1, 11, 3))
            ax.legend(frameon=False, fontsize=8)
    fig.suptitle("Turlara göre ITSD, bütün eşleşmeler (seed ortalaması, pop. std)",
                 color=INK, x=0.01, ha="left")
    saved.append(save(fig, fig_dir / "fig3_itsd_by_round_all.png", plt))
    return saved


def save(fig, path: Path, plt) -> Path:
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description="CollabPersona analizi")
    parser.add_argument("folders", nargs="+", type=Path, help="Sonuç klasörleri")
    parser.add_argument("--out", type=Path, default=Path("results/analysis"))
    parser.add_argument("--figures", type=Path, default=Path("results/figures"))
    args = parser.parse_args()

    matches, rounds = load(args.folders)
    itsd_rows, by_round = itsd(rounds)
    rows = win_rates(matches, rounds) + itsd_rows + agent_stats(rounds)
    tests = chi2_tests(rounds)
    write_outputs(args.out, rows, by_round, tests)
    for (s, mu), t in tests.items():
        print(f"χ² {s} {mu}: A {t['A']} B {t['B']} berabere {t['ties']} -> χ²={t['chi2']:.2f} "
              f"p={fmt_p(t['p'])} {'*' if t['significant'] else ' '} makale: "
              f"{'*' if t['paper_significant'] else '-'}")
    exceptions = lower_mean_exceptions(rounds)
    print(f"Düşük ortalama kazanır kontrolü: {len(rounds)} tur, {len(exceptions)} istisna")
    for e in exceptions:
        print("  İSTİSNA:", e)
    figures = plot_figures(args.figures, rows, by_round, rounds)
    print(f"{len(matches)} maç, {len(rounds)} tur okundu -> {args.out}, {len(figures)} grafik -> {args.figures}")
    for r in rows:
        print(f"{r['scenario']} {r['matchup']} {r['metric']:<20} {r['who']:<14} "
              f"{r['ours']:>8}  makale: {r['paper']!s:<7} n={r['n_seeds']}")


if __name__ == "__main__":
    main()
