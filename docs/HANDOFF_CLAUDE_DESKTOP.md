# CollabPersona — Claude Desktop için devir notu

Tarih: 10.12.2026 · Son güncelleme: 19.12.2026 (deneyler bitti) · Hazırlayan: Claude Code (VS Code)

## 1. Rollerin dağılımı

| Kim | Görevi |
|---|---|
| **Proje sahibi** (yüksek lisans öğrencisi) | Bilimsel kararları verir. İki Claude arasında mesaj taşır. Sonuçları öğrenip seminerde kendisi anlatır. |
| **Claude Desktop** (sen) | **Ana yönlendirici.** Planı ve sırayı tutar, sıradaki adımın talimatını yazar, kararları açıklar, öğrencinin konuyu anlamasını sağlar, gelen raporları denetler. |
| **Claude Code** (VS Code) | **Uygulayıcı.** Proje klasöründe kod yazar, test ve deney çalıştırır, Git'e kaydeder, kısa rapor döner. |

İki Claude birbirini doğrudan göremez. Mesajları öğrenci kopyalayıp taşır. Ortak hafıza proje dosyalarıdır: `docs/WORKLOG.md`, bu dosya ve (oluşturulunca) `docs/PROTOCOL.md`.

## 2. Öğrenci ve çalışma biçimi

- İletişim Türkçe. Teknik terimler İngilizce karşılıklarıyla birlikte verilmeli.
- Python'da başlangıç seviyesinde; yaklaşık 10 yıldır kod yazmamış. Bilgisi varsayılmamalı.
- Hedefi projeyi yaptırmak değil, **kendisi yapabilir hâle gelmek**: "Ben bu projeyi sana yaptırmaya çalışmıyorum, kendim yapabilmeye çalışıyorum."
- Akademik takvim acil olduğu için kodu Claude Code yazıyor (Project Mode). Ama her adımda şunlar anlatılmalı:
  - amaç
  - şu anki durum
  - adımın sonunda ne olacağı
  - yapılan şeyin ne olduğu
- Plan hiyerarşik ve numaralı olmalı (1, 1.1, 1.1.1…). Adımlar tek tek yapılır; sonraki adıma öğrenci onay vermeden geçilmez.
- İlkeler: KISS, YAGNI, aşırı mühendislikten kaçınmak, kısa raporlar. İstenmedikçe PDF ya da uzun rapor hazırlanmaz.
- **Bilimsel dürüstlük:** Yapılmamış deney ya da test yapılmış gibi gösterilmez. Makalede belirsiz olan noktalar varsayımla sessizce doldurulmaz; öğrenciye karar olarak sorulur ve kaydedilir.

## 3. Proje

- **Ders:** ISUBU Bilgisayar Mühendisliği YL, Seminer I.
- **Kaynak makale:** Tamer & Gümüş, *CollabPersona: A Framework for Collaborative Decision Analysis in Persona Driven LLM-Based Multi-Agent Systems*, IEEE MLSP 2025, DOI 10.1109/MLSP62443.2025.11204223. Projedeki yeri: `references/tamer-gumus-2025-collabpersona.pdf`.
- **Amaç:** Makalenin yöntemini uygulamak, gerçek deney sonuçları elde etmek ve sonuçları makaleyle karşılaştırmak.

### Makalenin yöntemi (özet)
- **Oyun:** Guess 0.8 of the Average. Her maçta 2 takım × 2 ajan bulunur. Her ajan her tur 1–100 arası bir tam sayı söyler.
  - **Hedef** = bütün tekliflerin ortalaması × 0,8.
  - Takım ortalaması hedefe en yakın olan takım turu kazanır.
  - Kaybeden takımın iki ajanı da 1 HP kaybeder.
  - Başlangıç HP'si 10; maç 10 tur sürer; her eşleşme 10 farklı seed ile tekrarlanır.
- **Takımlar:**
  - T1: Rachel Stein, Paola Wei (mantıklı, yöntemli)
  - T2: Roxanne Gray, Selina Rhodes (sezgisel, riske açık)
  - T3: Graham Wood, Robbie Cruz (analitik ve dürtüsel)

  Persona metinleri makalenin Şekil 2'sinde.
- **Hafıza:** Ajanın önceki teklifleri, tüm oyuncuların teklif özetleri, hedefler ve sapmalar, tur sonuçları, HP durumu, HP kritik eşiğin altına düşünce uyarı. Hepsi her karar anında sistem prompt'una düz metin olarak eklenir.
- **Senaryolar:**
  - **S1 (Solo):** Her ajan kararını tek adımda kendisi verir; takım arkadaşıyla tur içinde bilgi alışverişi yok.
  - **S2 (One-Shot Feedback):** Ajan önce ilk teklifini verir. Takım arkadaşı bu teklife bir yorum yazar. Ajan yorumu okuyup son teklifini verir. Önceki turların yorumları da hafızada tutulur.
- **Metrikler:**
  - Win Rate (kazanma oranı)
  - ITSD: her turda iki takım arkadaşının tekliflerinin standart sapması
  - σ_bid: bir ajanın tekliflerinin turlar boyunca varyansı (1/n formülüyle)
  - R_bid: bir ajanın en büyük ve en küçük teklifi arasındaki fark
  - Teklif seyri; ek analiz olarak CV (değişim katsayısı)
- **Makaledeki model:** Qwen2.5-32B (Ollama üzerinden). **Bizimki:** `qwen3.5:4b-q4_K_M`. Bu yüzden çalışma birebir bir tekrar değil, farklı bir modelle yeniden uygulamadır.

## 4. Şu anki durum (19.12.2026)

- **Deneyler bitti.** 6 eşleşme (T1-T1, T1-T2, T1-T3, T2-T2, T2-T3, T3-T3) × 2 senaryo (S1, S2) × 10 seed = **120 geçerli maç, 1200 tur**. Model: `qwen3.5:4b-q4_K_M`.
  - `results/exp01_T1T3`, `exp02_T1T3`, `exp03_S2_rerun` (K14 tekrar oyunları), `exp04_T1T1_T1T2`: notebook (RTX 5060).
  - `results/exp05_T2T2_T2T3_T3T3`: masaüstü (RTX 4070 Ti SUPER).
- **Kararlar:** K1–K15 `docs/PROTOCOL.md` içinde.
- **Kod:** oyun motoru, LLM istemcisi, prompt/hafıza, JSONL kayıt, S1, S2, deney çalıştırıcı (`main.py`), analiz (`analysis.py`). `unittest`: 24/24.
- **Analiz:** `analysis.py` beş klasörle çalıştırıldı. Tablo 1'in tamamı (tur bazlı Win Rate, makaleyle yan yana), ITSD S1/S2 tablosu, 19 grafik. "Ortalaması düşük takım kazanır" kontrolü 1200 turda istisnasız.
  - Çıktılar (`results/analysis`, `results/figures`) Git'te değil; ham verilerden her an yeniden üretilir.
- **Git:** GitHub (`tumaybarisdurak17-rgb/NewCollabPersona`, `main`).
- **Açık nokta:** K7 "ana deneyin modeli pilottan sonra seçilir" diyor; bütün deneyler 4B ile yapıldı ama bu seçim protokole karar olarak yazılmadı.

## 5. Plan (WBS)

✅ bitti · 🟡 kısmen · ⏳ bekliyor · ⏸️ ertelendi

1. **Ortam**
   - 1.1 AUD-001 ✅
   - 1.2 GIT-001 ✅ (GitHub dahil)
   - 1.3 DOC-001 ⏸️
2. **Bilimsel tasarım**
   - 2.1 RES-001 ✅ Kurallar, K1–K15 kararları, `docs/PROTOCOL.md`
   - 2.2 DATA-001 ✅ Personalar, takımlar, deney ayarları (tek config dosyası)
3. **ENG-001 Oyun motoru** ✅ Hedef, HP, beraberlik (K2), maç sonucu (K9), sahte tekliflerle tam maç testi
4. **LLM ve hafıza** ✅
   - 4.1 LLM-001 ✅ zaman aşımı, seed, yanıttan sayıyı çekme, yeniden deneme, kesik yanıt kuralı (K13)
   - 4.2 MEM-001 ✅ prompt'un parçaları (S, Pᵢ, Tᵢ, H), HP ≤ 3 uyarısı
   - 4.3 LOG-001 ✅ her model çağrısı JSONL'de
5. **S1-001** ✅
6. **S2-001** ✅
7. **Deney yönetimi ve metrikler**
   - 7.1 EXP-001 ✅ Deney çalıştırıcı (biten maçı atlar, yarım denemeyi işaretler)
   - 7.2 MET-001 ✅ Metrikler (`analysis.py`)
   - 7.3 EXT-001 ⏸️ Hibrit S1–S2 maçları
8. **Deney ve analiz**
   - 8.1 PILOT: ayrı bir pilot kaydı yok; deneyler exp01 (T1-T3, seed 1–3) ile başladı
   - 8.2 RUN ✅ 6 eşleşme × S1/S2 × 10 seed = 120 maç
   - 8.3 ANA 🟡 Tablo 1, ITSD tablosu ve grafikler hazır; makaleyle yazılı karşılaştırma bekliyor **← ŞU AN BURADAYIZ**
9. **REL-001** ⏳ Demo ve seminer sunumu

## 6. Kararlar

K1–K15'in hepsi verildi ve `docs/PROTOCOL.md` içinde gerekçeleriyle kayıtlı. Bu bölümdeki eski öneri tablosu (10.12, K1–K8) kaldırıldı; geçerli metin protokoldür.

## 7. İki Claude arasındaki mesaj biçimi

**Claude Desktop → Claude Code (talimat):**
```
GÖREV: WBS <no> <kod> — <kısa ad>
Amaç: <neden yapıyoruz>
Yapılacak: <maddeler>
Kararlar: <öğrencinin verdiği kararlar>
Kabul kriteri: <nasıl doğrulanacak>
```

**Claude Code → Claude Desktop (rapor):**
```
RAPOR: WBS <no> <kod> — ✅/🟡/❌
Yapılan: ...
Dosyalar: ...
Test/doğrulama: ...
Sorun/belirsizlik: ...
Önerilen sonraki adım: ...
```
