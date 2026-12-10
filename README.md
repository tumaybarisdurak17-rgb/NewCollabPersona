# CollabPersona — Yeniden Uygulama (ISUBU Seminer I)

**Kaynak makale:** O. A. Tamer, A. Gümüş, "CollabPersona: A Framework for Collaborative Decision Analysis in Persona Driven LLM-Based Multi-Agent Systems", IEEE MLSP 2025. DOI: [10.1109/MLSP62443.2025.11204223](https://doi.org/10.1109/MLSP62443.2025.11204223)

**Amaç:** Persona tabanlı LLM ajan takımlarının "Guess 0.8 of the Average" oyununda tek başına düşünme (S1) ve tek seferlik takım içi geri bildirim (S2) koşullarındaki davranışını makaledeki yöntemle yeniden uygulamak ve gerçek deney sonuçlarını makaleyle karşılaştırmak.

**Mevcut durum (10.12.2026):** Ollama bağlantısı, yanıt doğrulama ve oyun motorunun hedef/en yakın takım hesabı hazır (6/6 test geçiyor). HP kuralları, personalar, S1/S2 ve deneyler geliştiriliyor; henüz deney sonucu yok.

**Model farkı:** Makale Qwen2.5-32B kullanıyor; bu çalışma yerel `qwen3.5:4b-q4_K_M` ile geliştiriliyor. Bu nedenle birebir tekrar değil, farklı modelle yeniden uygulamadır.

---

## DEV-001 prototipi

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

