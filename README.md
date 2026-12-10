# CollabPersona — DEV-001

Bu ilk teslimat, Python ile yerel Ollama sunucusundaki Qwen modelinden tek bir
tam sayı istemeyi ve yanıtı doğrulamayı amaçlar.

## Kurulum

Python 3.10.11 ve Ollama'nın çalışır durumda olması gerekir. Proje bağımlılığını
kurmak için:

```powershell
python -m pip install -r requirements.txt
```

Ollama'da `qwen3.5:4b-q4_K_M` modelinin bulunduğundan emin olun.

## Çalıştırma

```powershell
python main.py
```

Başarılı durumda uygulama, modelden gelen 1-100 arasındaki sayıyı gösterir.
Bağlantı, model veya biçim hatalarında Türkçe ve anlaşılır bir hata mesajı
gösterilir.

## Dosyaların görevleri

- `main.py`: Uygulamanın giriş noktasıdır; iş kurallarını içermez, hataları
  kullanıcıya aktarır.
- `src/collabpersona/ollama_client.py`: `ollama.chat` çağrısını yapar,
  `think=False` seçeneğini kullanır ve Ollama hatalarını anlamlı türlere ayırır.
- `src/collabpersona/response_validator.py`: Model yanıtının yalnızca 1-100
  arasında tek bir tam sayı olup olmadığını düzenli ifade ile kontrol eder.
- `tests/test_response_validator.py`: Python'ın yerleşik `unittest` modülü ile
  geçerli ve geçersiz yanıtları sınar.
- `docs/WORKLOG.md`: Yapılan işlemleri, komutları ve gerçek test sonuçlarını
  kaydeder.
- `requirements.txt`: Projenin doğrudan Python bağımlılığını listeler.
- `.gitignore`: Önbellek, sanal ortam ve sonuç dosyaları gibi izlenmemesi gereken
  dosyaları dışarıda bırakır.

## Önemli Python kararları

- Fonksiyonlar `snake_case`, sabit `DEFAULT_MODEL` ise `UPPER_SNAKE_CASE` ile
  adlandırılmıştır.
- `request_number` yalnızca model iletişiminden sorumludur; doğrulama işi
  `validate_number` işlevine ayrılmıştır. Bu, Single Responsibility Principle
  ile uyumludur.
- `think=False`, modelin düşünme çıktısını kapatıp kısa yanıt alınmasını sağlar.
- `re.fullmatch` sayesinde `42` kabul edilir; `Cevap: 42`, `42.0`, `0` ve `101`
  reddedilir. Böylece uygulama gerçekten tek ve geçerli bir tam sayı kullandığını
  garanti eder.
- Type hints ve docstring'ler, işlevlerin beklediği ve döndürdüğü değerleri
  öğrenmeyi kolaylaştırır.

