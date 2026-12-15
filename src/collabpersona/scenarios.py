"""Bir maçı senaryoya göre oynatır (Bölüm 3.2, Denklem 1-4).

S1: her ajan tek adımda nihai teklifini verir; tur içinde iletişim yok.
"""

import random

from .config import TEAMS
from .game_engine import Match
from .memory import build_system_prompt, single_bid_request
from .ollama_client import LLMCallError, call_with_retry, chat
from .response_validator import extract_bid
from .run_logger import RunLogger

SLOTS = ("A1", "A2", "B1", "B2")


def run_match(team_a: str, team_b: str, scenario: str, seed: int,
              logger: RunLogger, chat_fn=chat) -> dict:
    """Tek bir maçı oynatır, her şeyi kaydeder ve maç özetini döndürür.

    Bir çağrı bütün denemelerde başarısız olursa maç "failed" olarak
    kaydedilir ve hata yukarı iletilir (sessiz varsayılan yok).
    """
    players = {"A1": TEAMS[team_a][0], "A2": TEAMS[team_a][1],
               "B1": TEAMS[team_b][0], "B2": TEAMS[team_b][1]}
    base = {"match_id": f"{scenario}_{team_a}v{team_b}_seed{seed}",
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
