"""Ajanın bağlamını düz metin olarak kurar (Bölüm 3.1, 3.3).

Sistem promptu = S (kurallar) + P_i (kendi persona) + T_i (takım arkadaşı
personası) + H (önceki turlar). Kullanıcı mesajı yalnızca o anki aşamanın
talimatıdır (Şekil 1).

Oyuncular "A1", "A2", "B1", "B2" gibi yuvalarla anılır: harf takım, rakam
ajan. Geçmiş (history) her tur için bir sözlüktür:
    {"round", "final": {yuva: teklif}, "initial": {yuva: teklif} | None,
     "feedback": {yuva: aldığı yorum} | None, "target", "averages": {taraf: ort},
     "winner": taraf | None, "hp": {taraf: tur sonu HP}}
"""

from .config import HP_WARNING_THRESHOLD, NUM_ROUNDS, PERSONAS, STARTING_HP

RULES = f"""You are playing a team-based, multi-round version of the game "Guess 0.8 of the Average" (G0.8A).
- There are two teams (Team A and Team B) with two players each.
- In every round, each player submits an integer between 1 and 100.
- The target is 0.8 times the average of all four final bids.
- The team whose average final bid is closest to the target wins the round. Both players of the losing team lose 1 health point (HP). If both teams are equally close, nobody loses HP.
- Every player starts with {STARTING_HP} HP. The match lasts {NUM_ROUNDS} rounds. The team that wins more rounds wins the match.
- Teammates always share the same HP, so you win or lose together with your teammate."""

SCENARIO_RULES = {
    "S1": "In this match you reason alone: you do not communicate with your "
    "teammate during a round. You submit your final bid in a single step.",
    "S2": "Each round has three steps: (1) you propose an initial number, "
    "(2) your teammate gives you one short piece of feedback on your proposal, "
    "(3) you submit your final bid. Only final bids count.",
}


def teammate_of(slot: str) -> str:
    return slot[0] + ("2" if slot[1] == "1" else "1")


def persona_text(name: str) -> str:
    p = PERSONAS[name]
    return (
        f"Name: {name}\nOccupation: {p['occupation']}\n"
        f"Personality: {p['personality']}\nBackground: {p['background']}"
    )


def _label(slot: str, me: str, players: dict[str, str]) -> str:
    if slot == me:
        return f"{players[slot]} (you)"
    if slot == teammate_of(me):
        return f"{players[slot]} (your teammate)"
    return players[slot]


def history_text(me: str, players: dict[str, str], history: list[dict]) -> str:
    """H: önceki turların özeti (kendi teklifleri, tüm teklifler, hedef,
    sapmalar, kazanan, HP ve S2'de bu ajana gelen yorumlar)."""
    if not history:
        return "No rounds have been played yet."
    my_side = me[0]
    lines = []
    for r in history:
        lines.append(f"Round {r['round']}:")
        if r.get("initial"):
            lines.append(
                f"  Your initial bid: {r['initial'][me]}, your final bid: {r['final'][me]}"
            )
        else:
            lines.append(f"  Your bid: {r['final'][me]}")
        for side in ("A", "B"):
            bids = ", ".join(
                f"{_label(s, me, players)}: {b}"
                for s, b in r["final"].items() if s[0] == side
            )
            lines.append(f"  Team {side} final bids: {bids} (average {r['averages'][side]:.2f})")
        lines.append(f"  Target: {r['target']:.2f}")
        devs = ", ".join(
            f"{_label(s, me, players)}: {abs(b - r['target']):.2f}"
            for s, b in r["final"].items()
        )
        lines.append(f"  Deviation from target: {devs}")
        lines.append(
            "  Team average deviation: "
            + ", ".join(
                f"Team {side}: {abs(r['averages'][side] - r['target']):.2f}"
                for side in ("A", "B")
            )
        )
        if r["winner"] is None:
            lines.append("  Result: tie, nobody lost HP.")
        elif r["winner"] == my_side:
            lines.append("  Result: your team won the round. The other team lost 1 HP.")
        else:
            lines.append("  Result: your team lost the round. You and your teammate lost 1 HP.")
        lines.append(f"  HP after round: Team A {r['hp']['A']}, Team B {r['hp']['B']}")
        if r.get("feedback"):
            lines.append(f"  Feedback you received from your teammate: \"{r['feedback'][me]}\"")
    return "\n".join(lines)


def build_system_prompt(
    me: str, players: dict[str, str], history: list[dict], hp: dict[str, int], scenario: str
) -> str:
    my_side = me[0]
    other = "B" if my_side == "A" else "A"
    opponents = " and ".join(players[s] for s in players if s[0] == other)
    mate = players[teammate_of(me)]
    status = (
        f"Current round: {len(history) + 1} of {NUM_ROUNDS}. "
        f"Your HP: {hp[my_side]}. Opponent HP: {hp[other]}."
    )
    if hp[my_side] <= HP_WARNING_THRESHOLD:  # K5
        status += (
            f"\nWARNING: Your HP is critically low ({hp[my_side]}). "
            "Your team cannot afford many more lost rounds."
        )
    return "\n\n".join([
        "GAME RULES\n" + RULES + "\n" + SCENARIO_RULES[scenario],
        "YOUR PERSONA\n" + persona_text(players[me]),
        "YOUR TEAMMATE\n" + persona_text(mate),
        f"You are on Team {my_side} with {mate}. The opposing Team {other} is {opponents}.",
        "GAME HISTORY\n" + history_text(me, players, history),
        "CURRENT STATUS\n" + status,
    ])


# --- Aşama talimatları (kullanıcı mesajı) ---

def _ask(name: str) -> str:  # Şekil 1
    return (
        f"Ok! {name}. Please choose an integer between 1 and 100 for this round "
        "while reflecting your unique personality."
    )


def single_bid_request(name: str) -> str:
    """S1: tek adımda nihai teklif."""
    return _ask(name) + " Explain your reasoning briefly, then end with: My final bid is X."


def initial_bid_request(name: str) -> str:
    """S2 adım 1: ilk teklif."""
    return _ask(name) + " Explain your reasoning briefly, then end with: I propose the number X."


def feedback_request(mate_name: str, proposal: str) -> str:
    """S2 adım 2: takım arkadaşının teklifine yorum."""
    return (
        f"Your teammate {mate_name} made this proposal for the current round:\n"
        f"\"{proposal}\"\n"
        "Give your teammate brief feedback on this proposal (at most 3 sentences), "
        "reflecting your personality. Do not submit a bid yourself."
    )


def final_bid_request(initial_bid: int, mate_name: str, feedback: str) -> str:
    """S2 adım 3: yorumdan sonra nihai teklif."""
    return (
        f"Your initial proposal for this round was {initial_bid}.\n"
        f"Feedback from your teammate {mate_name}: \"{feedback}\"\n"
        "Considering this feedback and the game history, submit your final bid. "
        "Explain your reasoning briefly, then end with: My final bid is X."
    )
