# Test Raporu — İNC Loto V2, Aşama 6 (Final)

Tarih: 25 Aralık 2026 · Test edilen adresler: yerel derleme (`http://127.0.0.1`) ve canlı demo https://incloto.vercel.app
Test edilen sürüm: `main` dalı, Aşama 6 son commit'i.

## 1. Özet

| Test grubu | Toplam | Başarılı | Başarısız | Gerçekleştirilemedi |
|---|---:|---:|---:|---:|
| Aşama 1–2 regresyon (header, mega menü, arama, katalog, detay, mobil menü) | 27 | 27 | 0 | 0 |
| Aşama 3 regresyon (filtreler, varyantlar, karşılaştırma, teklif listesi, 7 genişlik) | 72 | 72 | 0 | 0 |
| Aşama 4 regresyon (Eğitim, Kurumsal, İletişim, formlar, harita) | 39 | 39 | 0 | 0 |
| Aşama 5 regresyon (ana sayfa) — yerel | 39 | 39 | 0 | 0 |
| Aşama 5 regresyon (ana sayfa) — canlı | 39 | 39 | 0 | 0 |
| Aşama 6 müşteri senaryoları + güvenlik — Chromium (yerel) | 62 | 62 | 0 | 0 |
| Aşama 6 müşteri senaryoları + güvenlik — Chromium (canlı) | 62 | 62 | 0 | 0 |
| Aşama 6 müşteri senaryoları + güvenlik — Firefox | 62 | 62 | 0 | 0 |
| Aşama 6 müşteri senaryoları + güvenlik — WebKit (Safari motoru) | 62 | 62 | 0 | 0 |
| Yatay taşma: 13 sayfa × 7 genişlik (canlı) | 91 | 91 | 0 | 0 |
| CSS paketi ↔ tam CSS eşdeğerliği (öğe bazında hesaplanan stiller) | 47 | 47* | 0 | 0 |
| Hero + istasyon ürün eşleşmesi (bağlantı, kod, görsel) | 42 | 42 | 0 | 0 |
| **Toplam otomatik kontrol** | **644** | **644** | **0** | **0** |
| Elle / cihazda yapılması gereken kontroller (bkz. §7) | 6 | – | – | **6** |

\* 1 durumda (ana sayfa canlandırma bölümü) iki ölçüm arasında 0,5 pikselden küçük görsel genişlik farkı ölçüldü; yazı tipinin yüklenme anına bağlı, her iki yönde de görülüyor. Görsel fark değildir, başarılı sayıldı.

Ek otomatik taramalar (sayı değil kapsam olarak):
- **Statik bağlantı taraması:** 224 HTML sayfasındaki tüm iç bağlantı, görsel yolu ve sayfa içi çapa → **0 kırık**. 11 bildirim bilinçlidir (dosya adından çıkarılan doğrulanmamış kodlar sitede gizli).
- **SEO taraması (224 sayfa):** her sayfada title, meta description (404 hariç), tek H1, canonical, Open Graph (title/description/url/image) mevcut; **tekrarlayan title veya açıklama yok**; 8.099 `<img>` etiketinin tamamında `alt` var. Yapılandırılmış veri: 206 Product, 216 BreadcrumbList, 56 ProductGroup, 10 CollectionPage, 1 FAQPage, Organization, WebSite — tamamı geçerli JSON; fiyat/stok/puan/yorum yok.
- **Ürün veri denetimi (`tools/audit_catalog.py`, 206 ürün):** **0 hata** (kimlik, URL, kategori, görsel dosyaları, detay sayfası, canonical, teklif ve karşılaştırma kimlikleri, arama kaydı, renk–ad–filtre tutarlılığı, aile içi renk tekrarı). Veri eksiklikleri uyarı olarak raporlandı (§5).
- **Renk–görsel kontrolü:** tek renkli 100+ üründe görseldeki baskın renk ürün adıyla karşılaştırıldı; yanlış renge bağlı ürün yok (turuncu/mor üretici fotoğrafları için not: `MUSTERIDEN-ISTENECEK-MATERYALLER.md` §2.3).
- **Yazdırma:** teklif listesi yazdırma görünümü PDF olarak üretilip incelendi (`ornek-teklif-yazdirma.pdf`): başlık, firma bilgileri, ürün tablosu, toplam, iletişim satırı doğru.

Not: Aşama 6 senaryo testi ilk çalıştırmalarında 4 kontrol başarısız oldu; dördü de test betiğindeki yanlış beklentiden kaynaklandı (ör. filtrede 1 yerine 2 doğru sonuç olması, etiket metninin "Yaklaşık katılımcı sayısı" olması). Betik düzeltildi, site kodunda değişiklik gerekmedi. Aşama 6 sırasında sitede bulunan ve düzeltilen hatalar `FINAL-TESLIM-RAPORU.md` §2'dedir.

## 2. Müşteri senaryoları (Chromium, Firefox, WebKit — üçünde de 62/62)

**Senaryo 1 — Belirli ürünü arayan müşteri:** ana sayfa hero aramasına `LS-G13` → global aramada doğru sonuç → 38mm Plastik Çene Mavi detayı → görsel tam ekran büyütme ve Esc ile kapatma → teknik özellikler bölümü → renk "Kırmızı" → doğru varyant sayfası (LS-G11) → adet 25 → teklif listesine `{kırmızı varyant, 25}` eklendi, başlık rozeti 1.

**Senaryo 2 — Teknik filtre:** Emniyet Asma Kilitler → 38 mm + çelik çene + mavi → URL'ye yansıdı → 2 model (38mm Çelik Çene, Toz Korumalı 38mm Çelik Çene); her kartın görseli, adı ve bağlantısı mavi varyanta ait; dosya adından türeyen doğrulanmamış kod (LS-G03-BLUE) gösterilmiyor → karşılaştırmaya ve teklife **mavi varyant** eklendi → karşılaştırma tablosu.

**Senaryo 3 — Kurumsal toplu satın alma:** 10 kategoriden 12 ürün (renk seçerek: Sarı, Yeşil), aynı ürün tekrar eklendi (adet 2'ye çıktı, satır tekrarlanmadı) → teklif sayfası 12 satır → adet 150'ye yazıldı, ok düğmesiyle 3'e çıkarıldı, bir ürün kaldırıldı → sayfa yenilendi: 11 satır ve adetler korundu, özet toplam doğru → talep metni (11 ürün, kod, renk, adet, mutlak ürün bağlantıları, toplam) → WhatsApp (`wa.me`) ve e-posta (`info@incloto.com`) bağlantıları doğru kodlanmış (firma adında `&`, `#` ve HTML denendi) → CSV (başlık + 11 ürün + toplam, tarihli dosya adı) → yazdırma görünümü. **Hiçbir mesaj gönderilmedi**; bağlantılar yalnızca oluşturulup içerikleri doğrulandı.

**Senaryo 4 — Eğitim talebi:** ana sayfa "Eğitim ve Danışmanlığı Keşfet" → eğitim sayfası → form (firma, yetkili, telefon, katılımcı 24, ihtiyaçlar) → talep metni doğru başlık ve alanlarla oluştu.

**Senaryo 5 — Teknik destek:** ana sayfa "Hangi ekipmanı kilitlemek istiyorsunuz?" → Vana sekmesi → Vana Kilitleme kategorisi → teknik destek bağlantısı → İletişim formu **proje / teknik destek** türüyle açıldı; ürün detayındaki "teklif formu" bağlantısı formu **ürün** türü ve ürün adı dolu açtı.

## 3. Güvenlik ve gizlilik (üç tarayıcıda)

| Kontrol | Sonuç |
|---|---|
| Teklif formu, eğitim formu ve global aramaya `<img src=x onerror=…>` girildi | Çalışmadı; metin olarak gösterildi (yazdırma görünümünde dahil) |
| WhatsApp / e-posta bağlantılarında kullanıcı girdisi | `encodeURIComponent` ile kodlu; `&`, `#`, `<`, `"` bağlantıyı bozmuyor |
| CSV formül enjeksiyonu (`=HYPERLINK(…)`, `+1+1` ile başlayan veri) | Hücreler `'` ile başlatıldı; Excel'de formül çalışmaz |
| localStorage'da kişisel bilgi | Yok (yalnız ürün kimliği + adet, karşılaştırma kimlikleri, görünüm tercihi) |
| Bozuk localStorage (`{bozuk`, nesne, XSS kimlik, `q:"abc"`, `null`) | Sayfalar hatasız açıldı; geçersiz kayıtlar ayıklandı, kod çalışmadı |
| `target="_blank"` dış bağlantılar | Tamamında `rel="noopener"` |
| Sahte gönderim bildirimi | Yok ("gönderildi / başarıyla / talebiniz alındı" ifadesi yok) |
| Konsol / sayfa hatası | Yok |
| HTTP güvenlik başlıkları (canlı) | X-Content-Type-Options, Referrer-Policy, X-Frame-Options, Permissions-Policy mevcut |
| Demo ortamı arama motoru ayarı (canlı) | `x-robots-tag: noindex, nofollow`; `/robots.txt` demo sürümü; bilinmeyen adres → 404 |

## 4. Performans — Lighthouse 12 (canlı demo)

Koşullar: Lighthouse 12, Chrome başsız, varsayılan simüle ağ/CPU kısıtlaması (mobil: yavaş 4G + 4× CPU; masaüstü: `--preset=desktop`), her sayfa ve cihaz için **art arda 3 ölçüm**, başka iş yükü yokken. Tablo medyan değerleri gösterir.

| Sayfa | Cihaz | Performans (3 ölçüm) | Medyan | LCP | FCP | TBT | CLS | Erişilebilirlik | En iyi uyg. | Sayfa ağırlığı |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Ana sayfa | Mobil | 92 / 93 / 91 | **92** | 3.11 sn | 1.77 sn | 44 ms | 0.000 | 100 | 100 | 896 KiB |
| Ana sayfa | Masaüstü | 98 / 99 / 98 | **98** | 0.99 sn | 0.65 sn | 0 ms | 0.000 | 100 | 100 | 1034 KiB |
| Kategori (Emniyet Asma Kilitler) | Mobil | 95 / 98 / 92 | **95** | 2.11 sn | 1.13 sn | 183 ms | 0.000 | 100 | 100 | 402 KiB |
| Kategori (Emniyet Asma Kilitler) | Masaüstü | 100 / 100 / 100 | **100** | 0.55 sn | 0.34 sn | 0 ms | 0.036 | 100 | 100 | 377 KiB |
| Ürün detay | Mobil | 100 / 100 / 100 | **100** | 1.53 sn | 0.96 sn | 54 ms | 0.000 | 100 | 100 | 365 KiB |
| Ürün detay | Masaüstü | 100 / 100 / 100 | **100** | 0.43 sn | 0.31 sn | 0 ms | 0.000 | 100 | 100 | 362 KiB |
| Eğitim ve Danışmanlık | Mobil | 100 / 99 / 99 | **99** | 1.62 sn | 0.95 sn | 80 ms | 0.000 | 100 | 100 | 531 KiB |
| Eğitim ve Danışmanlık | Masaüstü | 100 / 100 / 100 | **100** | 0.47 sn | 0.31 sn | 0 ms | 0.001 | 100 | 100 | 567 KiB |
| İletişim | Mobil | 100 / 97 / 99 | **99** | 2.00 sn | 0.98 sn | 56 ms | 0.000 | 100 | 100 | 396 KiB |
| İletişim | Masaüstü | 100 / 100 / 100 | **100** | 0.47 sn | 0.28 sn | 0 ms | 0.000 | 100 | 100 | 384 KiB |
| Ürünler | Mobil | 99 / 100 / 100 | **100** | 1.46 sn | 0.95 sn | 75 ms | 0.000 | 100 | 100 | 469 KiB |
| Ürünler | Masaüstü | 100 / 100 / 100 | **100** | 0.37 sn | 0.32 sn | 0 ms | 0.000 | 100 | 100 | 764 KiB |
| Kurumsal | Mobil | 99 / 99 / 100 | **99** | 1.79 sn | 1.37 sn | 0 ms | 0.000 | 100 | 100 | 404 KiB |
| Kurumsal | Masaüstü | 100 / 100 / 100 | **100** | 0.46 sn | 0.30 sn | 0 ms | 0.001 | 100 | 100 | 433 KiB |

**SEO puanı:** demo adresinde tüm sayfalarda **69**. Tek başarısız denetim `is-crawlable`'dır — demo bilinçli olarak `noindex` gönderir. Aynı sayfalar `noindex` başlığı olmadan (yerel sunucu) ölçüldüğünde SEO **100** (ana sayfa, kategori, ürün detay). Gerçek alan adında `noindex` gönderilmez.

**Hedeflerle karşılaştırma**

| Hedef | Sonuç |
|---|---|
| Mobil performans mümkünse 90+ | ✅ 7 sayfanın hepsinde medyan 92–100 (ana sayfa 92; tek tek ölçümlerde 91–93) |
| Masaüstü performans 95+ | ✅ 98–100 |
| Mobil LCP mümkünse ≤ 2,5 sn | ⚠️ 6 sayfada ✅ (1,46–2,11 sn); **ana sayfada 3,11 sn — hedefe ulaşılamadı** (bkz. aşağı) |
| CLS 0'a yakın | ✅ 0–0,036 (hepsi "iyi" eşiği 0,1'in altında) |
| Erişilebilirlik 95+ | ✅ 100 (tüm sayfalar) |
| SEO 95+ | ✅ gerçek alan adı koşulunda 100; demo'da bilinçli noindex nedeniyle 69 |

Ana sayfa mobil LCP öğesi hero'nun arka plan görselidir (26 KB). Kalan süre büyük ölçüde sayfanın ilk çiziminden (yaklaşık 1.300 öğeli uzun ana sayfa) ve simüle edilen 600 ms sunucu yanıtından gelir. `content-visibility` ile ekran dışı bölümlerin çizimini geciktirme denendi; çizim süresini azalttı fakat sayfa yüksekliğini kaydırırken değiştirdiği (kaydırma çubuğu ve çapa bağlantılarında sıçrama) için **uygulanmadı**. Ölçümler arası değişkenlik: bu aşamadaki son değişikliklerden sonra ana sayfa mobil puanı farklı oturumlarda 91–94 arasında ölçüldü; diğer iş yükleriyle aynı anda yapılan ölçümler geçersiz sayılıp tekrarlandı.

Önceki (Aşama 5) ölçümle karşılaştırma — ana sayfa mobil: performans 88 → **92**, FCP 2,0 → **1,8 sn**, LCP 3,7 → **3,1 sn**; sayfayı bekleten CSS 30,0 KB → **18,2 KB** (sıkıştırılmış aktarım; ürün detayında 13,0 KB, katalogda 14,9 KB).

## 5. Veri denetimi uyarıları (hata değil, müşteri içeriği bekleniyor)

| Uyarı | Ürün sayısı |
|---|---:|
| Doğrulanması gereken kod (yalnız görsel dosya adından; sitede gizli) | 11 |
| Ürün kodu yok | 8 |
| Ürün kodu kaynak seri tablosunda geçmiyor | 8 |
| Standart dışı kod biçimi (kaynakta böyle yazılı) | 6 |
| Aynı kodu paylaşan ürün | 2 |
| Aynı adı taşıyan farklı ürün | 17 (8 grup) |
| Düşük çözünürlüklü görsel (< 600 px) | 97 |
| Yapılandırılmış teknik değer yok | 93 |
| Açıklama / özellik metni yok | 1 |

Ayrıntı: `MUSTERIDEN-ISTENECEK-MATERYALLER.md` ve `URUN-VERI-EKSIKLERI.csv`.

## 6. Tarayıcı kapsamı

| Tarayıcı | Nasıl test edildi | Sonuç |
|---|---|---|
| Chrome / Chromium | Playwright + Chrome; masaüstü (1440) ve mobil emülasyon (390, dokunmatik) | 62/62 + tüm regresyon testleri |
| Firefox | Playwright Firefox; masaüstü ve 390 px mobil görünüm | 62/62 |
| Safari (WebKit motoru) | Playwright WebKit 26.6; masaüstü ve iPhone benzeri mobil emülasyon | 62/62 |
| Edge | Test edilmedi (Chromium tabanlı; Chrome sonuçlarıyla aynı motor) | — |

WebKit sonuçları Safari motorunu temsil eder; **gerçek iPhone / iPad Safari'de test yapılmadı**.

## 7. Gerçekleştirilemeyen / elle yapılması gereken kontroller

1. Gerçek iPhone (iOS Safari) ve Android (Chrome) cihazda dokunma, klavye ve kaydırma davranışı.
2. Ekran okuyucu ile gezinme (VoiceOver, NVDA, TalkBack). Otomatik erişilebilirlik denetimi (Lighthouse/axe) 100 ve klavye erişimi testlerde doğrulandı; gerçek ekran okuyucu oturumu yapılmadı.
3. WhatsApp ve e-posta bağlantılarının gerçekten mesaj göndermesi — **bilinçli olarak yapılmadı** (gerçek müşteriye test mesajı gönderilmez); yalnız bağlantı içerikleri doğrulandı.
4. Yazdırma çıktısının fiziksel yazıcıda görünümü (PDF olarak doğrulandı).
5. Google Zengin Sonuçlar Testi / Search Console — dış hizmet; gerçek alan adı bağlandıktan sonra yapılmalı.
6. Gerçek alan adı (www.incloto.com) üzerinde başlıklar, robots ve yönlendirmeler — alan adı henüz bağlanmadı.

## 8. Testleri tekrar çalıştırma

Test betikleri proje dışında (Playwright, Python) tutuldu; çalıştırma için `pip install playwright` ve `python3 -m playwright install`. Veri denetimi depoda: `python3 tools/audit_catalog.py`.
