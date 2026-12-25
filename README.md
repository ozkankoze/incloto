# İNC Loto – incloto.com

Etiketleme kilitleme (EKED / LOTO) ekipmanları sitesi. Statik HTML/CSS/JS, derleme gerektirmez.

- Sayfalar: `index.html`, `urunler.html`, 10 ürün grubu sayfası, `egitim-ve-danismanlik.html`, `kurumsal.html`, `iletisim.html`
- Tasarım sistemi: `assets/css/style.css` (token'lar, tipografi, butonlar, formlar, header, mega menü, arama, footer)
- Script: `assets/js/main.js` · Arama verisi: `assets/data/products.json` · Görseller: `assets/img/`
- Ortak parçalar: `python3 tools/chrome.py` header, mega menü, arama paneli ve footer'ı 15 sayfaya uygular, arama verisini yeniden üretir.
- Yayın: Vercel (Framework: Other, build komutu yok). `tools/` klasörü `.vercelignore` ile yayına çıkmaz.

Web Tasarım: [Medya333](https://www.medya333.com/)
