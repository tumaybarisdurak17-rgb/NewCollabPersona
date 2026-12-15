"""Guess 0.8 of the Average oyununun tur ve maç kuralları (Bölüm 4.1).

Takımlar "A" ve "B" taraflarıyla anılır; böylece T1 vs T1 gibi aynı takımın
kendisiyle oynadığı maçlar da karışmaz. İki takım arkadaşı HP'yi hep birlikte
kaybettiği için HP taraf başına tutulur; her ajanın HP'si tarafının HP'sidir.
"""

from dataclasses import dataclass
from statistics import mean

from .config import NUM_ROUNDS, STARTING_HP, TARGET_FACTOR


def compute_target(bids: list[int], factor: float = TARGET_FACTOR) -> float:
    """Tüm nihai tekliflerin ortalamasının `factor` katını döndürür."""
    if not bids:
        raise ValueError("En az bir teklif gerekir.")
    return mean(bids) * factor


def team_averages(team_bids: dict[str, list[int]]) -> dict[str, float]:
    """Her takımın teklif ortalamasını döndürür."""
    return {team: mean(bids) for team, bids in team_bids.items()}


def closest_teams(team_bids: dict[str, list[int]]) -> tuple[float, list[str]]:
    """Hedefi ve hedefe en yakın takım(lar)ı döndürür; beraberlikte hepsi döner."""
    all_bids = [bid for bids in team_bids.values() for bid in bids]
    target = compute_target(all_bids)
    distances = {
        team: abs(avg - target) for team, avg in team_averages(team_bids).items()
    }
    best = min(distances.values())
    return target, [team for team, d in distances.items() if d == best]


@dataclass
class RoundResult:
    round_no: int
    bids: dict[str, list[int]]
    target: float
    averages: dict[str, float]
    winner: str | None  # None = berabere (K2)
    hp: dict[str, int]  # tur sonundaki HP


class Match:
    """İki takımlı, 10 turluk bir maçın durumunu tutar."""

    def __init__(
        self,
        sides: tuple[str, str] = ("A", "B"),
        starting_hp: int = STARTING_HP,
        num_rounds: int = NUM_ROUNDS,
    ) -> None:
        self.sides = sides
        self.num_rounds = num_rounds
        self.hp = {side: starting_hp for side in sides}
        self.rounds: list[RoundResult] = []

    @property
    def is_over(self) -> bool:
        return len(self.rounds) >= self.num_rounds

    def play_round(self, team_bids: dict[str, list[int]]) -> RoundResult:
        """Bir turu hesaplar; kaybeden takımın iki ajanı 1 HP kaybeder."""
        if self.is_over:
            raise RuntimeError("Maç bitti; yeni tur oynanamaz.")
        if set(team_bids) != set(self.sides):
            raise ValueError(f"Teklifler şu taraflar için olmalı: {self.sides}")

        target, closest = closest_teams(team_bids)
        winner = closest[0] if len(closest) == 1 else None
        if winner is not None:  # K2: beraberlikte kimse HP kaybetmez
            for side in self.sides:
                if side != winner:
                    self.hp[side] -= 1

        result = RoundResult(
            round_no=len(self.rounds) + 1,
            bids={side: list(b) for side, b in team_bids.items()},
            target=target,
            averages=team_averages(team_bids),
            winner=winner,
            hp=dict(self.hp),
        )
        self.rounds.append(result)
        return result

    def rounds_won(self) -> dict[str, int]:
        return {
            side: sum(r.winner == side for r in self.rounds) for side in self.sides
        }

    def winner(self) -> str | None:
        """K9: maçı daha çok tur kazanan takım kazanır; eşitse None (berabere)."""
        wins = self.rounds_won()
        best = max(wins.values())
        leaders = [side for side, w in wins.items() if w == best]
        return leaders[0] if len(leaders) == 1 else None
