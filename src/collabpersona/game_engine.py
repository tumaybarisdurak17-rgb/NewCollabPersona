"""Guess 0.8 of the Average oyununun tur hesaplamaları.

Yalnızca makaleden bağımsız, kesin olan matematik burada.
HP kuralları ve beraberlik çözümü kaynak makale doğrulanınca eklenecek.
"""

from statistics import mean

TARGET_FACTOR = 0.8


def compute_target(bids: list[int], factor: float = TARGET_FACTOR) -> float:
    """Tüm nihai tekliflerin ortalamasının `factor` katını döndürür."""
    if not bids:
        raise ValueError("En az bir teklif gerekir.")
    return mean(bids) * factor


def team_averages(team_bids: dict[str, list[int]]) -> dict[str, float]:
    """Her takımın teklif ortalamasını döndürür."""
    return {team: mean(bids) for team, bids in team_bids.items()}


def closest_teams(team_bids: dict[str, list[int]]) -> tuple[float, list[str]]:
    """Hedefi ve hedefe en yakın takım(lar)ı döndürür.

    Beraberlikte birden fazla takım döner; nasıl çözüleceği makaleye bağlı.
    """
    all_bids = [bid for bids in team_bids.values() for bid in bids]
    target = compute_target(all_bids)
    distances = {
        team: abs(avg - target) for team, avg in team_averages(team_bids).items()
    }
    best = min(distances.values())
    return target, [team for team, d in distances.items() if d == best]
