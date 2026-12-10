"""Model yanıtlarının beklenen sayı biçiminde olup olmadığını doğrular."""

import re


class InvalidNumberError(ValueError):
    """Model yanıtı 1-100 arasında tek bir tam sayı değilse kullanılır."""


def validate_number(response_text: str) -> int:
    """Yanıtı 1-100 arasındaki tek bir tam sayıya dönüştürür.

    Yalnızca boşluklar göz ardı edilir. Örneğin ``"42"`` kabul edilirken
    ``"Cevap: 42"`` ve ``"42.0"`` reddedilir.
    """
    normalized_response = response_text.strip()
    if not re.fullmatch(r"(?:[1-9]|[1-9][0-9]|100)", normalized_response):
        raise InvalidNumberError(
            "Yanıt, 1 ile 100 arasında tek bir tam sayı olmalıdır."
        )
    return int(normalized_response)

