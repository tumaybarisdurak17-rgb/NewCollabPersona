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
| 15.12.2026 | 2.2, 3, 4, 5, 6, 7.1 | Personalar ve takımlar, tam maç kuralları, LLM istemcisi, prompt/hafıza, JSONL kayıt, S1, S2, deney çalıştırıcı | Commit `ce5a20c`–`d36b676` |
| 16.12.2026 | 7.1, 7.2, 8.2 | exp01 (T1-T3, seed 1–3); çalıştırıcıya kaldığı yerden devam; `analysis.py`; K10–K12 | Commit `66f7bf4`–`fc9f4d5` |
| 17.12.2026 | 4.1, 8.2 | Kesik yanıt kuralı (K13) ve dışlama (K14); exp02, exp03 (tekrar oyunları), exp04 başladı | Commit `c7f400b`, `a4692e8` |
| 18.12.2026 | 8.2, 8.3 | exp04 tamamlandı (T1-T1, T1-T2); T1 satırı analizi; K15; K1'de tur bazlı ana ölçü kararı | Commit `2740537`–`de109d0` |
| 18–19.12.2026 | 8.2 | exp05 (T2-T2, T2-T3, T3-T3; S1+S2; seed 1–10), masaüstü bilgisayarda; 60 maçın hepsi `ok` | Commit `902e8e5` |
| 19.12.2026 | 8.3 | Tüm deneylerin analizi: 120 maç, 1200 tur. Tablo 1'in tamamı makaleyle yan yana, ITSD S1/S2 tablosu, 19 grafik. Düşük ortalama kazanır kontrolü: 1200 turda 0 istisna | `analysis.py`; 24/24 test |
| 19.12.2026 | 2.1 RES-001 | K15 kendi kendine eşleşmelerin hepsine genişletildi. K7 güncellendi: ana deney `qwen3.5:4b-q4_K_M` ile yapıldı (makalede Qwen2.5-32B); çalışma birebir tekrar değil, farklı modelle yeniden uygulama | `docs/PROTOCOL.md` |
| 19.12.2026 | 8.3 ANA | K16: Tablo 1 için ki-kare uyum testi (tur kazanımları, beraberlikler hariç, 50/50, p < 0,05). Anlamlı: S1 T1-T2, S1 T1-T3, S2 T1-T2, S2 T1-T3, S2 T2-T3. Makaleyle aynı: 10/12 eşleşme | `analysis.py`; 31/31 test; scipy ile çapraz kontrol |

**Deneyler bitti:** 6 eşleşme × 2 senaryo × 10 seed = 120 maç.

## Ortam (deney bilgisayarları)

| | Notebook | Masaüstü |
|---|---|---|
| GPU | NVIDIA RTX 5060 Laptop, 8 GB (sürücü 610.62) | NVIDIA RTX 4070 Ti SUPER, 16 GB (sürücü 616.64) |
| Ollama | 0.40.19 (AUD-001, 03.12) | 0.40.23 (18.12) |
| Deneyler | exp01, exp02, exp03, exp04 | exp05 |
| Python / `ollama` paketi | 3.10.11 / 0.6.3 | 3.10.11 / 0.6.3 |

Ortak: model `qwen3.5:4b-q4_K_M`, digest `d8b0f5e9760cd1682034f292d7ef72ec46f432149be0df7574bf2d6e92e38c04` (iki bilgisayarda aynı); çağrıda `think=False`; model varsayılanları (temperature 1, top_k 20, top_p 0.95, presence_penalty 1.5); `num_ctx` 24576, `num_predict` 8192 (K13). Her deneyin `meta.json` dosyası hostname ve GPU bilgisini tutar.

## Sıradaki adımlar

1. **8.3 ANA:** Tablo 1 ve ITSD sonuçlarının makaleyle yazılı karşılaştırması (farkların ve olası nedenlerinin yorumu).
2. **9 REL-001:** Seminer sunumu.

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
- 16.12: exp01_T1T3 (T1-T3, seed 1–3). Çalıştırıcıya "biten maçı atla, yarım denemeyi işaretle" eklendi. Aynı commit'te (`fe517de`) K10 (S2'de yorum yazanın gördüğü bilgi) ve K11 (çağrı seed'leri) protokole yazıldı. `analysis.py`: Win Rate (tur/maç), ITSD, varyans/aralık/CV, grafikler (K12).
- 17.12 — **K13:** Bazı S2 yanıtları token sınırında kesiliyordu. `num_predict` 8192, `num_ctx` 24576 yapıldı; `done_reason=length` olan yanıt geçersiz sayılıp yeniden deneniyor.
- 17.12 — **K14:** Kesik yanıt içeren 6 S2 maçı `EXCLUDED` ile analizden dışlandı (kayıtlar silinmedi). Bu maçlar ve düşen 2 maç exp03_S2_rerun'da yeniden oynandı.
- 17.12: exp02_T1T3 (seed 4–10), exp03_S2_rerun (8 maç), exp04_T1T1_T1T2 (T1-T1 ve T1-T2, S1+S2, seed 1–10, 40 maç). exp04 iş yerinden çıkış nedeniyle 34. maçtan sonra kesildi, 18.12'de kaldığı yerden tamamlandı; yarım deneme `incomplete` olarak kayıtlı.
- 18.12 — **K15:** T1-T1'de A ve B tarafı ayrı raporlanıyor; makalenin tek değeri A satırına yazıldı. Proje sahibi onayladı (18.12).
- 18.12: Tüm analiz (60 maç, 600 tur, her eşleşmede n=10): 3 eşleşme için grafikler ve özet tablo. Kontrol: 600 turun hepsinde ortalaması düşük olan takım kazandı (istisna yok).

### 2026-12-18 / 12-19 — exp05 ve tüm deneylerin analizi

- 18.12: exp05_T2T2_T2T3_T3T3 masaüstü bilgisayarda 07:04–12:34 arasında oynandı (commit `de109d0` kodu); 60 maçın hepsi `ok`, yarım deneme yok.
- 19.12: `analysis.py`'ye makalenin Tablo 1'inin tamamı eklendi (makale s. 6; değerler OneDrive'daki makale PDF'inden metin olarak çıkarıldı). Kendi kendine eşleşmede makale değeri A tarafına yazılır (K15'in T2-T2 ve T3-T3'e genişletilmesi; proje sahibi onayladı ve protokole yazıldı, 19.12). `summary.md` başına Tablo 1 (tur bazlı, K1) ve ITSD S1/S2 tabloları, `fig3_itsd_by_round_all.png` eklendi.
- 19.12: Analiz beş klasörle: 120 maç, 1200 tur, her eşleşme ve senaryoda n=10. Düşük ortalama kazanır kontrolü 1200 turda 0 istisna.
- Makale ITSD için sayısal değer vermez (yalnızca Şekil 3); ITSD karşılaştırması nitel yapılır.
- 19.12 — **K7:** Ana deneyin `qwen3.5:4b-q4_K_M` ile yapıldığı protokole karar olarak yazıldı (makalede Qwen2.5-32B). Çalışma birebir tekrar değil, farklı modelle yeniden uygulamadır. Proje sahibi kararı (19.12).
- 19.12 — **K16:** Tablo 1 için ki-kare uyum testi: her senaryo ve eşleşmede A/B tur kazanımları (beraberlikler hariç), 50/50 varsayımı, df = 1, p < 0,05. Makale yöntemi belirtmiyor; proje sahibi kararı. p değeri standart kütüphaneyle (`math.erfc`) hesaplanıyor, yeni bağımlılık yok; scipy 1.15.3 `chisquare` ile 12 eşleşmede çapraz kontrol edildi (en büyük fark 3×10⁻¹⁵; scipy projeye kurulmadı). `tests/test_analysis.py` (7 test). Sonuç: anlamlı eşleşmeler S1 T1-T2, S1 T1-T3, S2 T1-T2, S2 T1-T3, S2 T2-T3; makalede S1 T1-T2, S1 T1-T3, S2 T1-T2. Ayrışan 2 eşleşme: S2 T1-T3 (bizde 68–28, p < 0,0001; makalede 53, yıldızsız) ve S2 T2-T3 (bizde T3 63–35, p = 0,0047; makalede T2 34, T3 44, yıldızsız).
