#!/usr/bin/env python3
"""İNC Loto — ortak site parçaları (header, mega menü, arama, footer).

Çalıştırınca:
  * urunler.html ve kategori sayfalarından kategori / ürün verisini okur,
  * assets/data/products.json dosyasını (global arama verisi) üretir,
  * her ürün kartına kalıcı bir id (#u-...) verir,
  * 15 sayfanın <body> ile <main id="icerik"> arasını yeni header ile,
    </main> ile </body> arasını yeni footer ile değiştirir.
Sayfaların ana içeriğine (main) dokunmaz; tekrar çalıştırmak güvenlidir.
Kullanım:  python3 tools/chrome.py
"""
import html, json, re, pathlib, unicodedata
from urllib.parse import quote

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEL_H, TEL = '0 (551) 942 62 12', '+905519426212'
WA = 'https://wa.me/905519426212'
MAIL = 'info@incloto.com'
ADDR = 'Örnek Mah. Şehit Cahar Dudayev Cad. No:28 K:4 D:5 Ataşehir / İstanbul'
MAPS = 'https://www.google.com/maps/search/?api=1&query=' + quote('Şehit Cahar Dudayev Cad. No:28 Ataşehir İstanbul')
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@600;700;800&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">'
e = html.escape

I = {
 'phone': '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2Z"/></svg>',
 'mail': '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/></svg>',
 'pin': '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>',
 'wa': '<svg class="ico" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.8 11.9 11.9 0 0 0 4.6 4c1.7.7 2.4.8 3.2.7.5-.1 1.5-.6 1.8-1.2.2-.6.2-1.1.1-1.2l-.5-.3Z"/></svg>',
 'headset': '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 18v-6a9 9 0 0 1 18 0v6"/><path d="M21 19a2 2 0 0 1-2 2h-1v-6h3zM3 19a2 2 0 0 0 2 2h1v-6H3z"/></svg>',
 'search': '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/></svg>',
 'menu': '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
 'close': '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>',
 'chev': '<svg class="chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>',
 'arrow': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
}

def slug(s):
    s = s.replace('İ', 'i').replace('I', 'ı').lower()
    for a, b in (('ı', 'i'), ('ğ', 'g'), ('ü', 'u'), ('ş', 's'), ('ö', 'o'), ('ç', 'c')):
        s = s.replace(a, b)
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:70]

# ---------- 1. Veri: kategoriler ----------
uru = (ROOT / 'urunler.html').read_text(encoding='utf-8')
CATS = []
for m in re.finditer(r'<a class="ccat" href="([^"]+)"><span class="pic"><img src="([^"]+)" alt="[^"]*"[^>]*></span><span class="ccat-body"><b>([^<]+)</b>.*?<em>(\d+) ürün', uru, re.S):
    CATS.append({'page': m.group(1), 'img': m.group(2), 'n': html.unescape(m.group(3)), 'count': int(m.group(4))})
assert len(CATS) == 10, f'kategori sayısı {len(CATS)}'
CAT_PAGES = {c['page'] for c in CATS}

# ---------- 2. Veri: ürünler (+ kalıcı id) ----------
items = []
art_re = re.compile(r'<article class="prod"( id="[^"]*")? data-q="([^"]*)"><div class="pimg"><img src="([^"]+)" alt="([^"]*)"[^>]*></div><h3>([^<]*)</h3>')
for ci, c in enumerate(CATS):
    path = ROOT / c['page']
    src = path.read_text(encoding='utf-8')
    used = set()
    def add_id(m):
        name = html.unescape(m.group(5))
        base = 'u-' + slug(name)
        pid, k = base, 2
        while pid in used:
            pid, k = f'{base}-{k}', k + 1
        used.add(pid)
        code = re.search(r'\b((?:LS|BD)-[A-Z0-9]+(?:-[A-Z0-9]+)*)', name)
        items.append({'n': name, 'c': ci, 'id': pid, 'img': m.group(3), 'code': code.group(1) if code else ''})
        return f'<article class="prod" id="{pid}" data-q="{m.group(2)}"><div class="pimg"><img src="{m.group(3)}" alt="{m.group(4)}"' + m.group(0)[m.group(0).index('"', m.group(0).index('alt="') + 5) + 1:]
    src = art_re.sub(add_id, src)
    path.write_text(src, encoding='utf-8')
assert len(items) == sum(c['count'] for c in CATS), (len(items), sum(c['count'] for c in CATS))
data = {'cats': [{'n': c['n'], 'p': c['page'], 'img': c['img'], 'count': c['count']} for c in CATS],
        'items': items}
(ROOT / 'assets/data').mkdir(parents=True, exist_ok=True)
(ROOT / 'assets/data/products.json').write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
TOTAL = len(items)

# ---------- 3. Header ----------
NAV = [('index.html', 'Ana Sayfa'), ('urunler.html', 'Ürünler'), ('egitim-ve-danismanlik.html', 'Eğitim ve Danışmanlık'),
       ('kurumsal.html', 'Kurumsal'), ('iletisim.html', 'İletişim')]

def section_of(page):
    if page == 'urunler.html' or page in CAT_PAGES:
        return 'urunler.html'
    return page

def header(page):
    sec = section_of(page)
    cur = lambda h: ' aria-current="page"' if h == page else ''
    links = []
    for h, t in NAV:
        if h == 'urunler.html':
            links.append(f'<button class="mm-trigger{" is-current" if sec == h else ""}" type="button" aria-expanded="false" aria-controls="mega">{t} {I["chev"]}</button>')
        else:
            links.append(f'<a href="{h}"{cur(h)}>{t}</a>')
    mega_items = ''.join(
        f'<a class="mega-item" href="{c["page"]}"{cur(c["page"])}><img src="{c["img"]}" alt="" width="56" height="56" loading="lazy"><span><b>{e(c["n"])}</b><small>{c["count"]} ürün</small></span></a>'
        for c in CATS)
    m_items = ''.join(
        f'<a href="{c["page"]}"><img src="{c["img"]}" alt="" width="44" height="44" loading="lazy"><span>{e(c["n"])}</span><small>{c["count"]}</small></a>'
        for c in CATS)
    m_links = ''.join(f'<a href="{h}"{cur(h)}>{t}</a>' for h, t in NAV if h != 'urunler.html')
    support = WA + '?text=' + quote('Merhaba, ürünleriniz hakkında teknik destek almak istiyorum.')
    return f'''<a class="skip" href="#icerik">İçeriğe geç</a>
<div class="topbar"><div class="wrap">
  <div class="topbar-l"><a href="tel:{TEL}">{I["phone"]}{TEL_H}</a><span class="tb-sep" aria-hidden="true"></span><a class="tb-mail" href="mailto:{MAIL}">{I["mail"]}{MAIL}</a></div>
  <div class="topbar-r"><a href="{support}">{I["headset"]}Teknik destek</a></div>
</div></div>
<header class="site-header" id="site-header">
  <div class="wrap hdr">
    <a class="logo" href="index.html" aria-label="İNC Loto Ekipmanları ana sayfa"><img src="assets/img/logo.png" alt="İNC Loto Ekipmanları" width="343" height="112"></a>
    <nav class="mainnav" aria-label="Ana menü">{''.join(links[:1])}{links[1]}{''.join(links[2:])}</nav>
    <div class="hdr-actions">
      <button class="icon-btn" type="button" data-search-open aria-label="Ürün ara" aria-controls="search-panel" aria-expanded="false">{I["search"]}</button>
      <a class="btn btn-red btn-quote" href="iletisim.html#teklif">Teklif Al</a>
      <button class="icon-btn menu-toggle" type="button" aria-label="Menüyü aç" aria-controls="mnav" aria-expanded="false">{I["menu"]}</button>
    </div>
  </div>
  <div class="mega" id="mega" role="region" aria-label="Ürün grupları">
    <div class="wrap mega-inner">
      <div>
        <div class="mega-head"><span class="eyebrow">Ürün grupları</span><span class="eyebrow">{TOTAL} ürün · 10 grup</span></div>
        <div class="mega-grid">{mega_items}</div>
      </div>
      <a class="mega-promo" href="urunler.html">
        <img src="assets/img/kapak-lockout-istasyon-canta.jpg" alt="" width="600" height="600" loading="lazy">
        <span class="eyebrow">Ürün kataloğu</span>
        <strong>Asma kilitten istasyona, tüm ekipman tek yerde.</strong>
        <span>10 grupta {TOTAL} ürünü inceleyin</span>
      </a>
      <div class="mega-foot">
        <nav aria-label="Ürün kısayolları"><a class="link-arrow" href="urunler.html">Tüm Ürünleri Keşfet {I["arrow"]}</a><a class="link-arrow" href="iletisim.html?konu={quote('Ürün seçiminde yardım')}#teklif">Ürün Seçiminde Yardım Al {I["arrow"]}</a></nav>
        <small>Fiyat ve stok bilgisi: {TEL_H}</small>
      </div>
    </div>
  </div>
</header>
<div class="search-panel" id="search-panel" role="dialog" aria-modal="true" aria-label="Ürün arama" hidden>
  <div class="search-box">
    <div class="search-field">{I["search"]}<label class="sr" for="site-search">Ürün, kategori veya ürün kodu ara</label><input id="site-search" type="search" autocomplete="off" spellcheck="false" placeholder="Ürün, kategori veya kod ara (ör. vana, LS-X07UN)" aria-controls="search-results"><kbd>Esc</kbd><button class="icon-btn" type="button" data-search-close aria-label="Aramayı kapat">{I["close"]}</button></div>
    <div class="search-meta" aria-live="polite"><span data-search-count>{TOTAL} ürün içinde arayın</span><span>↑ ↓ seç · Enter aç</span></div>
    <div class="search-cats" data-search-cats></div>
    <ul class="search-results" id="search-results" role="listbox" aria-label="Arama sonuçları"></ul>
  </div>
</div>
<div class="mnav" id="mnav" aria-hidden="true">
  <div class="mnav-backdrop" data-mnav-close></div>
  <div class="mnav-panel" role="dialog" aria-modal="true" aria-label="Menü">
    <div class="mnav-head"><img src="assets/img/logo.png" alt="İNC Loto Ekipmanları" width="343" height="112"><button class="icon-btn" type="button" data-mnav-close aria-label="Menüyü kapat">{I["close"]}</button></div>
    <div class="mnav-body">
      <a href="index.html"{cur("index.html")}>Ana Sayfa</a>
      <div class="mnav-acc"><button type="button" aria-expanded="{"true" if sec == "urunler.html" else "false"}" aria-controls="mnav-cats">Ürünler {I["chev"]}</button>
        <div class="mnav-cats" id="mnav-cats"{"" if sec == "urunler.html" else " hidden"}>{m_items}<a class="all" href="urunler.html">Tüm ürün grupları →</a></div></div>
      {m_links.replace('<a href="index.html" aria-current="page">Ana Sayfa</a>', '').replace('<a href="index.html">Ana Sayfa</a>', '')}
    </div>
    <div class="mnav-foot">
      <a class="btn btn-red" href="iletisim.html#teklif">Teklif Al</a>
      <a class="btn btn-white" href="{WA}">{I["wa"]} WhatsApp'tan yazın</a>
      <div class="mnav-contact"><a href="tel:{TEL}">{TEL_H}</a><a href="mailto:{MAIL}">{MAIL}</a></div>
    </div>
  </div>
</div>
'''

# ---------- 4. Footer ----------
def footer():
    cats = ''.join(f'<li><a href="{c["page"]}">{e(c["n"])}</a></li>' for c in CATS)
    return f'''<section class="footer-cta" aria-labelledby="fcta-title"><div class="wrap">
  <div><h2 id="fcta-title">Tesisiniz için doğru kilitleme çözümünü birlikte belirleyelim.</h2><p>Makinelerinizi ve kilitleme noktalarınızı paylaşın; uygun ekipmanı ve fiyatı aynı gün iletelim.</p></div>
  <div class="ctas"><a class="btn btn-dark btn-lg" href="iletisim.html#teklif">Teklif Al {I["arrow"]}</a><a class="btn btn-outline-light btn-lg" href="{WA}">{I["wa"]} Uzman Ekibimize Ulaşın</a></div>
</div></section>
<footer class="site-footer">
  <div class="wrap foot-main">
    <div class="foot-brand">
      <a href="index.html" aria-label="İNC Loto ana sayfa"><img src="assets/img/logo-light.png" alt="İNC Loto Ekipmanları" width="343" height="112" loading="lazy"></a>
      <p>İNC Loto Ekipmanları; endüstride faaliyet gösteren işletmelere sertifikalı etiketleme kilitleme (EKED / LOTO) ekipmanları, eğitim ve danışmanlık sunar.</p>
    </div>
    <nav class="foot-col foot-cats" aria-label="Ürün grupları"><h3>Ürün grupları</h3><ul>{cats}</ul></nav>
    <nav class="foot-col" aria-label="Kurumsal"><h3>Kurumsal</h3><ul><li><a href="kurumsal.html">Kurumsal</a></li><li><a href="egitim-ve-danismanlik.html">Eğitim ve Danışmanlık</a></li><li><a href="urunler.html">Ürünler</a></li><li><a href="iletisim.html">İletişim</a></li></ul></nav>
    <div class="foot-col foot-contact"><h3>İletişim</h3><ul>
      <li>{I["phone"]}<a href="tel:{TEL}">{TEL_H}</a></li>
      <li>{I["wa"]}<a href="{WA}">WhatsApp: {TEL_H}</a></li>
      <li>{I["mail"]}<a href="mailto:{MAIL}">{MAIL}</a></li>
      <li>{I["pin"]}<span>{ADDR}<br><a class="map" href="{MAPS}">Haritada aç →</a></span></li>
    </ul></div>
  </div>
  <div class="foot-bottom"><div class="wrap">
    <span>© <span data-year>2026</span> İNC Loto Ekipmanları. Tüm hakları saklıdır.</span>
    <a href="https://www.medya333.com/">Web Tasarım: Medya333</a>
  </div></div>
</footer>
<a class="wa-float" href="{WA}" aria-label="WhatsApp'tan yazın">{I["wa"]}</a>
<script src="assets/js/main.js"></script>
'''

# ---------- 5. Sayfalara uygula ----------
GENERIC_CTA = re.compile(r'<section class="band"><div class="wrap"><div class="cta">\s*<div><h2>Kaç noktayı kilitleyeceksiniz\?</h2>.*?</div></div></section>\s*', re.S)
pages = sorted(p.name for p in ROOT.glob('*.html'))
for name in pages:
    p = ROOT / name
    s = p.read_text(encoding='utf-8')
    s = re.sub(r'<link href="https://fonts\.googleapis\.com/css2\?[^"]*" rel="stylesheet">', FONTS, s, count=1)
    a = s.index('<body>') + len('<body>')
    b = s.index('<main id="icerik">')
    s = s[:a] + '\n' + header(name) + s[b:]
    s = GENERIC_CTA.sub('', s)
    a = s.index('</main>') + len('</main>')
    b = s.index('</body>')
    s = s[:a] + '\n' + footer() + s[b:]
    p.write_text(s, encoding='utf-8')
print(f'{len(pages)} sayfa güncellendi · {len(CATS)} kategori · {TOTAL} ürün')
