# CollabPersona — Claude Desktop için devir notu

Tarih: 10.12.2026 · Hazırlayan: Claude Code (VS Code)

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

## 4. Şu anki durum (10.12.2026)

- **Kod:**
  - `src/collabpersona/ollama_client.py`: Modelden 1–100 arası sayı istiyor.
  - `response_validator.py`: Yanıtın geçerli bir sayı olup olmadığını denetliyor.
  - `game_engine.py`: Hedefi ve hedefe en yakın takımı hesaplıyor; beraberlikte berabere kalan bütün takımları döndürüyor. HP kuralı henüz yok.
- **Testler:** `unittest` ile 6 testin 6'sı geçti.
- **Git:** Yerel depo ve GitHub (`tumaybarisdurak17-rgb/NewCollabPersona`, `main`) bağlı.
- **Henüz yok:** Personalar, S1, S2, deney koşturucu, metrikler, gerçek deney verisi.

## 5. Plan (WBS)

✅ bitti · 🟡 kısmen · ⏳ bekliyor · ⏸️ ertelendi

1. **Ortam**
   - 1.1 AUD-001 ✅
   - 1.2 GIT-001 ✅ (GitHub dahil)
   - 1.3 DOC-001 ⏸️
2. **Bilimsel tasarım**
   - 2.1 RES-001
     - 2.1.1 Makaleden kuralları çıkarmak ✅
     - 2.1.2 Belirsizlik kararları ⏳ **← ŞU AN BURADAYIZ**
     - 2.1.3 `docs/PROTOCOL.md` ⏳
   - 2.2 DATA-001 ⏳
     - 2.2.1 Personalar
     - 2.2.2 Takımlar
     - 2.2.3 Deney ayarları
3. **ENG-001 Oyun motoru**
   - 3.1 Hedef ve en yakın takım ✅
   - 3.2 HP ⏳
   - 3.3 Beraberlik ⏳
   - 3.4 Maç sonucu ⏳
   - 3.5 Sahte tekliflerle tam maç testi ⏳
4. **LLM ve hafıza**
   - 4.1 LLM-001 ⏳: zaman aşımı, seed, temperature, yanıttan sayıyı çekme, yeniden deneme
   - 4.2 MEM-001 ⏳: prompt'un parçaları (kurallar S, persona Pᵢ, takım arkadaşı Tᵢ, geçmiş H)
   - 4.3 LOG-001 ⏳: her model çağrısını JSONL dosyasına kaydetmek
5. **S1-001** ⏳ Tek başına düşünen ajanlarla uçtan uca maç
6. **S2-001** ⏳ İlk teklif → yorum → son teklif
7. **Deney yönetimi ve metrikler**
   - 7.1 EXP-001 ⏳ Deney koşturucu
   - 7.2 MET-001 ⏳ Metrikler
   - 7.3 EXT-001 ⏸️ Hibrit S1–S2 maçları
8. **Deney ve analiz**
   - 8.1 PILOT ⏳: T1–T3 eşleşmesinde bir S1 ve bir S2 maçı
   - 8.2 RUN ⏳: Önce T1'in T1, T2 ve T3'e karşı maçları, S1 ve S2, 10 seed (60 maç, yaklaşık 4.800 model çağrısı); sonra diğer eşleşmeler
   - 8.3 ANA ⏳: Grafikler ve makaleyle karşılaştırma
9. **REL-001** ⏳ Demo ve seminer sunumu

## 6. Öğrencinin kararını bekleyen konular (2.1.2)

| # | Belirsizlik | Claude Code'un önerisi |
|---|---|---|
| K1 | Win Rate'in paydası. Makale "maç" diyor, ama Tablo 1'deki değerler (46, 58, 63) 10 maçla çıkamaz | Hem tur bazlı hem maç bazlı hesaplamak |
| K2 | Turda beraberlik kuralı makalede yok | Kimse HP kaybetmesin, tur "berabere" diye kaydedilsin |
| K3 | ITSD'deki standart sapmanın türü belirtilmemiş | Popülasyon (1/n), makalenin 6. formülüyle tutarlı |
| K4 | Maçlar arası hafıza | Her maç sıfırdan başlasın |
| K5 | HP uyarı eşiği makalede yok | HP ≤ 3 (bizim seçimimiz olarak belgelenir) |
| K6 | Tam prompt metinleri makalede yok | Önce yazarların GitHub'ını aramak; yoksa makaleye sadık kalarak kendimiz yazmak |
| K7 | Model | Geliştirme 4B ile; ana deneyin modeline pilottan sonra karar vermek (ev bilgisayarı: `qwen2.5:14b` olabilir) |
| K8 | temperature makalede verilmemiş | Model varsayılanı kalsın ve kaydedilsin; her tekrar farklı seed ile koşsun |

Bir de çelişki var: S1'in formülünde geri bildirim yok, ama metin "önceki geri bildirim bağlamda kalır" diyor. S1'de geri bildirim hiç olmadığı için yok sayılabilir.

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
