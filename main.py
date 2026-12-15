"""Model bağlantısı için kısa duman testi (deney betiği Aşama 8'de gelecek)."""

import random

from src.collabpersona.ollama_client import call_with_retry
from src.collabpersona.response_validator import extract_bid


def main() -> None:
    text, bid = call_with_retry(
        system="You are playing Guess 0.8 of the Average.",
        user="Choose an integer between 1 and 100. Explain in one sentence, "
        "then end with: My final bid is X.",
        rng=random.Random(42),
        parse=extract_bid,
        log=lambda r: print(f"deneme {r['attempt']}: {r['duration_s']} sn, hata={r['error']}"),
    )
    print(text)
    print(f"Ayıklanan teklif: {bid}")


if __name__ == "__main__":
    main()
