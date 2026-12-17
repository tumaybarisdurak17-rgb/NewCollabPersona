"""Ollama ile konuşan katman: tek çağrı ve yeniden denemeli çağrı."""

import random
import time
from typing import Any, Callable

import ollama

from .config import MAX_RETRIES, MODEL, NUM_CTX, NUM_PREDICT, TIMEOUT_S


class LLMCallError(RuntimeError):
    """Bütün denemeler başarısız olduğunda verilir (sessiz varsayılan yok)."""


def chat(system: str, user: str, seed: int) -> tuple[str, dict]:
    """Modele tek istek gönderir; (yanıt metni, token bilgisi) döndürür.

    Token bilgisi: prompt_eval_count (prompt token), eval_count (yanıt token),
    done_reason ("stop" normal bitiş, "length" num_predict sınırında kesilme).
    """
    client = ollama.Client(timeout=TIMEOUT_S)
    response = client.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        think=False,  # düşünme modu kapalı
        options={"seed": seed, "num_ctx": NUM_CTX, "num_predict": NUM_PREDICT},
    )
    info = {"prompt_eval_count": response.prompt_eval_count,
            "eval_count": response.eval_count,
            "done_reason": response.done_reason}
    return response.message.content, info


def call_with_retry(
    system: str,
    user: str,
    rng: random.Random,
    parse: Callable[[str], Any],
    log: Callable[[dict], None] = lambda record: None,
    chat_fn: Callable[[str, str, int], tuple[str, dict]] = chat,
) -> tuple[str, Any]:
    """Modeli çağırır, yanıtı `parse` ile çözer; olmazsa yeniden dener.

    Her deneme için `rng`'den yeni bir seed çekilir (aynı seed + aynı prompt
    aynı yanıtı verirdi). Kesik yanıt (done_reason=length, K13) geçersiz sayılır;
    metni kayda geçer ve yeniden denenir. Her deneme `log` ile kaydedilir. 1 + MAX_RETRIES
    deneme de başarısızsa LLMCallError verilir.
    """
    last_error = ""
    for attempt in range(MAX_RETRIES + 1):
        seed = rng.randrange(2**31)
        record = {"attempt": attempt, "call_seed": seed,
                  "prompt": {"system": system, "user": user}}
        start = time.perf_counter()
        try:
            text, info = chat_fn(system, user, seed)
        except Exception as error:  # zaman aşımı, bağlantı, model hatası
            last_error = f"{type(error).__name__}: {error}"
            log({**record, "raw_response": None, "number": None, "error": last_error,
                 "duration_s": round(time.perf_counter() - start, 3)})
            continue
        duration = round(time.perf_counter() - start, 3)
        record.update(info)
        if info.get("done_reason") == "length":
            last_error = "TruncatedResponse: done_reason=length"
            log({**record, "raw_response": text, "number": None, "error": last_error,
                 "duration_s": duration})
            continue
        try:
            value = parse(text)
        except ValueError as error:
            last_error = f"{type(error).__name__}: {error}"
            log({**record, "raw_response": text, "number": None, "error": last_error,
                 "duration_s": duration})
            continue
        number = value if isinstance(value, int) else None  # yorum çağrısında sayı yok
        log({**record, "raw_response": text, "number": number, "error": None,
             "duration_s": duration})
        return text, value
    raise LLMCallError(f"{MAX_RETRIES + 1} deneme başarısız. Son hata: {last_error}")
