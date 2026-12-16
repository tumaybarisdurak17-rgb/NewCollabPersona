"""Bir maçı senaryoya göre oynatır (Bölüm 3.2, Denklem 1-4).

S1: her ajan tek adımda nihai teklifini verir; tur içinde iletişim yok.
S2: (1) her ajan ilk teklifini verir, (2) takım arkadaşı bu teklife tek bir
yorum yazar, (3) ajan yorumu görüp nihai teklifini verir. Ajan yalnızca kendi
teklifine gelen yorumu görür; karşılıklı tartışma yoktur.
"""

import random

from .config import TEAMS
from .game_engine import Match
from .memory import (
    build_system_prompt,
    feedback_request,
    final_bid_request,
    initial_bid_request,
    single_bid_request,
    teammate_of,
)
from .ollama_client import LLMCallError, call_with_retry, chat
from .response_validator import extract_bid
from .run_logger import RunLogger

SLOTS = ("A1", "A2", "B1", "B2")


def _non_empty(text: str) -> str:
    """Yorum çağrısının çözücüsü: boş yanıt geçersizdir."""
    if not text.strip():
        raise ValueError("Boş yorum.")
    return text.strip()


def run_match(team_a: str, team_b: str, scenario: str, seed: int,
              logger: RunLogger, chat_fn=chat, attempt: str | None = None) -> dict:
    """Tek bir maçı oynatır, her şeyi kaydeder ve maç özetini döndürür.

    Bir çağrı bütün denemelerde başarısız olursa maç "failed" olarak
    kaydedilir ve hata yukarı iletilir (sessiz varsayılan yok).
    `attempt` (kayıtlarda match_attempt), aynı maçın tekrar oynatılan denemelerini birbirinden ayırır;
    analiz yalnızca status=ok olan denemenin turlarını kullanır.
    """
    players = {"A1": TEAMS[team_a][0], "A2": TEAMS[team_a][1],
               "B1": TEAMS[team_b][0], "B2": TEAMS[team_b][1]}
    base = {"match_id": f"{scenario}_{team_a}v{team_b}_seed{seed}", "match_attempt": attempt,
            "scenario": scenario, "seed": seed, "teams": {"A": team_a, "B": team_b}}
    rng = random.Random(seed)  # bütün çağrı seed'leri buradan, sırayla
    match = Match()
    history: list[dict] = []

    def ask(slot: str, phase: str, user: str, parse):
        system = build_system_prompt(slot, players, history, match.hp, scenario)

        def log(record: dict) -> None:
            logger.write("calls", {**base, "round": len(history) + 1, "slot": slot,
                                   "agent": players[slot], "phase": phase, **record})

        return call_with_retry(system, user, rng, parse, log, chat_fn)

    try:
        while not match.is_over:
            initial = feedback = None
            if scenario == "S1":
                final = {s: ask(s, "final", single_bid_request(players[s]), extract_bid)[1]
                         for s in SLOTS}
            elif scenario == "S2":
                proposal, initial = {}, {}
                for s in SLOTS:  # adım 1: ilk teklif
                    proposal[s], initial[s] = ask(
                        s, "initial", initial_bid_request(players[s]), extract_bid)
                feedback = {}  # feedback[s] = s'nin aldığı yorum
                for s in SLOTS:  # adım 2: yorumu takım arkadaşı yazar
                    feedback[s] = ask(teammate_of(s), "feedback",
                                      feedback_request(players[s], proposal[s]),
                                      _non_empty)[1]
                final = {}
                for s in SLOTS:  # adım 3: nihai teklif
                    final[s] = ask(s, "final", final_bid_request(
                        initial[s], players[teammate_of(s)], feedback[s]), extract_bid)[1]
            else:
                raise ValueError(f"Bilinmeyen senaryo: {scenario}")

            result = match.play_round({"A": [final["A1"], final["A2"]],
                                       "B": [final["B1"], final["B2"]]})
            record = {"round": result.round_no, "final": final, "initial": initial,
                      "feedback": feedback, "target": result.target,
                      "averages": result.averages, "winner": result.winner,
                      "hp": result.hp}
            history.append(record)
            logger.write("rounds", {**base, "players": players, **record})
    except LLMCallError as error:
        logger.write("matches", {**base, "players": players, "status": "failed",
                                 "error": str(error), "rounds_played": len(history)})
        raise

    winner = match.winner()
    summary = {**base, "players": players, "status": "ok",
               "rounds_won": match.rounds_won(), "hp": match.hp,
               "winner_side": winner,
               "winner_team": base["teams"][winner] if winner else None}
    logger.write("matches", summary)
    return summary
