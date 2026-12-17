# CollabPersona — Çalışma Günlüğü

Bu çalışmada, Tamer ve Gümüş'ün (IEEE MLSP 2025) persona tabanlı yapay zekâ ajan takımları üzerine yaptığı CollabPersona çalışması yeniden uygulanıyor. Amaç, makaledeki deneyleri yerel bir dil modeliyle tekrar ederek sonuçları makaleyle karşılaştırmak.

| Tarih | WBS | Yapılan iş | Sonuç / kanıt |
|---|---|---|---|
| 12.11.2026 | DEV-001 (ilk deneme) | Yerel dil modelinden 1–100 arası sayı alan ilk küçük program yazıldı | O gün Python ortamındaki bir sorun nedeniyle çalıştırılıp doğrulanamadı |
| 03.12.2026 | 1.1 AUD-001 | Proje dosyaları ve bilgisayar ortamı incelendi | 2/2 test geçti; model geçerli bir sayı döndürdü; eksikler listelendi |
| 03.12.2026 | 1.2.1 GIT-001 | Sürüm kontrolü durumu incelendi | Proje henüz Git ile takip edilmiyordu |
| 10.12.2026 | 1.2.2–1.2.4 GIT-001 | Git deposu oluşturuldu, ilk kayıt yapıldı | Commit `bd0de63` |
| 10.12.2026 | 3.1 ENG-001 (kısmen) | Oyunun hedef hesabı (0,8 × ortalama) ve kazanan takımın belirlenmesi yazıldı | 6/6 test geçti; commit `79f6fef` |
| 10.12.2026 | 2.1.1 RES-001 | Makale incelendi; oyun kuralları, senaryolar ve metrikler çıkarıldı | Makalenin açık bıraktığı 8 nokta listelendi |
| 10.12.2026 | 1.2.5 GIT-001 | GitHub deposu kuruldu, README'ye proje özeti eklendi | 6/6 test geçti; commit `f8ab5b0` |
| 10.12.2026 | 2.1.2–2.1.3 RES-001 | Belirsiz noktalar için verilen 8 karar (K1–K8) kayda geçirildi | `docs/PROTOCOL.md` |

## Sıradaki adımlar

1. **2.2 DATA-001:** Altı personanın ve üç takımın tanımlanması, deney ayarlarının tek yerde toplanması.
2. **3 ENG-001:** Oyun motorunun tamamlanması (HP kaybı, beraberlik ve maç sonucu) ve yapay zekâ olmadan sahte tekliflerle tam bir maçın test edilmesi.
3. **4 LLM-001 / MEM-001 / LOG-001:** Modelle güvenilir bağlantı, ajan prompt'larının kurulması, her model yanıtının kaydedilmesi.
4. **5 S1-001 ve 8.1 PILOT:** Tek başına düşünen ajanlarla ilk gerçek maç.

---

## Ek: Ayrıntılı teknik kayıtlar

Aşağıdaki kayıtlar ilk yazıldıkları biçimde korunmuştur; yalnızca başlık düzeyleri değiştirildi.


### 2026-11-12 — DEV-001 başlangıcı

#### Yapılan işlemler

- Mevcut proje klasörü incelendi; başlangıçta uygulama dosyası bulunmadı.
- `src`, `tests`, `docs` ve `results` klasörleri oluşturuldu.
- Ollama iletişimi, yanıt doğrulama ve otomatik test için modüler dosyalar eklendi.
- Python 3.10.11 ortamında `ollama` paketinin eksik olduğu görüldü ve kuruldu.

#### Kullanılan model

- `qwen3.5:4b-q4_K_M`
- Ollama çağrısında `think=False` kullanıldı.

#### Çalıştırılan komutlar

- `%LOCALAPPDATA%/Programs/Python/Python310/python.exe -m unittest discover -s tests -v` — PowerShell bu yolu çalıştırılabilir olarak bulamadı.
- `py -3.10 -m unittest discover -s tests -v` — Python Launcher, kurulu Python 3.10 bulamadı.
- VS Code test çalıştırıcısı ile `tests/test_response_validator.py` — test keşfedilmedi; sonuç doğrulanmadı.
- `.venv\Scripts\python.exe -m unittest discover -s tests -v` — sanal ortamın bağlı olduğu temel Python yolu bulunamadı.
- `.venv\Scripts\python.exe main.py` — çalıştırılamadı; aynı sanal ortam yorumlayıcısı sorunu nedeniyle.
- Kullanıcının istediği `.venv\Scripts\python.exe main.py` komutu — `No Python at '"%LOCALAPPDATA%\\Programs\\Python\\Python310\\python.exe"'` hatasıyla sonlandı.

#### Gerçek test sonuçları

Otomatik testler başarılı olarak doğrulanamadı. Proje sanal ortamı mevcut olsa da
bağlı olduğu `%LOCALAPPDATA%\Programs\Python\Python310\python.exe`
dosyası bu çalışma oturumunda bulunamadı. VS Code test keşfi de test öğesi
bulamadı. Bu nedenle testler veya model bağlantısı başarılı olarak raporlanmamalıdır.

### 2026-12-03 — AUD-001 (WBS 1.1) Mevcut proje envanteri

| Alan | Değer |
|---|---|
| Görev kimliği / WBS | AUD-001 / 1.1 |
| Tarih ve saat | 2026-12-03; denetim komutları ≈11:15, kabul sonrası kayıt ≈12:43 |
| İşlemi yapan | Claude Code. Plan ve denetim komutları: Claude Opus 5.5. Son bütünlük kontrolü, raporlar ve bu kayıt: Claude Sonnet 5.5 |
| Onay | Gate A: denetim planı onaylandı. Gate B: proje sahibi sonuçları kabul etti ve bu kaydı onayladı |
| Sonuç | ✅ COMPLETED |

#### Yapılan işlemler

- Salt okunur denetim: dosya envanteri, Claude Code ve VS Code ayarları, kaynak kod incelemesi, ortam komutları, kod ve biçim denetimi, birim testleri ve uygulamanın bir kez çalıştırılması.
- Kod düzeltmesi yapılmadı, paket kurulmadı, ücretli servis kullanılmadı.

#### Çalıştırılan komutlar

- `.venv\Scripts\python.exe --version` ve `.venv\Scripts\python.exe -m pip list --disable-pip-version-check`
- `.venv\Scripts\python.exe -m ruff --version` ve `ruff --version` — ikisinde de Ruff bulunamadı.
- `code --list-extensions --show-versions`, `git --version`
- `ollama --version`, `ollama list`, `ollama show qwen3.5:4b-q4_K_M`, `Invoke-RestMethod http://localhost:11434/api/tags`, `ollama ps`
- `nvidia-smi`, `Get-CimInstance` (işlemci ve bellek), `Get-StartApps` (Claude Desktop)
- `OLLAMA_HOST` ve dosya tarihleri kontrolü; kurulu `ollama` kütüphanesinin kaynak kodunda arama
- Test ve doğrulama komutları aşağıdaki tabloda.

#### Doğrulanan ortam (notebook)

- Windows 11 Pro 10.0.26200 (oturum bilgisi); Python 3.10.11, `.venv` (`uv` 0.12.20); Git 2.56.0
- Ollama 0.40.19; Python `ollama` paketi 0.6.3; `pytest` ve `ruff` sanal ortamda yok
- Model: `qwen3.5:4b-q4_K_M`, 4.2B parametre, Q4_K_M
- Model digest: `d8b0f5e9760cd1682034f292d7ef72ec46f432149be0df7574bf2d6e92e38c04`
- Model varsayılanları: temperature 1, top_k 20, top_p 0.95, presence_penalty 1.5; thinking açık
- VS Code (eklentiler listelendi, VS Code sürümü sorgulanmadı): Claude Code 2.1.335, Codex (`openai.chatgpt`) 26.1123.101703, Python 2026.10.0, Pylance 2026.4.1, Ruff 2026.98.0 (içinde `ruff` 0.17.6)
- Claude Desktop kurulu
- Intel i7-13700HX (16 çekirdek), yaklaşık 32 GB RAM, NVIDIA RTX 5060 Laptop 8 GB, sürücü 610.62
- Doğrulanamayan: Codex işlev testi; Claude Max 5× üyeliği (proje sahibinin beyanı); ev bilgisayarı; modelin GPU kullanımı ve bağlam penceresi

#### Test kayıtları

| Test ID | Tür | Komut | Beklenen | Gerçekleşen | Durum |
|---|---|---|---|---|---|
| AUD-001-T01 | Birim testi | `.venv\Scripts\python.exe -B -m unittest discover -v` | Testler geçer | 2 test, OK | PASS |
| AUD-001-T02 | Hızlı çalışma testi | `.venv\Scripts\python.exe -B main.py` | 1–100 arası sayı | Geçerli sayı: 50 (tek deneme; bilimsel veri değildir) | PASS |
| AUD-001-T03 | Statik analiz | `ruff check --no-cache .` (eklenti içindeki `ruff.exe`) | Bulgu yok | 1 bulgu: SIM117, `tests/test_response_validator.py:22` | FAIL |
| AUD-001-T04 | Biçim denetimi | `ruff format --check --diff --no-cache .` (eklenti içindeki `ruff.exe`) | Fark yok | 7 dosyanın sonunda fazladan boş satır | FAIL |
| AUD-001-T05 | pytest | — | — | Kurulu değil; yerine `unittest` kullanıldı | NOT RUN |
| AUD-001-T06 | Durum kontrolü | `ollama ps` | GPU kullanımı ve bağlam boyutu | Liste boş döndü; ölçüm alınamadı | NOT RUN (sonuçsuz) |
| AUD-001-T07 | Dosya bütünlüğü | `.venv` hariç dosya sayısı, boyut, son değişiklik | Önce = sonra | İki ölçüm de 17 dosya, 12997 bayt, 12.11.2026 11:28:01 | PASS |

T03 ve T04 bulguları açık duruyor; denetim kapsamında düzeltme yoktu.

#### Açık bulgular (teknik borç; görev ataması öneridir)

1. `ollama_client.py:42` — `except Exception` fazla geniş. (LLM-001)
2. `ollama_client.py:20-24` — yanıt içeriği `None` olabilir; kod okumasından çıktı, testle yeniden üretilmedi. (LLM-001)
3. Ollama çağrısında zaman aşımı yok. (LLM-001)
4. Seed ve temperature verilmiyor; ham yanıt, süre ve token bilgisi saklanmıyor. (LLM-001, LOG-001)
5. Doğrulayıcı yalnızca çıplak sayı kabul ediyor. (LLM-001, MEM-001)
6. `src` paket adı olarak kullanılıyor; `pyproject.toml` yok. (DATA-001 öncesi)
7. Hata durumunda çıkış kodu 0. (LLM-001)
8. `requirements.txt` içinde sürüm sabitlenmemiş. (GIT-001)
9. Test kapsamı dar. (ilgili görevler)

#### Kayıt tutarsızlıkları ve güvenlik notu

- 2026-11-12 kaydı testlerin doğrulanamadığını yazıyor; 2026-12-03 tarihinde 2/2 test geçti. Test önbellek dosyası o kayıttan yaklaşık 8 dakika sonra oluşmuş; testlerin sonradan çalıştırıldığı bir çıkarımdır, kanıtlanmadı.
- `DEV-001` kimliği güncel WBS içinde yok.
- Sır veya anahtar içerebilecek dosya bulunmadı. 2026-11-12 kaydındaki dosya yolları Windows kullanıcı adını içeriyor; o kayda dokunulmadı, GIT-001 içinde karar verilecek.

#### Değiştirilen dosyalar

- Denetim sırasında: yok.
- Denetimden sonra, proje sahibinin isteğiyle: `docs/reports/durum-raporu-01_2026-12-03.html` ve `.pdf` eklendi.
- Bu kayıt: `docs/WORKLOG.md` sonuna ekleme yapıldı; önceki kayıtlar değiştirilmedi.
- Proje klasörü dışında: Claude Code plan dosyası ve dil ile raporlama tercihi notları.

#### Kontrol noktası: CP-BASELINE

- Durum: Doğrulandı ve kabul edildi (açık bulgularla), 2026-12-03.
- Kapsam: Notebook ortamı ve mevcut uygulama.
- Test özeti: T01, T02, T07 PASS; T03, T04 FAIL (açık); T05, T06 NOT RUN.
- Git commit kimliği: yok. Depo henüz oluşturulmadı (GIT-001).

#### WBS durumu

- ✅ 1.1 AUD-001 (1.1.1–1.1.10, alt maddeleri dahil). Sınırlamalar: 1.1.2 üyelik türü beyana dayalı; 1.1.4 yalnızca kurulum doğrulandı; 1.1.6 Ruff yalnızca VS Code eklentisi olarak var.
- ⏳ 1.2 GIT-001 (sıradaki) ve 1.3 DOC-001; ⏸️ 1.2.5 GitHub bağlantısı.
- ⏳ 2–9.

#### Kararlar

- Proje sahibi: iletişim dili Türkçe; AUD-001 planı onaylandı ve sonuçları kabul edildi.
- Protokolde bildirilen önceki kararlar: GitHub uzak depo bağlantısı ertelendi; tarayıcı eklentisi gerekli görülmedi.
- Onay bekleyen öneriler: 1.1.6.3 (Ruff'u sürümü sabitlenmiş geliştirme bağımlılığı olarak `.venv` içine eklemek); `.gitignore` ekleri (`.ruff_cache/`, `.env.*`, `.claude/settings.local.json`, `references/*.pdf`); `DEV-001` için "LLM-001 öncesi prototip" notu.

#### Sonraki görev

- GIT-001 / 1.2.1 — Git durumunun incelenmesi. Ön koşul (AUD-001 kabulü) sağlandı; uygulama planı onayı (Gate A) bekleniyor.


### 2026-12-10 — GIT-001 (WBS 1.2.2–1.2.4) ve Proje Modu geçişi

- Proje sahibi CollabPersona için **Project Mode** başlattı: Claude Code geliştirici olarak kod yazar, komut çalıştırır; önemli/geri alınması zor işlemler için onay alır.
- Kısa kontrol: `unittest` 2/2 OK; `ollama list` → `qwen3.5:4b-q4_K_M` kurulu; klasör Git deposu değildi.
- Kaynak makale (DOI 10.1109/MLSP62443.2025.11204223) projede **yok**; açık erişimli tam metin bulunamadı. Oyun kuralları, personalar ve metrik tanımları doğrulanamıyor → kritik engel.
- `.gitignore`: `.env.*`, `.ruff_cache/`, `.claude/settings.local.json`, `references/*.pdf` eklendi.
- Gizlilik: Bu dosyanın 19, 24 ve 29. satırlarındaki Windows kullanıcı adı içeren yollar `%LOCALAPPDATA%` ile değiştirildi (anlam aynı).
- `git init` ve ilk commit yapıldı. GitHub bağlantısı (1.2.5) henüz yok.
- 10.12.2026 — GitHub bağlantısı: `origin` = https://github.com/tumaybarisdurak17-rgb/NewCollabPersona (main dalı push edildi; makale PDF'i depoda yok).


### 2026-12-15 / 12-17 — Uygulama, deneyler, K13–K15

- 15.12: Oyun motoru, LLM istemcisi, hafıza/prompt, JSONL kayıt, S1 ve S2 senaryoları, deney çalıştırıcı (commit ce5a20c–d36b676).
- 16.12: exp01_T1T3 (T1-T3, seed 1–3). Çalıştırıcıya "biten maçı atla, yarım denemeyi işaretle" eklendi (K10, K11). `analysis.py`: Win Rate (tur/maç), ITSD, varyans/aralık/CV, grafikler (K12).
- 17.12 — **K13:** Bazı S2 yanıtları token sınırında kesiliyordu. `num_predict` 8192, `num_ctx` 24576 yapıldı; `done_reason=length` olan yanıt geçersiz sayılıp yeniden deneniyor.
- 17.12 — **K14:** Kesik yanıt içeren 6 S2 maçı `EXCLUDED` ile analizden dışlandı (kayıtlar silinmedi). Bu maçlar ve düşen 2 maç exp03_S2_rerun'da yeniden oynandı.
- 17.12: exp02_T1T3 (seed 4–10), exp03_S2_rerun (8 maç), exp04_T1T1_T1T2 (T1-T1 ve T1-T2, S1+S2, seed 1–10, 40 maç). exp04 iş yerinden çıkış nedeniyle 34. maçtan sonra kesildi, 18.12'de kaldığı yerden tamamlandı; yarım deneme `incomplete` olarak kayıtlı.
- 18.12 — **K15:** T1-T1'de A ve B tarafı ayrı raporlanıyor; makalenin tek değeri A satırına yazıldı. Proje sahibi onayladı (18.12).
- 18.12: Tüm analiz (60 maç, 600 tur, her eşleşmede n=10): 3 eşleşme için grafikler ve özet tablo. Kontrol: 600 turun hepsinde ortalaması düşük olan takım kazandı (istisna yok).
