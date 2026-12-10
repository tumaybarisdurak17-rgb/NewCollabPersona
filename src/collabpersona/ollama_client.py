"""Ollama sunucusuyla iletişim kuran işlevler."""

from typing import Any

import ollama

from .response_validator import validate_number

DEFAULT_MODEL = "qwen3.5:4b-q4_K_M"


class OllamaConnectionError(RuntimeError):
    """Ollama sunucusuna erişilemediğinde kullanılır."""


class OllamaModelError(RuntimeError):
    """İstenen model bulunamadığında veya model yanıt veremediğinde kullanılır."""


def _extract_content(response: Any) -> str:
    """Ollama yanıtındaki mesaj içeriğini alır."""
    if hasattr(response, "message"):
        return response.message.content
    return response["message"]["content"]


def request_number(model: str = DEFAULT_MODEL) -> int:
    """Ollama'dan 1-100 arasında bir sayı ister ve doğrulanmış olarak döndürür."""
    prompt = "1 ile 100 arasında yalnızca bir tam sayı yanıtla. Açıklama yazma."
    try:
        response = ollama.chat(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            think=False,
        )
    except ollama.ResponseError as error:
        if getattr(error, "status_code", None) == 404:
            raise OllamaModelError(
                f"'{model}' modeli bulunamadı. Ollama'da model adını kontrol edin."
            ) from error
        raise OllamaModelError(f"Ollama model hatası: {error}") from error
    except Exception as error:
        raise OllamaConnectionError(
            "Ollama sunucusuna bağlanılamadı. Ollama'nın çalıştığını kontrol edin."
        ) from error

    return validate_number(_extract_content(response))

