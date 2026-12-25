# Yayın Öncesi Kontrol Listesi — İNC Loto V2 → incloto.com

Demo: https://incloto.vercel.app · Gerçek alan adı: **www.incloto.com** (henüz bağlanmadı)
İşaretler: ✅ demo üzerinde tamamlandı · ⬜ gerçek yayından önce yapılacak · 👤 müşteri onayı / materyali gerekli

## A. İçerik ve onaylar
- ⬜👤 KVKK aydınlatma metni eklendi ve formlardan bağlantı verildi (metin hukuk biriminden gelmeli; uydurulmayacak)
- ⬜👤 Referans logolarının kullanım izni alındı → `tools/refs.json` içinde onaylananlar `"onay": true` (şu an hepsi gizli)
- ⬜👤 Doğrulanacak 11 ürün kodu, kodsuz 8 ürün, tabloyla uyuşmayan 8 kod netleştirildi (`MUSTERIDEN-ISTENECEK-MATERYALLER.md` §3)
- ⬜👤 Gerçek firma / ekip / depo / eğitim fotoğrafları geldi ve "Temsili görsel" etiketleri buna göre güncellendi
- ⬜👤 Sertifika, OEM kapsamı, teslim süresi bilgileri — yalnızca belgeli olanlar eklendi
- ⬜👤 Eğitim ve EKED içerikleri uzman tarafından onaylandı
- ⬜👤 Adres, telefon, e-posta, WhatsApp hattı son kez teyit edildi
- ✅ Doğrulanmamış iddialar kaldırıldı ("sertifikalı", "stoktan hemen teslim", "aynı gün")
- ✅ Yapılandırılmış veride fiyat / stok / puan / yorum yok

## B. Alan adı ve SEO (geçiş günü)
- ⬜ `tools/build_pages.py` → `SITE` = `https://www.incloto.com` (varsayılan zaten bu; değişirse `SITE_URL=` ile derleyin)
- ⬜ `robots-site.txt` → `Sitemap: https://www.incloto.com/sitemap.xml` satırı doğru
- ⬜👤 Vercel → incloto → Settings › Domains: `www.incloto.com` (+ `incloto.com` → www yönlendirmesi) eklendi, DNS kayıtları girildi — **ayrı onayla**
- ⬜ SSL sertifikası aktif (Vercel otomatik), `http://` → `https://` yönleniyor
- ⬜ `curl -I https://www.incloto.com/` → `x-robots-tag` başlığı **yok**
- ⬜ `https://www.incloto.com/robots.txt` → `Allow: /` + sitemap satırı
- ⬜ `https://incloto.vercel.app/` hâlâ `x-robots-tag: noindex, nofollow` gönderiyor (demo indekslenmez)
- ⬜ Eski adresler 301 ile yönleniyor: `/tr/urun/<slug>`, `/tr/urunler/eku/<kategori>`, `/tr/urunler`, `/tr/iletisim`, `/tr/egitim-ve-danismanlik` (eski sitede başka adresler varsa — ör. `/tr/kurumsal`, `/tr/referanslar` — listeye eklenmeli)
- ⬜ Google Search Console: alan adı doğrulandı, `sitemap.xml` (221 adres) gönderildi
- ⬜ Paylaşım önizlemesi (Open Graph) WhatsApp / LinkedIn'de kontrol edildi
- ✅ Her sayfada benzersiz title, meta description, tek H1, canonical, Open Graph
- ✅ Teklif listesi, karşılaştırma ve 404 sayfaları `noindex`, sitemap dışında
- ✅ Product + BreadcrumbList (ürün), Organization + WebSite (ana sayfa), FAQPage (eğitim) yapılandırılmış verisi geçerli JSON

## C. İşlev kontrolü (yayından hemen sonra, canlı adreste)
- ⬜ Global arama (başlıktaki büyüteç) ürün adı ve kodla sonuç veriyor
- ⬜ Bir kategoride filtre + renk seçimi → doğru varyant görseli/kodu/bağlantısı
- ⬜ Ürün detayında renk değiştirme, adet, "Teklif Listesine Ekle"
- ⬜ Teklif listesi: adet değiştir, kaldır, yenile; talep metni, CSV, yazdırma; WhatsApp ve e-posta bağlantıları **gerçek müşteriye gönderilmeden** açılıyor
- ⬜ Karşılaştırma (2–4 ürün)
- ⬜ İletişim ve Eğitim talep formları talep metnini doğru türde oluşturuyor
- ⬜ Harita "Haritayı yükle" ile açılıyor
- ⬜ 404 sayfası (ör. `/olmayan-sayfa`) markalı sayfayı gösteriyor
- ⬜ Telefon (`tel:`) ve WhatsApp bağlantıları mobilde doğru numarayı açıyor

## D. Performans ve kalite
- ✅ Lighthouse (demo, Aralık 2026, 3'er ölçüm medyanı) — ayrıntı `TEST-RAPORU.md`
- ⬜ Gerçek alan adında Lighthouse mobil/masaüstü tekrar ölçüldü (SEO puanı demo'daki noindex nedeniyle düşüktür; gerçek alan adında 100 beklenir)
- ✅ 320–1920 px arası 7 genişlikte yatay taşma yok
- ✅ Chromium, Firefox, WebKit (Safari motoru) temel işlev testleri
- ⬜👤 Gerçek iPhone (Safari) ve Android (Chrome) cihazda son göz kontrolü

## E. Güvenlik ve gizlilik
- ✅ Formlar sunucuya veri göndermiyor; sahte "gönderildi" bildirimi yok
- ✅ localStorage'da kişisel bilgi yok (yalnız ürün kimliği + adet, karşılaştırma kimlikleri, görünüm tercihi)
- ✅ Kullanıcı girdileri HTML olarak çalıştırılmıyor; WhatsApp / e-posta bağlantıları kodlanıyor; CSV formül enjeksiyonu engelli
- ✅ Güvenlik başlıkları: X-Content-Type-Options, Referrer-Policy, X-Frame-Options, Permissions-Policy
- ⬜ (İsteğe bağlı) Content-Security-Policy başlığı — Google Fonts, Google Maps ve wa.me için izin listesiyle

## F. Geri dönüş planı
- Vercel → Deployments → son sağlam yayın → **Promote to Production / Instant Rollback** (saniyeler)
- Kalıcı düzeltme: `git revert <commit>` → `git push origin main`
- Alan adı geçişi sorun çıkarırsa: Vercel Domains'ten alan adını kaldırıp DNS'i eski sunucuya geri yönlendirin (eski sitenin DNS değerlerini geçişten önce not edin).
