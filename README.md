# İNC Loto – incloto.com

Etiketleme kilitleme (EKED / LOTO) ekipmanları sitesi. Statik HTML/CSS/JS, derleme gerektirmez.

- Sayfalar: `index.html`, `urunler.html`, 10 ürün grubu sayfası, `egitim-ve-danismanlik.html`, `kurumsal.html`, `iletisim.html`
- Tasarım sistemi: `assets/css/style.css` (token'lar, tipografi, butonlar, formlar, header, mega menü, arama, footer)
- Script: `assets/js/main.js` · Arama verisi: `assets/data/products.json` · Görseller: `assets/img/`
- Ortak parçalar: `python3 tools/shell.py` header, mega menü, arama paneli ve footer'ı 15 sayfaya uygular, arama verisini yeniden üretir.
- Yayın: Vercel (Framework: Other, build komutu yok). `tools/` klasörü `.vercelignore` ile yayına çıkmaz.

Web Tasarım: [Medya333](https://www.medya333.com/)

## Katalog (Aşama 2)

Tek veri kaynağı `tools/catalog.json`. Yeniden üretmek için:

```
python3 tools/source_fetch_list.py      # incloto.com ürün listesi (isteğe bağlı)
python3 tools/source_extract.py         # kaynak sayfalardan doğrulanmış veriler
python3 tools/build_catalog.py          # catalog.json + WebP görseller (assets/img/p)
python3 tools/build_attributes.py       # kategori filtreleri (yalnız ürün adı / teknik satırlardan)
python3 tools/build_pages.py            # urunler.html, 10 kategori, urun/*.html, arama verisi, sitemap
```

Eksik veri listesi: `tools/eksik-veri-raporu.json`. Ürün detay sayfaları `urun/<slug>.html`; eski `kategori.html#u-…` bağlantıları ilgili kartı ve rengi seçer.

## Aşama 3: filtre, karşılaştırma, teklif listesi

- Filtreler `catalog.json → filters` alanından üretilir; değerler ürün düzeyinde (`attrs`) tutulur, kart içinde eşleşen renk varyantı gösterilir. Filtreler URL'de (`?renk=mavi&cene-uzunlugu=38-mm`).
- Karşılaştırma (`karsilastir.html`) ve teklif listesi (`teklif-listesi.html`) `assets/data/products.json` verisini kullanır; seçimler tarayıcıda (localStorage: `inc-karsilastir-v1`, `inc-teklif-v1`) saklanır. Form bilgileri saklanmaz, sunucuya gönderim yoktur; talep WhatsApp / e-posta ile kullanıcı tarafından gönderilir.

## Aşama 4: kurumsal iç sayfalar

- `tools/corporate.py` Eğitim ve Danışmanlık, Kurumsal ve İletişim sayfalarını üretir (build_pages.py içinden çağrılır). Sayılar `catalog.json`'dan hesaplanır.
- Temsili fotoğraflar: `tools/build_photos.py` (Pexels lisansı, kaynak listesi `tools/photo-credits.json`). Sayfada "Temsili görsel" etiketiyle gösterilir; İNC Loto'nun tesisi/çalışanı/eğitimi değildir.
- Referans logoları: incloto.com/tr/referanslar sayfasındakiler, `tools/build_refs.py`.
- Talep formları (İletişim + Eğitim) sunucuya göndermez; WhatsApp / e-posta / kopyala ile kullanıcı gönderir. Kişisel bilgiler saklanmaz.

## Aşama 5: ana sayfa

- `tools/home.py` ana sayfayı (index.html) üretir; tüm ürün bilgileri `catalog.json`'dan gelir.
- Ürün kesimleri: `tools/build_cutouts.py` (rembg ile yalnız beyaz zemin kaldırılır; ürün değiştirilmez) → `assets/img/cut/`.
- Footer'daki ortak teklif çağrısı sayfa bazında kapatılabilir: `page(..., cta=False)` (ana sayfa, Kurumsal, Eğitim, İletişim, Teklif listesi).
