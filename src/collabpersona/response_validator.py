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


# Şekil 1'deki kalıplar: "I propose the number 45", "My final bid is 48".
# "**45**" veya "is: 45" gibi küçük biçim farkları da kabul edilir.
BID_PATTERN = re.compile(r"(?:propose the number|final bid is)[\s:*]*(\d+)", re.I)


def extract_bid(response_text: str) -> int:
    """Gerekçeli yanıttan nihai teklifi ayıklar (kalıbın son geçtiği yer).

    Kalıp yoksa veya sayı 1-100 dışındaysa hata verir; tahmin yapılmaz.
    """
    matches = BID_PATTERN.findall(response_text)
    if not matches:
        raise InvalidNumberError("Yanıtta teklif kalıbı bulunamadı.")
    bid = int(matches[-1])
    if not 1 <= bid <= 100:
        raise InvalidNumberError(f"Teklif 1-100 dışında: {bid}")
    return bid

