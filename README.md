# İNC Loto – incloto.com (V2)

Etiketleme kilitleme (EKED / LOTO) ekipmanları sitesi. **Statik HTML/CSS/JS**; sunucu, veritabanı veya framework yoktur.
Sayfalar Python betikleriyle `tools/` klasöründen üretilir ve doğrudan Vercel'de yayınlanır.

- Canlı demo: https://incloto.vercel.app (arama motorlarına kapalı, bkz. *Gerçek alan adına geçiş*)
- Depo: `ozkankoze/incloto` · Vercel projesi: `incloto` (takım: 333)
- Web Tasarım: [Medya333](https://www.medya333.com/)

## İçindekiler
1. [Klasör yapısı](#1-klasör-yapısı)
2. [Gereksinimler ve derleme](#2-gereksinimler-ve-derleme)
3. [Ürün verisi (catalog.json)](#3-ürün-verisi-catalogjson)
4. [Yeni ürün ekleme](#4-yeni-ürün-ekleme)
5. [Mevcut ürünü güncelleme](#5-mevcut-ürünü-güncelleme)
6. [Ürün görselini değiştirme](#6-ürün-görselini-değiştirme)
7. [Teknik özellik ekleme](#7-teknik-özellik-ekleme)
8. [Yeni renk varyantı oluşturma](#8-yeni-renk-varyantı-oluşturma)
9. [Kategori filtrelerini güncelleme](#9-kategori-filtrelerini-güncelleme)
10. [SEO verilerini yeniden üretme](#10-seo-verilerini-yeniden-üretme)
11. [Gerçek alan adına geçiş](#11-gerçek-alan-adına-geçiş)
12. [Vercel'e yayınlama](#12-vercele-yayınlama)
13. [Hatalı yayında önceki sürüme dönme](#13-hatalı-yayında-önceki-sürüme-dönme)
14. [Onaya bağlı içerikler](#14-onaya-bağlı-içerikler)
15. [Teknik notlar](#15-teknik-notlar)

---

## 1. Klasör yapısı

| Yol | İçerik |
|---|---|
| `index.html`, `urunler.html`, 10 kategori sayfası, `urun/*.html` (206) | Üretilen sayfalar — **elle düzenlemeyin**, her derlemede yeniden yazılır |
| `egitim-ve-danismanlik.html`, `kurumsal.html`, `iletisim.html` | Üretilen kurumsal sayfalar |
| `teklif-listesi.html`, `karsilastir.html`, `404.html` | Araç sayfaları (arama motorlarına kapalı) |
| `assets/css/style.css` | **Tek CSS kaynağı.** `*.min.css` dosyaları buradan üretilir |
| `assets/js/main.js` | **Tek JS kaynağı.** `main.min.js` buradan üretilir |
| `assets/data/products.json` | Global arama / teklif / karşılaştırma verisi (üretilir) |
| `assets/img/p/` | Ürün görselleri (`<ürün-id>-<n>-480.webp` / `-960.webp`) |
| `assets/img/cut/` | Ana sayfa hero ve istasyonu için zemin kaldırılmış ürün kesimleri |
| `assets/img/foto/` | Temsili fotoğraflar (Pexels lisanslı, sayfada "Temsili görsel" etiketli) |
| `tools/catalog.json` | **Merkezi ürün veri modeli** (tek veri kaynağı) |
| `tools/build_pages.py` | Tüm sayfaları, arama verisini, sitemap'i, `vercel.json`'u ve CSS/JS paketlerini üretir |
| `tools/home.py`, `tools/corporate.py`, `tools/shell.py` | Ana sayfa · kurumsal sayfalar · ortak header/footer |
| `tools/build_attributes.py` | Kategori filtre niteliklerini ürün adlarından/teknik satırlardan çıkarır |
| `tools/build_css.py` | Sayfa grubuna göre CSS paketleri |
| `tools/audit_catalog.py` | 206 ürünün otomatik veri denetimi |
| `tools/urun_gorseli.py` | Ürün görseli ekleme / değiştirme aracı |
| `tools/refs.json` | Referans logoları ve yayın onayı (`"onay"`) |
| `tools/build_catalog.py`, `source_*.py` | **Yalnız ilk taşıma içindir** (eski incloto.com'dan veri çekme). Çalıştırırsanız `catalog.json`'daki elle yapılan değişiklikler silinir. |

`tools/` ve `.md` dosyaları `.vercelignore` ile yayına çıkmaz.

## 2. Gereksinimler ve derleme

```bash
pip install pillow rcssmin rjsmin tinycss2          # bir kez
python3 tools/build_attributes.py                   # yalnız ürün adı / teknik satır / renk değiştiyse
python3 tools/build_pages.py                        # her değişiklikten sonra
python3 tools/audit_catalog.py                      # veri denetimi (hata varsa çıkış kodu 1)
```

Yerelde önizleme: `python3 -m http.server 8000` → http://localhost:8000

`build_pages.py` şunları yazar: 224 HTML sayfası, `assets/data/products.json`, `sitemap.xml`, `vercel.json`,
`assets/css/*.min.css`, `assets/js/main.min.js` ve sayfalardaki `?v=` sürüm parametreleri.

## 3. Ürün verisi (catalog.json)

`tools/catalog.json` içinde `categories`, `colors`, `families`, `products`, `filters` bulunur. Bir ürün:

```json
{
 "id": "38mm-celik-cene-emniyet-asma-kilit---mavi",     // benzersiz kimlik = URL adı; teklif/karşılaştırma bu kimliği saklar
 "slug": "38mm-celik-cene-emniyet-asma-kilit---mavi",   // id ile aynı
 "url": "urun/38mm-celik-cene-emniyet-asma-kilit---mavi.html",
 "cat": "emniyet-asma-kilitler",                         // categories[].id
 "order": 4,                                             // kategori içi sıra
 "name": "38mm Çelik Çene Emniyet Asma Kilit - Mavi",
 "base": "38mm Çelik Çene Emniyet Asma Kilit",           // renk hariç ad
 "colors": ["Mavi"],                                     // colors haritasındaki adlar
 "code": "LS-G03-BLUE",
 "code_source": "ürün sayfası",                          // "ürün sayfası" = doğrulanmış; "görsel dosya adı" = sitede GÖSTERİLMEZ; "" = kod yok
 "images": [{"sm": "assets/img/p/…-1-480.webp", "lg": "assets/img/p/…-1-960.webp", "w": 1172, "h": 2364}],
 "features": ["…"], "description": ["…"],                // madde ve paragraf metinleri
 "specs": [["Malzeme", "…"]],                            // teknik özellik satırları
 "tables": [[["ÜRÜN KODU", "Açıklama"], ["LS-G03", "…"]]],// kaynak seri tabloları
 "material": "", "dims": [],                             // karşılaştırma için (build_attributes üretir)
 "similar": ["…"], "family": "f-38mm-celik-cene-emniyet-asma-kilit",
 "attrs": {}, "legacy_ids": [], "lowres": [], "source_url": ""
}
```

> **Kural:** Ürün kodu, ölçü, sertifika, standart, stok, fiyat ve uyumluluk bilgisi yalnızca üreticiden/müşteriden
> gelen doğrulanmış kaynakla girilir. Bilinmeyen alan boş bırakılır; site bunu "Belirtilmemiş" veya
> "Ürün kodu için ekibimize danışın" olarak gösterir.

## 4. Yeni ürün ekleme

1. `tools/catalog.json → products` listesine yukarıdaki yapıda yeni bir kayıt ekleyin. `id` küçük harf, Türkçe karaktersiz, tireli olmalı ve başka üründe kullanılmamalı. `url` = `urun/<id>.html`, `order` kategorideki son sıradan büyük olsun.
2. Görselleri üretin: `python3 tools/urun_gorseli.py <id> foto1.jpg foto2.jpg`
3. Benzer ürünleri `similar` alanına kimlikleriyle yazın (isteğe bağlı).
4. `python3 tools/build_attributes.py && python3 tools/build_pages.py`
5. `python3 tools/audit_catalog.py` → 0 hata olmalı. Yerelde ürün sayfasını, kategoriyi ve global aramayı kontrol edin.
6. Yayınlayın (bölüm 12). Ürün sayısı ana sayfa, ürünler ve kurumsal sayfalarda otomatik güncellenir.

## 5. Mevcut ürünü güncelleme

`catalog.json`'da ilgili ürünün alanını değiştirin → `build_attributes.py` (ad, renk veya teknik satır değiştiyse) → `build_pages.py` → `audit_catalog.py`.
**`id`'yi değiştirmeyin**: kullanıcıların teklif/karşılaştırma listeleri ve dış bağlantılar bu kimliğe bağlıdır. Zorunluysa eski adresi `build_pages.py` içindeki `vc['redirects']` listesine yönlendirme olarak ekleyin.

## 6. Ürün görselini değiştirme

```bash
python3 tools/urun_gorseli.py <ürün-id> yeni-foto.jpg            # tüm görselleri değiştirir
python3 tools/urun_gorseli.py <ürün-id> --ekle ek-foto.jpg       # sona ekler
python3 tools/build_pages.py
```
Araç görseli kırpmaz/değiştirmez; beyaz kare zemine oranını koruyarak yerleştirir. 600 px'ten küçük kaynaklar `lowres` listesine yazılır.
Ürün ana sayfa hero'sunda veya istasyonda kullanılıyorsa kesimi de yenileyin: `pip install rembg onnxruntime scipy` → `python3 tools/build_cutouts.py <ürün-id>` (yalnız beyaz zemini kaldırır).
Kategori kapak görselleri: `assets/img/kapak-<kategori>.jpg` değiştirilip `python3 tools/build_covers.py` çalıştırılır.

## 7. Teknik özellik ekleme

- Tablo satırı olarak: `"specs": [["Malzeme", "Naylon gövde"], ["Çene çapı", "6 mm"]]` → ürün sayfasında "Teknik özellikler" tablosu.
- Madde olarak: `"features": ["…"]`; paragraf olarak: `"description": ["…"]`.
- Kaynak seri tablosu: `"tables": [[["ÜRÜN KODU", "Açıklama"], ["LS-…", "…"]]]`.
- Sonra `build_attributes.py` (karşılaştırma için `material` / `dims` ve filtreler yeniden çıkarılır) ve `build_pages.py`.

## 8. Yeni renk varyantı oluşturma

1. Yeni ürünü bölüm 4'teki gibi ekleyin; `base` aile adıyla aynı, `colors` tek renk, `name` = `base + " - " + renk`.
2. Renk `catalog.json → colors` haritasında yoksa ekleyin: `"Pembe": "#e45a9b"` (kart ve detaydaki renk düğmesinin rengi).
3. `families` içinde ilgili ailenin `members` listesine yeni kimliği ekleyin ve ürünün `family` alanına aile kimliğini yazın. Aile yoksa yeni aile oluşturun: `{"id": "f-<base-id>", "cat": "<kategori>", "name": "<base>", "members": ["…", "…"]}`.
4. `build_attributes.py` + `build_pages.py`. Kategori kartında yeni renk düğmesi, detay sayfasında renk seçimi ve "Renk" filtresi otomatik oluşur. `audit_catalog.py` aile içinde aynı rengin iki kez bulunmasını hata olarak raporlar.

## 9. Kategori filtrelerini güncelleme

Filtreler `tools/build_attributes.py` içindeki `RULES` sözlüğünden üretilir. Her kural yalnızca ürün adında veya teknik satırında **açıkça yazan** ifadeyi yakalar (tahmin yoktur):

```python
'emniyet-asma-kilitler': [
  ('cene-uzunlugu', 'Çene uzunluğu', [('25 mm', r'\b25 ?mm'), ('38 mm', r'\b38 ?mm'), ('76 mm', r'\b76 ?mm')]),
  ...
```
Yeni değer/grup ekleyip `build_attributes.py` + `build_pages.py` çalıştırın. Filtre adresleri `?<grup>=<değer-slug>` biçimindedir (ör. `emniyet-asma-kilitler.html?cene-uzunlugu=38-mm&renk=mavi`); ana sayfadaki keşif bölümü bu adreslere bağlanır — grup anahtarını değiştirirseniz `tools/home.py` içindeki bağlantıları da güncelleyin.

## 10. SEO verilerini yeniden üretme

`python3 tools/build_pages.py` her sayfanın title, meta description, canonical, Open Graph, `Product` / `BreadcrumbList` / `Organization` yapılandırılmış verisini, `sitemap.xml`'i ve eski incloto.com adres yönlendirmelerini (`vercel.json`) yeniden üretir.
- Yapılandırılmış veride fiyat, stok, puan, yorum **bulunmaz** (doğrulanmamış veri eklenmez). `sku` yalnız doğrulanmış kodlarda yazılır.
- `teklif-listesi.html`, `karsilastir.html`, `404.html` `noindex`'tir ve sitemap'te yoktur.

## 11. Gerçek alan adına geçiş

> DNS değişikliği ve alan adı bağlama **müşteri onayından sonra** yapılır.

1. Canonical / sitemap / Open Graph adresi varsayılan olarak `https://www.incloto.com`'dur. Başka bir adres kullanılacaksa: `SITE_URL=https://www.ornek.com python3 tools/build_pages.py`, ardından `robots-site.txt` içindeki `Sitemap:` satırını güncelleyin.
2. Vercel → `incloto` projesi → **Settings › Domains** → `www.incloto.com` ve `incloto.com` ekleyin (biri diğerine yönlensin). Vercel'in gösterdiği DNS kayıtlarını alan adı sağlayıcısında girin.
3. **Arama motoru ayarı otomatiktir:** `vercel.json`'daki kural yalnız `*.vercel.app` adreslerine `X-Robots-Tag: noindex, nofollow` başlığı ekler ve `/robots.txt` isteğini `robots-demo.txt`'ye yönlendirir. Gerçek alan adında bu başlık gönderilmez ve `robots-site.txt` (sitemap'li) sunulur. Ek işlem gerekmez.
4. Yayından sonra: `curl -I https://www.incloto.com/` çıktısında `x-robots-tag` **olmamalı**; `https://www.incloto.com/robots.txt` sitemap satırını göstermeli. Google Search Console'da alan adını doğrulayıp `sitemap.xml`'i gönderin.
5. Eski adresler (`/tr/urun/...`, `/tr/urunler/eku/...`, `/tr/iletisim`, `/tr/egitim-ve-danismanlik`) 301 ile yeni sayfalara yönlenir.

## 12. Vercel'e yayınlama

Proje GitHub'a bağlıdır; `main` dalına her `git push` otomatik yayın başlatır (Framework: Other, build komutu yok, çıktı klasörü kök).

```bash
python3 tools/build_pages.py && python3 tools/audit_catalog.py
git add -A && git commit -m "Ürün güncellemesi: …" && git push origin main
```
Yayın ~1 dakika sürer; durumu Vercel panosunda **Deployments** sekmesinden izleyin. CSS/JS dosyaları içerik özetli `?v=` parametresiyle çağrıldığı için tarayıcı önbelleği her yayında kendiliğinden yenilenir.

## 13. Hatalı yayında önceki sürüme dönme

- **En hızlı (Vercel):** Deployments → sorunsuz son yayın → `⋯` → **Promote to Production** (veya **Instant Rollback**). Site saniyeler içinde eski sürüme döner; Git geçmişi değişmez.
- **Kalıcı düzeltme (Git):** `git log --oneline` ile hatalı commit'i bulun → `git revert <commit>` → `git push origin main`. (Geçmişi silen `git reset --hard` + `push --force` kullanmayın.)
- Rollback sonrası `main` dalı hâlâ hatalı commit'i içerir; düzeltme push edilene kadar yeni push yapılmamalıdır.

## 14. Onaya bağlı içerikler

- **Referans logoları:** `tools/refs.json` içinde her logo `"onay": false` ile gizlidir. Müşteri kullanım iznini onayladığında ilgili kayıtlarda `"onay": true` yapıp `build_pages.py` çalıştırın; Kurumsal sayfadaki "Referanslar" bölümü yalnız onaylı logolarla otomatik görünür.
- **Temsili fotoğraflar:** `tools/photo-credits.json`; gerçek fotoğraflar geldiğinde `tools/source/photos/<kimlik>.jpg` olarak koyup `tools/build_photos.py` içindeki `NAMES` sözlüğünde ilgili satırın kimliğini ve açıklamasını güncelleyin, ardından `python3 tools/build_photos.py` çalıştırın (dosya adı aynı kaldığı için sayfalar değişmeden yeni fotoğrafı kullanır) ve "Temsili görsel" etiketini `tools/corporate.py` / `tools/home.py` içinde kaldırın.
- **KVKK aydınlatma metni:** henüz yok. Metin hukuk biriminden geldiğinde ayrı bir sayfa olarak eklenmeli ve formlara bağlantısı verilmelidir; metin uydurulmamalıdır.
- Ayrıntılı liste: `MUSTERIDEN-ISTENECEK-MATERYALLER.md`, `YAYIN-ONCESI-KONTROL-LISTESI.md`.

## 15. Teknik notlar

- **CSS paketleri:** `tools/build_css.py` `style.css`'teki kuralları sayfa grubuna göre ayırır (ana sayfa, katalog, ürün detay, kurumsal, araçlar). Bir sayfada veya `main.js`'te geçen sınıfı kullanan kurallar pakete girer. JS'te yeni bir sınıf adını birleştirerek üretiyorsanız (`'cols-' + n`) önek tırnak içinde yazılmalıdır; araç önekleri tanır.
- **Önbellek:** CSS/JS 1 yıl (`immutable`, sürüm parametreli), görseller 30 gün, `products.json` her istekte doğrulanır.
- **Tarayıcıda saklanan veriler (localStorage):** yalnızca `inc-teklif-v1` (ürün kimliği + adet), `inc-karsilastir-v1` (ürün kimlikleri), `inc-view` (liste/ızgara). Ad, telefon, e-posta, firma gibi kişisel bilgiler **saklanmaz**. Bozuk kayıtlar okunurken ayıklanır.
- **Formlar sunucuya göndermez:** talep metni hazırlanır; kullanıcı WhatsApp / e-posta / kopyala ile kendisi gönderir. Sahte "gönderildi" bildirimi yoktur. CSV çıktısında `= + - @` ile başlayan hücreler formül olarak çalışmaz.
- **Güvenlik başlıkları:** `X-Content-Type-Options`, `Referrer-Policy`, `X-Frame-Options`, `Permissions-Policy` (`vercel.json`).
- **Erişilebilirlik / hareket:** `prefers-reduced-motion` açıkken animasyonlar kapanır; tüm etkileşimler klavyeyle kullanılabilir.

### Aşama geçmişi
Aşama 1 tasarım sistemi + header/arama/footer · Aşama 2 katalog (206 ürün) · Aşama 3 filtre/karşılaştırma/teklif listesi · Aşama 4 Eğitim, Kurumsal, İletişim · Aşama 5 ana sayfa · Aşama 6 kalite kontrolü, performans, SEO ortam ayarı, bakım belgeleri.
