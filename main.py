"""CollabPersona uygulamasının giriş noktası."""

from src.collabpersona.ollama_client import (
    DEFAULT_MODEL,
    OllamaConnectionError,
    OllamaModelError,
    request_number,
)
from src.collabpersona.response_validator import InvalidNumberError


def main() -> None:
    """Modelden sayı ister ve sonucu kullanıcıya gösterir."""
    try:
        number = request_number(DEFAULT_MODEL)
        print(f"Modelin ürettiği geçerli sayı: {number}")
    except InvalidNumberError as error:
        print(f"Geçersiz model yanıtı: {error}")
    except OllamaModelError as error:
        print(f"Model hatası: {error}")
    except OllamaConnectionError as error:
        print(f"Ollama bağlantı hatası: {error}")


if __name__ == "__main__":
    main()

