# CollabPersona — Araştırma Protokolü

**Kaynak:** O. A. Tamer, A. Gümüş, "CollabPersona: A Framework for Collaborative Decision Analysis in Persona Driven LLM-Based Multi-Agent Systems", IEEE MLSP 2025, DOI 10.1109/MLSP62443.2025.11204223.
**Sürüm:** 19.12.2026 · WBS 2.1 RES-001

Bu belgede iki şey var: makaleden aldığımız kurallar ve makalenin açık bırakıp bizim karar verdiğimiz noktalar.

## 1. Makaleden alınan kurallar

### 1.1 Oyun: Guess 0.8 of the Average (Bölüm 4.1)
- Her maçta **2 takım × 2 ajan** yer alır. Her ajan her tur **1–100 arası bir tam sayı** söyler.
- **Hedef = 0,8 × (o turdaki 4 son teklifin ortalaması).**
- Takım ortalaması hedefe en yakın olan takım turu kazanır. **Kaybeden takımın iki ajanı da 1 HP kaybeder.**
- Herkes **10 HP** ile başlar. Maç **10 tur** sürer. Her eşleşme **10 farklı seed** ile tekrarlanır (Bölüm 4.2).
- **Takımlar** (Şekil 2):
  - T1: Rachel Stein, Paola Wei (mantıklı, yöntemli)
  - T2: Roxanne Gray, Selina Rhodes (sezgisel, riske açık)
  - T3: Graham Wood, Robbie Cruz (analitik ve dürtüsel)

### 1.2 Ajanın bağlamı (Bölüm 3.1, 3.3)
Her karar anında modele düz metin olarak şunlar verilir:
- kurallar (S)
- ajanın kendi personası (Pᵢ)
- takım arkadaşının personası (Tᵢ)
- geçmiş turlar (H): bütün teklifler, hedefler, sapmalar, tur sonuçları, HP durumu, HP kritik eşiğin altındaysa uyarı

Model eğitilmez (fine-tuning yok); her şey prompt üzerinden yürür.

### 1.3 Senaryolar (Bölüm 3.2, Denklem 1–4)
- **S1 — Tek başına düşünme:** Ajan son teklifini tek adımda verir. Takım arkadaşıyla tur içinde bilgi alışverişi yoktur: r_final = f(S, Pᵢ, Tᵢ, H).
- **S2 — Tek seferlik geri bildirim:**
  1. Ajan ilk teklifini verir.
  2. Takım arkadaşı bu teklife bir yorum yazar. Ajan yalnızca kendi teklifine gelen yorumu görür; karşılıklı tartışma yoktur.
  3. Ajan yorumu, ilk teklifini ve geçmiş turların yorumlarını dikkate alarak son teklifini verir.

### 1.4 Metrikler (Bölüm 4.3)
| Metrik | Tanım |
|---|---|
| Win Rate | Kazanma oranı (payda için bkz. K1) |
| ITSD | Her turda iki takım arkadaşının son tekliflerinin standart sapması (Denklem 5). Turlara göre, deneyler üzerinden ortalaması raporlanır |
| σ_bid | Bir ajanın bir maçtaki son tekliflerinin varyansı, 1/n formülüyle (Denklem 6) |
| R_bid | Bir ajanın bir maçtaki en büyük teklifi ile en küçük teklifi arasındaki fark (Denklem 7) |
| Ek analizler | Tur bazında teklif seyri (Şekil 5), değişim katsayısı CV (Bölüm 5.2) |

## 2. Kararlar (makalenin açık bıraktığı noktalar)

| No | Belirsizlik | Karar | Gerekçe | Makaleyle ilişki |
|---|---|---|---|---|
| K1 | Win Rate'in paydası | Hem **tur bazında** hem **maç bazında** hesaplanır. Makaleyle karşılaştırmada **tur bazlı Win Rate ana ölçüdür**; maç bazlı değer ek bilgi olarak verilir (proje sahibi kararı, 18.12.2026) | Makale "maç" diyor, ama Tablo 1'deki 46, 58, 63 gibi değerler 10 maçla elde edilemez (10 maçın yüzdesi 10'un katı olurdu); tur bazında 10 tur × 10 seed = 100 tur ile elde edilebilir | Makalede yok |
| K2 | Turda beraberlik (iki takım hedefe eşit uzaklıkta) | Hiçbir takım HP kaybetmez; tur "berabere" diye kaydedilir | En nötr seçenek; iki takıma da avantaj vermez | Makalede yok |
| K3 | ITSD'de standart sapmanın türü | Popülasyon standart sapması (1/n) | Makalenin 6. denklemi de 1/n kullanıyor; tutarlı olur | Makalede yok |
| K4 | Maçlar arası hafıza | Her maç **boş hafızayla** başlar | Tekrarlar birbirinden bağımsız olmalı; aksi hâlde seed'ler birbirini etkiler | **Makaleden sapma:** Bölüm 4.2'de "agents retained persona and memory across all matchups" yazıyor |
| K5 | HP uyarı eşiği | HP ≤ 3 olunca uyarı eklenir | Makale bir değer vermiyor; bu bizim seçimimiz | Makalede yok |
| K6 | Prompt metinleri | Makaleye (Şekil 1–2, Bölüm 3) sadık kalarak biz yazarız; yazarlardan kodları istenecek | Tam metin makalede yok; kod deposu bağlantısı metinde görünmüyor | Makalede yok |
| K7 | Model | Geliştirme ve **ana deney** `qwen3.5:4b-q4_K_M` ile yapıldı (120 maçın hepsi; digest `d8b0f5e9…38c04`, iki bilgisayarda aynı). İlk karar "ana deneyin modeli pilottan sonra seçilir" idi; ana deneyin bu modelle yapıldığı proje sahibi kararıyla kayda geçti (19.12.2026) | Donanım sınırı. Bu yüzden çalışma birebir tekrar değil, **farklı modelle yeniden uygulamadır** | **Makaleden sapma:** Makale Qwen2.5-32B kullanıyor |
| K8 | temperature | Modelin varsayılan değeri kullanılır ve değer kayda geçirilir; her tekrar farklı bir seed ile yapılır | Makale bir değer vermiyor | Makalede yok |
| K9 | Maçın kazananı | Daha çok tur kazanan takım maçı kazanır; tur sayıları eşitse maç berabere | Kaybedilen her tur 1 HP olduğu için bu, "maç sonunda HP'si yüksek olan kazanır" ile aynı sonucu verir | Makalede yok |
| K10 | S2'de yorum yazan ajanın gördüğü bilgi | Yorum yazan ajan, takım arkadaşının ilk teklifini gerekçesiyle birlikte görür; kendi ilk teklifini görmez | Makale (Denklem 3) yorumun teklife dayandığını söyler, yazarın kendi teklifini görüp görmediğini belirtmez | Makalede yok |
| K11 | Çağrı seed'leri | Çağrı seed'leri, maç seed'iyle başlatılan bir rastgele sayı üretecinden sırayla çekilir | Makale belirtmez; bu yöntem tekrarlanabilirlik sağlar | Makalede yok |
| K12 | CV'nin tanımı | CV her maç için ayrı hesaplanır (popülasyon std / ortalama), sonra seed'ler üzerinden ortalaması alınır | Makale tanımı vermiyor; Şekil 4 ajan başına maç içi değerleri gösteriyor | Makalede yok |
| K13 | Yanıt uzunluğu ve bağlam penceresi | `num_predict` = 8192, `num_ctx` = 24576 (Seçenek B; VRAM denemesinde %100 GPU'ya sığdı). `done_reason=length` olan yanıt geçersiz sayılır ve yeniden denenir; kesik metin kayda geçer. `calls.jsonl` her denemede `prompt_eval_count`, `eval_count`, `done_reason` tutar | Önceki ayarda bazı S2 yanıtları sınırda kesildi; kesik metinden sayı çekmek ajanın gerçek kararını yansıtmayabilir | Makalede yok |
| K14 | Kesik yanıt içeren maçlar | Kesik yanıt içeren 6 S2 maçı (exp01 seed 1, 3; exp02 seed 4, 5, 6, 10) analizden dışlanır ve `results/exp03_S2_rerun` içinde yeniden oynanır; düşen 2 maç (exp02 S2 seed 7, 9) da orada oynanır. Eski kayıtlar silinmez; dışlama `analysis.py`'deki `EXCLUDED` listesiyle açıkça yapılır | Kesik yanıtlı maçlar K13 kuralına göre geçersiz kararlar içerir; kayıtları saklamak şeffaflık sağlar | Makalede yok |
| K15 | Kendi kendine eşleşmelerde (T1-T1, T2-T2, T3-T3) makale değerinin hangi tarafa ait olduğu | A ve B tarafı ayrı raporlanır (ör. `T2 (A)`, `T2 (B)`); makalenin tek değeri karşılaştırma için A satırına yazılır: T1-T1 S1 46, S2 51; T2-T2 S1 46, S2 41; T3-T3 S1 38, S2 53 (proje sahibi kararı: T1-T1 18.12.2026; T2-T2 ve T3-T3'e genişletme 19.12.2026) | Tablo 1 kendi kendine eşleşmede tek değer verir; iki taraf aynı takım olduğundan hangisi olduğu belirtilmemiş | Makalede yok |
| K16 | Tablo 1'deki anlamlılık testi (makalede "∗ = significant by χ² test (p < 0.05)", yöntem belirtilmemiş) | Her senaryo ve eşleşmede A ve B'nin **tur kazanımları** (beraberlikler hariç) için **eşit güç (50/50) varsayımına karşı ki-kare uyum testi**, df = 1, **p < 0,05**. χ² = (a − b)² / (a + b), p = erfc(√(χ²/2)); standart kütüphaneyle hesaplanır, scipy `chisquare` ile çapraz kontrol edildi. Yıldız, makaledeki gibi eşleşmede çok tur kazanan takımın hücresine konur. Makalenin yıldızları (yalnızca T1 satırında) eşleşme düzeyinde okunur: S1 T1-T2, S1 T1-T3, S2 T1-T2 (proje sahibi kararı, 19.12.2026) | Tur bazlı Win Rate (K1) ile tutarlı; iki takımın eşit güçte olduğu sıfır hipotezini doğrudan sınar | Makalede yok. **Sınırlılık:** aynı maçtaki turlar birbirinden bağımsız sayılır (oysa hafıza turları bağlar); 12 test için çoklu karşılaştırma düzeltmesi yapılmaz |

**Not:** S1'in denkleminde (Denklem 1) geri bildirim yok, ama metin "önceki geri bildirim bağlamda kalır" diyor. S1'de hiç geri bildirim üretilmediği için bu ifade dikkate alınmaz.
