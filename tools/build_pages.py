#!/usr/bin/env python3
"""Statik katalog sayfalarını üretir (Aşama 2).

Girdi : tools/catalog.json (tek veri kaynağı)
Üretir: urunler.html, 10 kategori sayfası, urun/<slug>.html (206 ürün detay sayfası),
        assets/data/products.json (global arama), sitemap.xml, vercel.json yönlendirmeleri.
Ayrıca ana sayfa, kurumsal, eğitim ve iletişim sayfalarına ortak kabuğu (header/footer) uygular.
Kullanım: python3 tools/build_catalog.py && python3 tools/build_pages.py
"""
import html, json, re, pathlib, importlib.util
from urllib.parse import quote

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('shell', ROOT / 'tools/shell.py')
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
spec2 = importlib.util.spec_from_file_location("build_css", ROOT / "tools/build_css.py")
CSSB = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(CSSB)
C = S.CATALOG
import os
SITE = os.environ.get('SITE_URL', 'https://www.incloto.com').rstrip('/')  # gerçek alan adı; README › Gerçek alan adına geçiş
WA, TEL, TEL_H, MAIL = S.WA, S.TEL, S.TEL_H, S.MAIL
I = S.I
e = html.escape

CODE_HINTS = []
for _p in C['products']:
    if _p.get('code_source') == 'görsel dosya adı':  # yalnız görsel dosya adından çıkan kod doğrulanmış sayılmaz
        CODE_HINTS.append((_p['name'], _p['code'])); _p['code'] = ''
    if _p['colors']:  # "Kilit -Kırmızı" -> "Kilit - Kırmızı" (yalnız görünüm)
        _p['name'] = re.sub(r'\s*-\s*([^-]+)$', r' - \1', _p['name']).strip()
P_BY = {p['id']: p for p in C['products']}
CAT_BY = {c['id']: c for c in C['categories']}
FAM_BY = {f['id']: f for f in C['families']}
COLOR_HEX = C['colors']
for c in C['categories']:
    c['items'] = sorted([p for p in C['products'] if p['cat'] == c['id']], key=lambda p: p['order'])
    c['count'] = len(c['items'])
TOTAL = len(C['products'])

ICO = {
 'grid': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></svg>',
 'list': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M8 6h13M8 12h13M8 18h13"/><circle cx="4" cy="6" r="1"/><circle cx="4" cy="12" r="1"/><circle cx="4" cy="18" r="1"/></svg>',
 'zoom': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7"/></svg>',
 'doc': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z"/><path d="M14 2v6h6M8 13h8M8 17h5"/></svg>',
 'chat': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>',
 'cmp': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 3 4 7l4 4M4 7h16M16 21l4-4-4-4M20 17H4"/></svg>',
 'plus': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 5H5a1 1 0 0 0-1 1v14a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-4M8 12h5M8 16h3M18 2v8M14 6h8"/></svg>',
 'list2': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 3h6a1 1 0 0 1 1 1v2H8V4a1 1 0 0 1 1-1Z"/><path d="M16 5h2a2 2 0 0 1 2 2v13a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2h2M8 12h8M8 16h5"/></svg>',
 'filter': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 6h16M7 12h10M10 18h4"/></svg>',
}


def wa(text):
    return WA + '?text=' + quote(text)


def swatch(colors):
    hx = [COLOR_HEX.get(c, '#999') for c in colors]
    if len(hx) == 1:
        return f'background:{hx[0]}'
    return f'background:linear-gradient(135deg,{hx[0]} 50%,{hx[1]} 50%)'


def head(title, desc, path, P='', extra='', og=None):
    og = og or f'{SITE}/assets/img/kapak-emniyet-asma-kilitler.jpg'
    attr = f' data-root="{P}"' if P else ''
    return f'''<!DOCTYPE html>
<html lang="tr"{attr}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}/{path}">
<meta property="og:type" content="{'product' if path.startswith('urun/') else 'website'}">
<meta property="og:site_name" content="İNC Loto Ekipmanları">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}/{path}">
<meta property="og:image" content="{og}">
<meta property="og:locale" content="tr_TR">
<meta name="theme-color" content="#e51b23">
<meta name="color-scheme" content="light">
<link rel="icon" href="{P}assets/img/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{S.FONTS}
<link rel="stylesheet" href="{P}assets/css/{CSSB.group_for(path)}.min.css">
{extra}</head>
<body{' class="pd-page"' if path.startswith('urun/') else ''}>
'''


def page(title, desc, path, current, main, P='', extra='', og=None, cta=True):
    h = head(title, desc, path, P, extra, og) + '<main id="icerik">\n' + main + '\n</main>\n</body>\n</html>\n'
    return S.apply_shell(h, current, P, cta)


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace('</', '<\\/') + '</script>\n'


def short_spec(p):
    for t in (p['features'] + [f'{k}: {v}' for k, v in p['specs']] + p['description']):
        if len(t) > 12:
            return t if len(t) <= 120 else t[:117].rsplit(' ', 1)[0] + '…'
    return ''


# ------------------------------------------------------------------ KARTLAR
def card_groups(cat):
    """Kategori içindeki ürünleri karta çevirir: renk ailesi -> tek kart, diğerleri -> tek ürün."""
    seen, groups = set(), []
    for p in cat['items']:
        if p['id'] in seen:
            continue
        if p.get('family'):
            mem = [P_BY[i] for i in FAM_BY[p['family']]['members']]
            seen.update(m['id'] for m in mem)
            groups.append(mem)
        else:
            seen.add(p['id']); groups.append([p])
    return groups


def card(mem, P=''):
    first = mem[0]
    fam = FAM_BY.get(first.get('family')) if first.get('family') else None
    name = fam['name'] if fam else first['name']
    variants = [{'id': m['id'], 'u': P + m['url'], 'n': m['name'], 'c': m['code'], 'i': P + m['images'][0]['sm'],
                 'col': ' - '.join(m['colors']), 'a': {k: [S.slug(x) for x in v] for k, v in m['attrs'].items()}} for m in mem]
    v0 = variants[0]
    q = ' '.join([name] + [m['name'] + ' ' + m['code'] + ' ' + ' '.join(m['colors']) for m in mem])
    anchors = ''.join(f'<span class="anchor" id="{lid}" data-v="{i}"></span>' for i, m in enumerate(mem) for lid in m['legacy_ids'])
    sw = ''
    if len(mem) > 1 or first['colors']:
        sw = '<div class="pc-swatches" role="group" aria-label="Renk seçenekleri">' + ''.join(
            f'<button type="button" class="sw" data-v="{i}" aria-pressed="{"true" if i == 0 else "false"}" title="{e(" - ".join(m["colors"]))}" aria-label="{e(" - ".join(m["colors"]))}" style="{swatch(m["colors"])}"></button>'
            for i, m in enumerate(mem)) + (f'<span class="sw-n">{len(mem)} renk</span>' if len(mem) > 1 else f'<span class="sw-n">{e(" - ".join(first["colors"]))}</span>') + '</div>'
    spec = short_spec(first)
    return f'''<article class="pc" data-q="{e(q)}" data-name="{e(name)}" data-order="{first['order']}" data-variants="{e(json.dumps(variants, ensure_ascii=False))}">{anchors}
  <a class="pc-img" href="{v0['u']}" tabindex="-1" aria-hidden="true"><img src="{v0['i']}" alt="{e(first['name'])}" width="480" height="480" loading="lazy" decoding="async"></a>
  <button class="pc-cmp" type="button" data-cmp="{v0['id']}" aria-pressed="false">{ICO["cmp"]}<span>Karşılaştır</span></button>
  <div class="pc-body">
    <p class="pc-code" data-code>{e(v0['c']) if v0['c'] else ''}</p>
    <h3 class="pc-name"><a href="{v0['u']}" data-link>{e(name)}</a></h3>
    {f'<p class="pc-spec">{e(spec)}</p>' if spec else ''}
    {sw}
    <div class="pc-actions"><a class="btn btn-dark btn-sm" href="{v0['u']}" data-link>Ürünü İncele</a><button class="btn btn-sm pc-quote" type="button" data-quote-add="{v0['id']}" aria-label="{e(first['name'])} ürününü teklif listesine ekle">{ICO["plus"]}<span>Teklife ekle</span></button></div>
  </div>
</article>'''


def filter_panel(cat):
    groups = C['filters'].get(cat['id'], [])
    if not groups:
        return '', ''
    html_g = ''
    for gi, g in enumerate(groups):
        opts = ''
        for v in g['values']:
            dot = f'<span class="fo-dot" style="{swatch([v["v"]])}"></span>' if g['key'] == 'renk' else ''
            opts += (f'<label class="fo"><input type="checkbox" name="{g["key"]}" value="{v["s"]}" data-label="{e(v["v"])}">'
                     f'<span class="fo-box" aria-hidden="true"></span>{dot}<span class="fo-l">{e(v["v"])}</span><span class="fo-n" data-n>{v["n"]}</span></label>')
        html_g += (f'<details class="fg" data-fg="{g["key"]}"{" open" if gi < 4 else ""}><summary><span>{e(g["label"])}</span><b class="fg-sel" data-fg-sel hidden></b>{I["chev"]}</summary>'
                   f'<fieldset><legend class="sr">{e(g["label"])}</legend>{opts}</fieldset>'
                   + (f'<p class="fg-cov">Bu özellik {cat["count"]} ürünün {g["covered"]} tanesinde belirtilmiş.</p>' if g['covered'] < cat['count'] else '') + '</details>')
    panel = f'''<div class="fpanel" id="filtreler" data-fpanel aria-labelledby="fp-title">
      <div class="fp-head"><h2 id="fp-title">Filtreler</h2><button class="fp-clear" type="button" data-fclear hidden>Temizle</button><button class="icon-btn fp-x" type="button" data-fp-close aria-label="Filtreleri kapat">{I["close"]}</button></div>
      <form class="fp-body" data-filters onsubmit="return false">{html_g}</form>
      <div class="fp-foot"><button class="btn btn-ghost" type="button" data-fclear>Temizle</button><button class="btn btn-red" type="button" data-fp-close><span><span data-fp-count>0</span> sonucu göster</span></button></div>
      <p class="fp-note">Filtreler, üretici bilgisinde açıkça belirtilen özelliklerden oluşturulur. Bir ürünün bir filtrede görünmemesi, o özelliğe uygun olmadığı anlamına gelmez; yalnızca bu bilgi kaynakta yer almıyor olabilir. Emin olmak için <a href="iletisim.html?tur=proje#talep">bize danışın</a>.</p>
    </div>'''
    btn = f'<button class="btn tb-filter" type="button" data-fp-open aria-controls="filtreler" aria-expanded="false">{ICO["filter"]}Filtrele<span class="tb-filter-n" data-fp-badge hidden></span></button>'
    return panel, btn


# ------------------------------------------------------------------ KATEGORİ SAYFASI
def side_nav(active):
    return ''.join(f'<a href="{c["page"]}"{" aria-current=\"page\"" if c["id"] == active else ""}><span>{e(c["name"])}</span><small>{c["count"]}</small></a>' for c in C['categories'])


def category_page(cat):
    groups = card_groups(cat)
    n_cards = len(groups)
    cards = '\n'.join(card(g) for g in groups)
    fams = [g for g in groups if len(g) > 1]
    fam_note = f'<li><b>{len(fams)}</b> renk seçenekli ürün ailesi</li>' if fams else ''
    fpanel, fbtn = filter_panel(cat)
    support = wa(f'Merhaba, {cat["name"]} ürün grubu için teknik destek almak istiyorum.')
    itemlist = {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Ana sayfa", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Ürünler", "item": SITE + "/urunler.html"},
            {"@type": "ListItem", "position": 3, "name": cat['name'], "item": f"{SITE}/{cat['page']}"}]},
        {"@type": "CollectionPage", "name": cat['name'], "url": f"{SITE}/{cat['page']}",
         "mainEntity": {"@type": "ItemList", "numberOfItems": cat['count'],
                        "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/{p['url']}", "name": p['name']} for i, p in enumerate(cat['items'])]}}]}
    main = f'''
<section class="ch">
  <div class="wrap ch-grid">
    <div class="ch-text">
      <p class="crumbs crumbs-dark"><a href="index.html">Ana sayfa</a><span>/</span><a href="urunler.html">Ürünler</a><span>/</span>{e(cat["name"])}</p>
      <h1>{e(cat["name"])}</h1>
      <p class="ch-lead">{e(cat["desc"])}</p>
      <ul class="ch-meta"><li><b>{cat["count"]}</b> ürün</li>{fam_note}<li><a href="{support}">{I["headset"]}Teknik destek</a></li><li><a href="iletisim.html?tur=urun&amp;kategori={cat["id"]}#talep">{ICO["doc"]}Bu kategori için teklif iste</a></li></ul>
    </div>
    <figure class="ch-pic"><img src="{cat["cover"]}" alt="{e(cat["name"])}" width="900" height="900"></figure>
  </div>
</section>
<section class="catalog"><div class="wrap cat-layout">
  <aside class="cat-side" aria-label="Ürün kategorileri">
    <details class="cat-nav" data-catnav>
      <summary><span>Kategori: <b>{e(cat["name"])}</b></span>{I["chev"]}</summary>
      <nav>{side_nav(cat["id"])}<a class="all" href="urunler.html"><span>Tüm ürünler</span><small>{TOTAL}</small></a></nav>
    </details>
    {fpanel}
  </aside>
  <div class="cat-main">
    <div class="toolbar" role="region" aria-label="Liste ayarları">
      <p class="tb-count" aria-live="polite"><b data-count>{n_cards}</b> model <span class="tb-total">· <span data-count-v>{cat["count"]}</span> ürün{" çeşidi" if fams else ""}</span></p>
      {fbtn}
      <label class="search tb-search">{I["search"]}<span class="sr">Bu kategoride ara</span><input type="search" placeholder="Bu kategoride ara: ad, kod, renk" data-cat-search></label>
      <label class="tb-sort"><span class="sr">Sırala</span><select data-sort><option value="order">Önerilen sıra</option><option value="az">A → Z</option><option value="za">Z → A</option></select></label>
      <div class="tb-view" role="group" aria-label="Görünüm"><button type="button" data-view="grid" aria-pressed="true" aria-label="Kart görünümü">{ICO["grid"]}</button><button type="button" data-view="list" aria-pressed="false" aria-label="Liste görünümü">{ICO["list"]}</button></div>
    </div>
    <div class="chips" data-chips hidden></div>
    <h2 class="sr">Ürünler</h2>
    <div class="prods-v2" data-prods data-page-size="12">
{cards}
    </div>
    <div class="cat-empty" data-empty hidden><h2>Bu seçimle eşleşen ürün yok</h2><p data-empty-hint>Bazı filtreleri kaldırmayı veya aramanızı değiştirmeyi deneyin. Filtreler yalnızca üretici bilgisinde belirtilen özellikleri kapsar; aradığınız ürün yine de uygun olabilir.</p><div class="chips" data-empty-chips></div><p class="cat-empty-act"><button class="btn btn-dark btn-sm" type="button" data-fclear-all>Tüm filtreleri temizle</button><a class="link-arrow" href="{wa("Merhaba, " + cat["name"] + " grubunda aradığım ürünü bulamadım.")}">Aradığınızı bize sorun</a></p></div>
    <div class="more-wrap"><button class="btn btn-ghost" type="button" data-more hidden>Daha fazla ürün göster</button></div>
  </div>
</div></section>
'''
    return page(f'{cat["name"]} | İNC Loto Etiketleme Kilitleme', f'{cat["desc"]} {cat["count"]} ürün. Fiyat ve stok bilgisi için İNC Loto ile iletişime geçin.',
                cat['page'], cat['page'], main, '', ld(itemlist), f'{SITE}/{cat["cover"]}')


# ------------------------------------------------------------------ ÜRÜN DETAY
DIM = re.compile(r'(ölçü|boyut|çap|uzunluk|genişlik|yükseklik|kalınlık|mm\b|cm\b)', re.I)


def similar_for(p):
    out, fams = [], {p.get('family')}
    for sid in p['similar']:
        q = P_BY.get(sid)
        if not q or q['id'] == p['id']:
            continue
        if q.get('family') and q['family'] in fams:
            continue
        fams.add(q.get('family')) if q.get('family') else None
        out.append(q)
        if len(out) == 8:
            break
    label = 'Benzer ürünler'
    if not out:
        label = 'Aynı kategorideki diğer ürünler'
        for q in CAT_BY[p['cat']]['items']:
            if q['id'] == p['id'] or (q.get('family') and q['family'] in fams):
                continue
            fams.add(q.get('family')) if q.get('family') else None
            out.append(q)
            if len(out) == 8:
                break
    return label, out


def mini(q, P):
    return f'<a class="mini" href="{P}{q["url"]}"><span class="mini-img"><img src="{P}{q["images"][0]["sm"]}" alt="{e(q["name"])}" width="480" height="480" loading="lazy" decoding="async"></span><span class="mini-code">{e(q["code"])}</span><b>{e(q["name"])}</b></a>'


def product_page(p):
    P = '../'
    cat = CAT_BY[p['cat']]
    fam = FAM_BY.get(p.get('family')) if p.get('family') else None
    members = [P_BY[i] for i in fam['members']] if fam else [p]
    color = ' - '.join(p['colors'])
    path = p['url']
    imgs = p['images']
    alt = p['name'] + (f' ({p["code"]})' if p['code'] else '')
    main_img = f'<img src="{P}{imgs[0]["lg"]}" alt="{e(alt)}" width="960" height="960" data-main fetchpriority="high">'
    thumbs = ''
    if len(imgs) > 1:
        thumbs = '<div class="pd-thumbs" role="group" aria-label="Ürün görselleri">' + ''.join(
            f'<button type="button" data-thumb="{i}" aria-pressed="{"true" if i == 0 else "false"}" aria-label="Görsel {i + 1}"><img src="{P}{g["sm"]}" alt="" width="480" height="480" loading="lazy"></button>' for i, g in enumerate(imgs)) + '</div>'
    gallery_json = e(json.dumps([P + g['lg'] for g in imgs]))
    sw = ''
    if fam:
        sw = f'<div class="pd-colors"><p class="pd-label">Renk: <b>{e(color)}</b> <span>({len(members)} seçenek)</span></p><div class="pd-swatches">' + ''.join(
            f'<a class="sw sw-lg" href="{P}{m["url"]}" title="{e(" - ".join(m["colors"]))}" aria-label="{e(" - ".join(m["colors"]))}"{" aria-current=\"page\"" if m["id"] == p["id"] else ""} style="{swatch(m["colors"])}"></a>' for m in members) + '</div></div>'
    elif color:
        sw = f'<div class="pd-colors"><p class="pd-label">Renk: <b>{e(color)}</b></p><div class="pd-swatches"><span class="sw sw-lg" aria-hidden="true" style="{swatch(p["colors"])}"></span></div></div>'
    key_feats = p['features'][:4]
    kf = ('<ul class="pd-keys">' + ''.join(f'<li>{e(x)}</li>' for x in key_feats) + '</ul>') if key_feats else ''
    lead = ''
    if p['description']:
        t = p['description'][0]
        lead = f'<p class="pd-lead">{e(t if len(t) < 260 else t[:257].rsplit(" ", 1)[0] + "…")}</p>'
    price_text = f'Merhaba, "{p["name"]}"' + (f' (ürün kodu {p["code"]})' if p['code'] else '') + ' için fiyat ve stok bilgisi almak istiyorum. Adet: {ADET}'
    tech_text = f'Merhaba, "{p["name"]}"' + (f' ({p["code"]})' if p['code'] else '') + ' için teknik bilgi (ölçü, malzeme, doküman) talep ediyorum.'
    # teknik tablo
    rows = []
    if p['code']:
        rows.append(('Ürün kodu', p['code']))
    rows.append(('Kategori', cat['name']))
    if fam:
        rows.append(('Ürün ailesi', fam['name']))
    if color:
        rows.append(('Renk', color))
    dims = [(k, v) for k, v in p['specs'] if DIM.search(k)]
    rows += [(k, v) for k, v in p['specs'] if not DIM.search(k)]
    tech = '<table class="spec"><tbody>' + ''.join(f'<tr><th scope="row">{e(k)}</th><td>{e(v)}</td></tr>' for k, v in rows) + '</tbody></table>'
    sections = []
    body_txt = p['description'][1:] if lead else p['description']
    desc_html = ''.join(f'<p>{e(x)}</p>' for x in body_txt)
    if p['features']:
        desc_html += '<h3>Özellikler</h3><ul class="ticks">' + ''.join(f'<li>{e(x)}</li>' for x in p['features']) + '</ul>'
    if desc_html:
        sections.append(('aciklama', 'Ürün açıklaması', desc_html))
    sections.append(('teknik', 'Teknik özellikler', tech))
    if dims:
        sections.append(('olculer', 'Ölçüler', '<table class="spec"><tbody>' + ''.join(f'<tr><th scope="row">{e(k)}</th><td>{e(v)}</td></tr>' for k, v in dims) + '</tbody></table>'))
    for ti, t in enumerate(p['tables']):
        hdr, body = t[0], t[1:]
        tbl = '<div class="tbl-scroll"><table class="series"><thead><tr>' + ''.join(f'<th scope="col">{e(c)}</th>' for c in hdr) + '</tr></thead><tbody>' + ''.join(
            '<tr' + (' class="is-self"' if p['code'] and r and p['code'].upper().startswith(r[0].upper()) and r[0] else '') + '>' + ''.join(f'<td>{e(c)}</td>' for c in r) + '</tr>' for r in body) + '</tbody></table></div>'
        sections.append((f'seri-{ti + 1}', 'Seri / model tablosu' if ti == 0 else f'Seri / model tablosu {ti + 1}', tbl + '<p class="note">Tablo, üreticinin ürün sayfasındaki seri bilgisidir.</p>'))
    toc = ''.join(f'<a href="#{sid}">{e(t)}</a>' for sid, t, _ in sections) + '<a href="#belge">Teknik doküman</a>'
    sec_html = ''.join(f'<section class="pd-sec" id="{sid}" aria-labelledby="{sid}-h"><h2 id="{sid}-h">{e(t)}</h2><div class="pd-sec-body">{b}</div></section>' for sid, t, b in sections)
    no_info = not p['features'] and not p['description'] and not p['specs']
    label, sims = similar_for(p)
    sim_html = f'<section class="pd-similar" aria-labelledby="sim-h"><div class="wrap"><div class="sec-head"><h2 id="sim-h">{label}</h2><a class="link-arrow" href="{P}{cat["page"]}">{e(cat["name"])} ({cat["count"]}) {S.I["arrow"]}</a></div><div class="mini-grid">' + ''.join(mini(q, P) for q in sims) + '</div></div></section>' if sims else ''
    title = p['name'] + (f' ({p["code"]})' if p['code'] and p['code'] not in p['name'] else '')
    title += f' | {cat["name"]} | İNC Loto' if len(title) + len(cat['name']) + 13 <= 70 else ' | İNC Loto'  # arama sonuçlarında kesilmesin
    dsrc = (p['description'] or p['features'] or [])
    desc = (dsrc[0] if dsrc else f'{p["name"]}: İNC Loto {cat["name"].lower()} ürün grubunda.')
    desc = (f'{p["name"]}' + (f' ({p["code"]})' if p['code'] else '') + '. ' + desc)
    desc = desc if len(desc) <= 158 else desc[:155].rsplit(' ', 1)[0] + '…'
    prod_ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Product", "name": p['name'], "url": f"{SITE}/{path}", "image": [f"{SITE}/{g['lg']}" for g in imgs],
         "category": cat['name'], **({"sku": p['code'], "mpn": p['code']} if p['code'] else {}),
         **({"color": color} if color else {}),
         **({"description": ' '.join(dsrc)[:500]} if dsrc else {}),
         **({"isVariantOf": {"@type": "ProductGroup", "name": fam['name'], "productGroupID": fam['id']}} if fam else {})},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Ana sayfa", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Ürünler", "item": SITE + "/urunler.html"},
            {"@type": "ListItem", "position": 3, "name": cat['name'], "item": f"{SITE}/{cat['page']}"},
            {"@type": "ListItem", "position": 4, "name": p['name'], "item": f"{SITE}/{path}"}]}]}
    main = f'''
<div class="pd-top"><div class="wrap">
  <p class="crumbs"><a href="{P}index.html">Ana sayfa</a><span>/</span><a href="{P}urunler.html">Ürünler</a><span>/</span><a href="{P}{cat["page"]}">{e(cat["name"])}</a><span>/</span><span class="cur">{e(p["name"])}</span></p>
  <div class="pd-grid">
    <div class="pd-gallery" data-gallery="{gallery_json}">
      <div class="pd-stage">
        <button class="pd-zoom" type="button" data-lightbox aria-label="Görseli tam ekran incele">{main_img}<span class="pd-zoom-hint">{ICO["zoom"]} Büyüt</span></button>
      </div>
      {thumbs}
    </div>
    <div class="pd-info" data-quote-item data-id="{p["id"]}" data-code="{e(p["code"])}" data-name="{e(p["name"])}" data-variant="{e(color)}" data-cat="{cat["id"]}">
      <a class="pd-cat" href="{P}{cat["page"]}">{e(cat["name"])}</a>
      <h1>{e(p["name"])}</h1>
      {f'<p class="pd-code">Ürün kodu <b>{e(p["code"])}</b></p>' if p["code"] else '<p class="pd-code pd-code-none">Ürün kodu için ekibimize danışın</p>'}
      {lead}
      {sw}
      {kf}
      <div class="pd-buy">
        <div class="qty" role="group" aria-label="Adet"><button type="button" data-qty="-1" aria-label="Adedi azalt">−</button><input type="text" inputmode="numeric" pattern="[0-9]*" value="1" aria-label="Adet" data-qty-input><button type="button" data-qty="1" aria-label="Adedi artır">+</button></div>
        <button class="btn btn-red btn-lg pd-add" type="button" data-quote-add="{p["id"]}" data-qty-from="[data-qty-input]">{ICO["plus"]}Teklif Listesine Ekle</button>
      </div>
      <p class="qty-err" data-qty-err hidden role="alert">Adet 1 ile 9999 arasında bir tam sayı olmalı.</p>
      <div class="pd-alt">
        <a class="btn btn-white" href="{wa(price_text.replace("{ADET}", "1"))}" data-price data-template="{e(price_text)}">{I["wa"]} Fiyat ve stok bilgisi iste</a>
        <a class="btn btn-white" href="{wa(tech_text)}">{ICO["doc"]} Teknik bilgi talep et</a>
        <button class="btn btn-white pd-cmp" type="button" data-cmp="{p["id"]}" aria-pressed="false">{ICO["cmp"]} <span>Karşılaştır</span></button>
      </div>
      <p class="pd-help">Birden fazla ürün için teklif listenizi oluşturup tek seferde talep edebilirsiniz. Tek ürün için <a href="{P}iletisim.html?tur=urun&amp;urun={p["id"]}#talep">teklif formunu</a> da kullanabilirsiniz. Telefon: <a href="tel:{TEL}">{TEL_H}</a></p>
    </div>
  </div>
</div></div>
<nav class="pd-toc" aria-label="Ürün bilgileri"><div class="wrap">{toc}</div></nav>
<div class="wrap pd-body">
  <div class="pd-main">{sec_html}</div>
  <aside class="pd-aside" id="belge">
    <div class="doc-card">
      {ICO["doc"]}
      <h2>Teknik doküman ve ölçü föyü</h2>
      <p>{'Bu ürün için yayımlanmış ayrıntılı teknik bilgi bulunmuyor. ' if no_info else ''}Teknik çizim, ölçü föyü veya kullanım uygunluğu bilgisi için talebinizi iletin; ekibimiz yanıtlasın.</p>
      <a class="btn btn-dark" href="{wa(tech_text)}">Teknik bilgi talep et</a>
      <a class="link-arrow" href="tel:{TEL}">{TEL_H}</a>
    </div>
  </aside>
</div>
{sim_html}
<div class="pd-sticky" aria-label="Hızlı teklif"><img src="{P}{imgs[0]["sm"]}" alt="" width="48" height="48"><span><b>{e(p["name"])}</b>{f"<small>{e(p['code'])}</small>" if p["code"] else ""}</span><button class="btn btn-red" type="button" data-quote-add="{p["id"]}" data-qty-from="[data-qty-input]">Teklife ekle</button></div>
<dialog class="lb" data-lb aria-label="Ürün görseli">
  <button class="lb-x icon-btn" type="button" data-lb-close aria-label="Kapat">{I["close"]}</button>
  <img alt="{e(alt)}" data-lb-img>
  <button class="lb-nav lb-prev" type="button" data-lb-step="-1" aria-label="Önceki görsel"{"" if len(imgs) > 1 else " hidden"}>‹</button>
  <button class="lb-nav lb-next" type="button" data-lb-step="1" aria-label="Sonraki görsel"{"" if len(imgs) > 1 else " hidden"}>›</button>
</dialog>
'''
    return page(title, desc, path, cat['page'], main, P, ld(prod_ld), f'{SITE}/{imgs[0]["lg"]}')


# ------------------------------------------------------------------ ÜRÜNLER ANA SAYFASI
def products_hub():
    mosaic = ['kapak-emniyet-asma-kilitler.jpg', 'kapak-elektrik-devre-kesiciler.jpg', 'kapak-lockout-istasyon-canta.jpg', 'kapak-vana-kilitleme.jpg', 'kapak-kilit-coklandiricilar.jpg']
    mos = ''.join(f'<img class="m{i}" src="assets/img/{f}" alt="" width="900" height="900"{" loading=\"lazy\"" if i > 1 else ""}>' for i, f in enumerate(mosaic))
    fam_total = sum(len(f['members']) for f in C['families'])
    cards = ''
    for c in C['categories']:
        thumbs, fams_seen = [], set()
        for p in c['items']:
            if p.get('family') in fams_seen:
                continue
            if p.get('family'):
                fams_seen.add(p['family'])
            thumbs.append(p)
            if len(thumbs) == 4:
                break
        th = ''.join(f'<img src="{t["images"][0]["sm"]}" alt="" width="480" height="480" loading="lazy">' for t in thumbs)
        cards += f'''<a class="hub-card" href="{c["page"]}">
  <span class="hub-img"><img src="{c["cover"]}" alt="{e(c["name"])}" width="900" height="900" loading="lazy"></span>
  <span class="hub-body"><span class="hub-count">{c["count"]} ürün</span><h3>{e(c["name"])}</h3><span class="hub-desc">{e(c["desc"])}</span>
  <span class="hub-thumbs" aria-hidden="true">{th}</span>
  <span class="hub-go">Kategoriyi keşfet {S.I["arrow"]}</span></span>
</a>'''
    itemlist = {"@context": "https://schema.org", "@type": "ItemList", "name": "Etiketleme kilitleme ürün kategorileri",
                "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": c['name'], "url": f"{SITE}/{c['page']}"} for i, c in enumerate(C['categories'])]}
    main = f'''
<section class="hub-hero"><div class="wrap hub-hero-grid">
  <div class="hub-hero-text">
    <p class="crumbs crumbs-dark"><a href="index.html">Ana sayfa</a><span>/</span>Ürünler</p>
    <h1>Endüstriyel Kilitleme ve Etiketleme Ekipmanları</h1>
    <p class="hub-lead">Tesisinizin ihtiyaçlarına uygun EKED / LOTO ekipmanlarını keşfedin.</p>
    <dl class="hub-stats"><div><dt>Ürün</dt><dd>{TOTAL}</dd></div><div><dt>Kategori</dt><dd>{len(C["categories"])}</dd></div><div><dt>Renk seçenekli ürün ailesi</dt><dd>{len(C["families"])}</dd></div></dl>
    <form class="hub-search" role="search" data-hub-search>
      <label class="sr" for="hub-q">Ürün adı, kodu veya kategori ara</label>
      {I["search"]}<input id="hub-q" type="search" name="q" autocomplete="off" placeholder="Ürün adı veya kodu ara" data-ph-wide="Ürün adı, ürün kodu veya kategori ara (ör. LS-G11, kelebek vana)">
      <button class="btn btn-red" type="submit">Ara</button>
    </form>
  </div>
  <div class="hub-mosaic" aria-hidden="true">{mos}</div>
</div></section>
<section class="band hub-cats" id="kategoriler"><div class="wrap">
  <div class="sec-head"><div><p class="kicker">Ürün kategorileri</p><h2>Kilitleme noktanıza göre seçin</h2></div><p class="hub-note">{len(C["categories"])} kategori · {TOTAL} ürün</p></div>
  <div class="hub-grid">{cards}</div>
</div></section>
<section class="hub-help"><div class="wrap hub-help-grid">
  <div><p class="kicker">Ürün seçiminde destek</p><h2>Aradığınız ürünü bulamadınız mı?</h2><p class="lead">Makine tipini, kilitlenecek noktayı veya elinizdeki ürünün fotoğrafını paylaşın. Uygun kilitleme ekipmanını ürün bağlantısıyla birlikte önerelim.</p></div>
  <div class="hub-help-actions">
    <a class="help-card" href="iletisim.html?tur=proje#talep">{ICO["doc"]}<span><b>Teklif formu</b><small>İhtiyacınızı ayrıntılı yazın</small></span>{S.I["arrow"]}</a>
    <a class="help-card" href="{wa("Merhaba, ürün seçiminde yardım almak istiyorum.")}">{I["wa"]}<span><b>WhatsApp</b><small>Fotoğraf gönderin, hızlı yanıt alın</small></span>{S.I["arrow"]}</a>
    <a class="help-card" href="tel:{TEL}">{I["phone"]}<span><b>{TEL_H}</b><small>Teknik ekiple görüşün</small></span>{S.I["arrow"]}</a>
  </div>
</div></section>
'''
    return page('Ürünler | Endüstriyel Kilitleme ve Etiketleme Ekipmanları | İNC Loto',
                f'{TOTAL} EKED / LOTO ürünü, {len(C["categories"])} kategori: emniyet asma kilitler, devre kesici, vana, kablo ve pnömatik kilitleme, grup kutuları, istasyonlar, etiketler ve setler.',
                'urunler.html', 'urunler.html', main, '', ld(itemlist))



# ------------------------------------------------------------------ TEKLİF LİSTESİ & KARŞILAŞTIRMA
NOINDEX = '<meta name="robots" content="noindex, follow">\n'


def mini_hero(title, lead, crumb):
    return f"""<section class="mh"><div class="wrap">
  <p class="crumbs"><a href="index.html">Ana sayfa</a><span>/</span><a href="urunler.html">Ürünler</a><span>/</span>{crumb}</p>
  <h1>{title}</h1><p class="mh-lead">{lead}</p></div></section>"""


def quote_page():
    main = mini_hero('Teklif Listem', 'Fiyat ve stok bilgisi almak istediğiniz ürünleri burada toplayın, adetleri belirleyin ve hepsi için tek bir teklif talebi hazırlayın. Bu bir sipariş veya ödeme sayfası değildir.', 'Teklif listem') + f"""
<section class="qpage"><div class="wrap q-grid">
  <div class="q-main">
    <div class="q-list" data-q-list aria-live="polite"><p class="q-loading">Teklif listeniz yükleniyor…</p></div>
    <div class="q-empty" data-q-empty hidden>
      <span class="q-empty-ico">{I["quote"]}</span>
      <h2>Teklif listeniz boş</h2>
      <p>Ürün kartlarındaki veya ürün sayfalarındaki <b>Teklife ekle</b> düğmesiyle farklı kategorilerden ürünleri adetleriyle birlikte listeye ekleyin.</p>
      <a class="btn btn-red" href="urunler.html">Ürünleri incele</a>
    </div>
    <noscript><p class="q-empty">Teklif listesi için tarayıcınızda JavaScript açık olmalıdır. Dilerseniz <a href="iletisim.html#teklif">teklif formunu</a> kullanın.</p></noscript>
  </div>
  <aside class="q-sum" data-q-sum hidden>
    <h2>Liste özeti</h2>
    <dl><div><dt>Farklı ürün</dt><dd data-q-n>0</dd></div><div><dt>Toplam adet</dt><dd data-q-total>0</dd></div></dl>
    <p class="q-sum-note">Fiyat, stok ve teslim süresi teklifte bildirilir; listede fiyat gösterilmez.</p>
    <a class="btn btn-red btn-lg" href="#talep" data-q-start>Teklif talebi oluştur</a>
    <a class="btn btn-white" href="urunler.html">Ürünleri incelemeye devam et</a>
    <button class="q-clear" type="button" data-q-clear>Listeyi temizle</button>
  </aside>
</div></section>
<section class="qform" id="talep" data-q-form-wrap hidden><div class="wrap qform-grid">
  <div>
    <p class="kicker">Teklif talebi</p>
    <h2>İletişim bilgileriniz</h2>
    <p class="lead">Bilgileriniz yalnızca talep metnine eklenir; tarayıcıda saklanmaz ve sitemiz tarafından gönderilmez. Talebi WhatsApp veya e-posta uygulamanızdan siz gönderirsiniz.</p>
  </div>
  <form class="q-form" data-q-form novalidate>
    <div class="q-fields">
      <label class="field"><span>Firma adı <i>*</i></span><input name="firma" autocomplete="organization" required maxlength="120"></label>
      <label class="field"><span>Ad soyad <i>*</i></span><input name="ad" autocomplete="name" required maxlength="80"></label>
      <label class="field"><span>E-posta <i>*</i></span><input name="eposta" type="email" autocomplete="email" required maxlength="120"></label>
      <label class="field"><span>Telefon <i>*</i></span><input name="telefon" type="tel" autocomplete="tel" required maxlength="25" inputmode="tel"></label>
      <label class="field q-wide"><span>Proje veya talep notu <small>(isteğe bağlı)</small></span><textarea name="not" rows="3" maxlength="1000"></textarea></label>
    </div>
    <p class="q-form-err" data-q-form-err role="alert" hidden></p>
    <button class="btn btn-dark btn-lg" type="submit">Talep metnini hazırla</button>
  </form>
</div></section>
<section class="qout" id="talep-metni" data-q-out hidden><div class="wrap">
  <div class="qout-head"><div><p class="kicker">Talebiniz hazır</p><h2>Talebi gönderin</h2>
  <p class="lead">Aşağıdaki seçeneklerden biriyle talebinizi iletin. Mesaj kendi uygulamanızda açılır; <b>gönder</b> tuşuna bastığınızda bize ulaşır.</p></div></div>
  <div class="qout-grid">
    <div class="qout-text"><label class="sr" for="q-text">Teklif talebi metni</label><textarea id="q-text" data-q-text readonly rows="16"></textarea></div>
    <div class="qout-actions">
      <a class="btn btn-wa btn-lg" data-q-wa href="#" target="_blank" rel="noopener">{I["wa"]} WhatsApp ile teklif iste</a>
      <a class="btn btn-dark btn-lg" data-q-mail href="#">{I["mail"]} E-posta ile teklif iste</a>
      <p class="q-limit" data-q-limit hidden role="status"></p>
      <div class="qout-row">
        <button class="btn btn-white" type="button" data-q-copy>Metni kopyala</button>
        <button class="btn btn-white" type="button" data-q-csv>CSV indir</button>
        <button class="btn btn-white" type="button" data-q-print>Yazdır</button>
      </div>
      <p class="q-sent-note">Talebiniz siz göndermeden bize ulaşmaz. Gönderdikten sonra listenizi temizleyebilirsiniz.</p>
    </div>
  </div>
</div></section>
<div class="print-sheet" data-q-print-sheet aria-hidden="true"></div>
"""
    return page('Teklif Listem | İNC Loto', 'Seçtiğiniz İNC Loto ürünleri için toplu teklif talebi hazırlayın.', 'teklif-listesi.html', 'teklif-listesi.html', main, '', NOINDEX, cta=False)


def compare_page():
    main = mini_hero('Ürün Karşılaştırma', 'En fazla 4 ürünün doğrulanmış teknik bilgilerini yan yana inceleyin. Kaynakta bulunmayan bilgiler “Belirtilmemiş” olarak gösterilir.', 'Karşılaştırma') + """
<section class="cpage"><div class="wrap">
  <div class="c-tools" data-c-tools hidden>
    <p class="c-count" data-c-count></p>
    <label class="switch"><input type="checkbox" data-c-diff><span class="switch-ui" aria-hidden="true"></span>Yalnızca farklı özellikleri göster</label>
    <button class="q-clear" type="button" data-c-clear>Karşılaştırmayı temizle</button>
  </div>
  <p class="c-warn" data-c-warn hidden role="note"></p>
  <div class="c-root" data-c-root><p class="q-loading">Karşılaştırma yükleniyor…</p></div>
</div></section>
"""
    return page('Ürün Karşılaştırma | İNC Loto', 'İNC Loto ürünlerini teknik özellikleriyle karşılaştırın.', 'karsilastir.html', 'karsilastir.html', main, '', NOINDEX)


def notfound_page():
    # Vercel bu dosyayı bulunamayan her adres için sunar; bağlantılar kök adresle (/) yazılır.
    cats = ''.join(f'<li><a href="/{c["page"]}">{e(c["name"])}</a></li>' for c in C['categories'])
    main = f'''<section class="nf"><div class="wrap nf-in">
  <p class="kicker">Hata 404</p>
  <h1>Aradığınız sayfa bulunamadı.</h1>
  <p class="lead">Adres değişmiş veya kaldırılmış olabilir. Ürün adı ya da koduyla arayın veya bir kategoriden devam edin.</p>
  <form class="hub-search nf-search" role="search" data-hub-search><label class="sr" for="nf-q">Ürün ara</label>{I["search"]}<input id="nf-q" type="search" placeholder="Ürün adı veya kodu ara" autocomplete="off"><button class="btn btn-red" type="submit">Ara</button></form>
  <div class="nf-acts"><a class="btn btn-dark" href="/">Ana sayfa</a><a class="btn btn-ghost" href="/urunler.html">Tüm ürünler</a><a class="btn btn-ghost" href="/iletisim.html">İletişim</a></div>
  <ul class="nf-cats">{cats}</ul>
</div></section>'''
    return page('Sayfa bulunamadı | İNC Loto', 'Aradığınız sayfa bulunamadı.', '404.html', '', main, '/', NOINDEX, cta=False)


# ------------------------------------------------------------------ YAZ
written = []
COVER = re.compile(r'<img ([^>]*?)src="([^"]*?assets/img/kapak-[\w-]+)\.jpg"([^>]*?)>')


def webp_covers(txt):
    def rep(m):
        attrs = m.group(1) + m.group(3)
        w = re.search(r'width="(\d+)"', attrs)
        w = int(w.group(1)) if w else 900
        base = m.group(2)
        if w <= 120:
            return f'<img {m.group(1)}src="{base}-120.webp"{m.group(3)}>'
        return f'<img {m.group(1)}src="{base}-480.webp" srcset="{base}-480.webp 480w, {base}-900.webp 900w" sizes="(min-width: 1100px) 33vw, (min-width: 600px) 50vw, 90vw"{m.group(3)}>'
    return COVER.sub(rep, txt)


def write(rel, txt):
    txt = webp_covers(txt)
    p = ROOT / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(txt, encoding='utf-8'); written.append(rel)

write('urunler.html', products_hub())
write('teklif-listesi.html', quote_page())
write('karsilastir.html', compare_page())
write('404.html', notfound_page())
for c in C['categories']:
    write(c['page'], category_page(c))
for old in (ROOT / 'urun').glob('*.html'):
    old.unlink()
for p in C['products']:
    write(p['url'], product_page(p))
spec2 = importlib.util.spec_from_file_location('corporate', ROOT / 'tools/corporate.py')
CORP = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(CORP)
for fn, txt in CORP.build({'S': S, 'C': C, 'page': page, 'I': I, 'ICO': ICO, 'wa': wa, 'TOTAL': TOTAL, 'CAT_BY': CAT_BY, 'P_BY': P_BY, 'ld': ld, 'SITE': SITE}).items():
    write(fn, txt)
spec3 = importlib.util.spec_from_file_location('home', ROOT / 'tools/home.py')
HOME = importlib.util.module_from_spec(spec3); spec3.loader.exec_module(HOME)
for fn, txt in HOME.build({'S': S, 'C': C, 'page': page, 'I': I, 'ICO': ICO, 'wa': wa, 'TOTAL': TOTAL, 'CAT_BY': CAT_BY, 'P_BY': P_BY, 'ld': ld, 'SITE': SITE, 'card': card, 'FAM_BY': FAM_BY}).items():
    write(fn, txt)

# arama verisi (tek kaynak: catalog.json)
cat_idx = {c['id']: i for i, c in enumerate(C['categories'])}
search = {'cats': [{'n': c['name'], 'p': c['page'], 'img': c['cover'], 'count': c['count']} for c in C['categories']],
          'items': [{'n': p['name'], 'c': cat_idx[p['cat']], 'id': p['id'], 'u': p['url'], 'img': p['images'][0]['sm'],
                     'code': p['code'], 'col': ' - '.join(p['colors']), 'f': FAM_BY[p['family']]['name'] if p.get('family') else '',
                     'a': p['attrs'], 'm': p['material'], 'd': p['dims'],
                     'k': [x for x in p['features'] if len(x) < 160][:4]} for p in C['products']],
          'fl': [{g['key']: g['label'] for g in C['filters'].get(c['id'], [])} for c in C['categories']]}
(ROOT / 'assets/data/products.json').write_text(json.dumps(search, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')

# sitemap
static = ['', 'urunler.html', 'egitim-ve-danismanlik.html', 'kurumsal.html', 'iletisim.html'] + [c['page'] for c in C['categories']]
urls = static + [p['url'] for p in C['products']]
(ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{SITE}/{u}</loc></url>\n' for u in urls) + '</urlset>\n', encoding='utf-8')

# vercel: eski incloto.com adresleri -> yeni sayfalar
vc = json.loads((ROOT / 'vercel.json').read_text(encoding='utf-8'))
vc['headers'] = [
    {'source': '/assets/img/(.*)', 'headers': [{'key': 'Cache-Control', 'value': 'public, max-age=2592000'}]},
    {'source': '/assets/(css|js)/(.*)', 'headers': [{'key': 'Cache-Control', 'value': 'public, max-age=31536000, immutable'}]},
    {'source': '/assets/data/(.*)', 'headers': [{'key': 'Cache-Control', 'value': 'public, max-age=0, must-revalidate'}]},
    {'source': '/(.*)', 'headers': [{'key': 'X-Content-Type-Options', 'value': 'nosniff'},
                                    {'key': 'Referrer-Policy', 'value': 'strict-origin-when-cross-origin'},
                                    {'key': 'X-Frame-Options', 'value': 'SAMEORIGIN'},
                                    {'key': 'Permissions-Policy', 'value': 'camera=(), microphone=(), geolocation=()'}]},
    # Demo ortamı (*.vercel.app) arama motorlarında indekslenmez; gerçek alan adında bu kural devreye girmez.
    {'source': '/(.*)', 'has': [{'type': 'host', 'value': '(?<sub>.*)\\.vercel\\.app'}],
     'headers': [{'key': 'X-Robots-Tag', 'value': 'noindex, nofollow'}]},
]
# robots.txt dosyası bilinçli olarak yok: ortama göre iki dosyadan biri sunulur.
vc['rewrites'] = [{'source': '/robots.txt', 'has': [{'type': 'host', 'value': '(?<sub>.*)\\.vercel\\.app'}], 'destination': '/robots-demo.txt'},
                  {'source': '/robots.txt', 'destination': '/robots-site.txt'}]
vc['redirects'] = [{'source': '/tr/urun/:slug', 'destination': '/urun/:slug.html', 'permanent': True},
                   {'source': '/tr/urunler/eku/:cat', 'destination': '/:cat.html', 'permanent': True},
                   {'source': '/tr/urunler', 'destination': '/urunler.html', 'permanent': True},
                   {'source': '/tr/iletisim', 'destination': '/iletisim.html', 'permanent': True},
                   {'source': '/tr/egitim-ve-danismanlik', 'destination': '/egitim-ve-danismanlik.html', 'permanent': True}]
(ROOT / 'vercel.json').write_text(json.dumps(vc, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(f'{len(written)} sayfa yazıldı ({len(C["products"])} ürün detay) · sitemap {len(urls)} adres')

# küçültülmüş CSS / JS (kaynak: assets/css/style.css, assets/js/main.js)
# CSS: sayfa grubuna göre paketler (tools/build_css.py). Dosya adlarına içerik özeti (?v=) eklenir;
# böylece CSS/JS uzun süreli önbelleğe alınabilir ve her değişiklikte tarayıcı yeni sürümü indirir.
import rjsmin, hashlib
(ROOT / 'assets/js/main.min.js').write_text(rjsmin.jsmin((ROOT / 'assets/js/main.js').read_text(encoding='utf-8')), encoding='utf-8')
css_sizes = CSSB.build()
ver = {}
for f in list((ROOT / 'assets/css').glob('*.min.css')) + [ROOT / 'assets/js/main.min.js']:
    ver[f.name] = hashlib.sha1(f.read_bytes()).hexdigest()[:10]
asset_re = re.compile(r'(assets/(?:css|js)/)([\w-]+\.min\.(?:css|js))(\?v=[0-9a-f]+)?')
for f in list(ROOT.glob('*.html')) + list((ROOT / 'urun').glob('*.html')):
    t = f.read_text(encoding='utf-8')
    t2 = asset_re.sub(lambda m: m.group(1) + m.group(2) + ('?v=' + ver[m.group(2)] if m.group(2) in ver else ''), t)
    if t2 != t:
        f.write_text(t2, encoding='utf-8')
print('CSS paketleri:', {k: f'{v / 1024:.0f} KB' for k, v in css_sizes.items()})
