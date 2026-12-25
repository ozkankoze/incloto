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
C = S.CATALOG
SITE = 'https://www.incloto.com'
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
<link rel="stylesheet" href="{P}assets/css/style.css">
{extra}</head>
<body{' class="pd-page"' if path.startswith('urun/') else ''}>
'''


def page(title, desc, path, current, main, P='', extra='', og=None):
    h = head(title, desc, path, P, extra, og) + '<main id="icerik">\n' + main + '\n</main>\n</body>\n</html>\n'
    return S.apply_shell(h, current, P)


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
    variants = [{'u': P + m['url'], 'n': m['name'], 'c': m['code'], 'i': P + m['images'][0]['sm'],
                 'col': ' - '.join(m['colors']), 'w': wa(f'Merhaba, "{m["name"]}"' + (f' ({m["code"]})' if m['code'] else '') + ' için fiyat ve stok bilgisi almak istiyorum.')} for m in mem]
    v0 = variants[0]
    q = ' '.join([name] + [m['name'] + ' ' + m['code'] + ' ' + ' '.join(m['colors']) for m in mem])
    anchors = ''.join(f'<span class="anchor" id="{lid}" data-v="{i}"></span>' for i, m in enumerate(mem) for lid in m['legacy_ids'])
    sw = ''
    if len(mem) > 1 or first['colors']:
        sw = '<div class="pc-swatches" role="group" aria-label="Renk seçenekleri">' + ''.join(
            f'<button type="button" class="sw" data-v="{i}" aria-pressed="{"true" if i == 0 else "false"}" title="{e(" - ".join(m["colors"]))}" aria-label="{e(" - ".join(m["colors"]))}" style="{swatch(m["colors"])}"></button>'
            for i, m in enumerate(mem)) + (f'<span class="sw-n">{len(mem)} renk</span>' if len(mem) > 1 else f'<span class="sw-n">{e(" - ".join(first["colors"]))}</span>') + '</div>'
    spec = short_spec(first)
    return f'''<article class="pc" data-q="{e(q)}" data-name="{e(name)}" data-order="{first['order']}" data-colors="{e(' '.join(sorted({c for m in mem for c in m['colors']})))}" data-variants="{e(json.dumps(variants, ensure_ascii=False))}">{anchors}
  <a class="pc-img" href="{v0['u']}" tabindex="-1" aria-hidden="true"><img src="{v0['i']}" alt="{e(first['name'])}" width="480" height="480" loading="lazy" decoding="async"></a>
  <div class="pc-body">
    <p class="pc-code" data-code>{e(v0['c']) if v0['c'] else ''}</p>
    <h3 class="pc-name"><a href="{v0['u']}" data-link>{e(name)}</a></h3>
    {f'<p class="pc-spec">{e(spec)}</p>' if spec else ''}
    {sw}
    <div class="pc-actions"><a class="btn btn-dark btn-sm" href="{v0['u']}" data-link>Ürünü İncele</a><a class="pc-ask" href="{v0['w']}" data-ask>{I['wa']}<span>Fiyat sor</span></a></div>
  </div>
</article>'''


# ------------------------------------------------------------------ KATEGORİ SAYFASI
def side_nav(active):
    return ''.join(f'<a href="{c["page"]}"{" aria-current=\"page\"" if c["id"] == active else ""}><span>{e(c["name"])}</span><small>{c["count"]}</small></a>' for c in C['categories'])


def category_page(cat):
    groups = card_groups(cat)
    n_cards = len(groups)
    cards = '\n'.join(card(g) for g in groups)
    fams = [g for g in groups if len(g) > 1]
    fam_note = f'<li><b>{len(fams)}</b> renk seçenekli ürün ailesi</li>' if fams else ''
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
      <ul class="ch-meta"><li><b>{cat["count"]}</b> ürün</li>{fam_note}<li><a href="{support}">{I["headset"]}Teknik destek</a></li></ul>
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
    <div class="filter-slot" data-filter-slot hidden></div>
  </aside>
  <div class="cat-main">
    <div class="toolbar" role="region" aria-label="Liste ayarları">
      <p class="tb-count" aria-live="polite"><b data-count>{n_cards}</b> model gösteriliyor <span class="tb-total">· toplam {cat["count"]} ürün{" (renk seçenekleri dahil)" if fams else ""}</span></p>
      <label class="search tb-search">{I["search"]}<span class="sr">Bu kategoride ara</span><input type="search" placeholder="Bu kategoride ara: ad, kod, renk" data-cat-search></label>
      <label class="tb-sort"><span class="sr">Sırala</span><select data-sort><option value="order">Önerilen sıra</option><option value="az">A → Z</option><option value="za">Z → A</option></select></label>
      <div class="tb-view" role="group" aria-label="Görünüm"><button type="button" data-view="grid" aria-pressed="true" aria-label="Kart görünümü">{ICO["grid"]}</button><button type="button" data-view="list" aria-pressed="false" aria-label="Liste görünümü">{ICO["list"]}</button></div>
    </div>
    <div class="prods-v2" data-prods data-page-size="12">
{cards}
    </div>
    <p class="cat-empty" data-empty hidden>Aramanızla eşleşen ürün yok. <a href="{wa("Merhaba, " + cat["name"] + " grubunda aradığım ürünü bulamadım.")}">Bize sorun</a>, birlikte bulalım.</p>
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
    title = p['name'] + (f' ({p["code"]})' if p['code'] and p['code'] not in p['name'] else '') + f' | {cat["name"]} | İNC Loto'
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
        <div class="qty" role="group" aria-label="Adet"><button type="button" data-qty="-1" aria-label="Adedi azalt">−</button><input type="number" inputmode="numeric" min="1" max="9999" value="1" aria-label="Adet" data-qty-input><button type="button" data-qty="1" aria-label="Adedi artır">+</button></div>
        <a class="btn btn-red btn-lg pd-price" href="{wa(price_text.replace("{ADET}", "1"))}" data-price data-template="{e(price_text)}">Fiyat ve stok bilgisi iste</a>
      </div>
      <div class="pd-alt">
        <a class="btn btn-white" href="{wa(tech_text)}">{ICO["doc"]} Teknik bilgi talep et</a>
        <a class="btn btn-white" href="{P}iletisim.html?konu={quote(cat["name"])}#teklif">{ICO["chat"]} Teklif formu</a>
      </div>
      <p class="pd-help">Fiyat, stok ve teslim bilgisi için yanıt WhatsApp üzerinden verilir. Telefon: <a href="tel:{TEL}">{TEL_H}</a></p>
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
      <p>{'Bu ürün için yayımlanmış ayrıntılı teknik bilgi bulunmuyor. ' if no_info else ''}Teknik çizim, ölçü föyü veya kullanım uygunluğu bilgisi için talebinizi iletin; ürün koduyla birlikte yanıtlayalım.</p>
      <a class="btn btn-dark" href="{wa(tech_text)}">Teknik bilgi talep et</a>
      <a class="link-arrow" href="tel:{TEL}">{TEL_H}</a>
    </div>
  </aside>
</div>
{sim_html}
<div class="pd-sticky" aria-label="Hızlı teklif"><img src="{P}{imgs[0]["sm"]}" alt="" width="48" height="48"><span><b>{e(p["name"])}</b>{f"<small>{e(p['code'])}</small>" if p["code"] else ""}</span><a class="btn btn-red" href="{wa(price_text.replace("{ADET}", "1"))}" data-price data-template="{e(price_text)}">Fiyat iste</a></div>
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
    <dl class="hub-stats"><div><dt>Ürün</dt><dd>{TOTAL}</dd></div><div><dt>Kategori</dt><dd>{len(C["categories"])}</dd></div><div><dt>Renk varyantlı ürün</dt><dd>{fam_total}</dd></div></dl>
    <form class="hub-search" role="search" data-hub-search>
      <label class="sr" for="hub-q">Ürün adı, kodu veya kategori ara</label>
      {I["search"]}<input id="hub-q" type="search" name="q" autocomplete="off" placeholder="Ürün adı, ürün kodu veya kategori ara (ör. LS-G11, kelebek vana)">
      <button class="btn btn-red" type="submit">Ara</button>
    </form>
  </div>
  <div class="hub-mosaic" aria-hidden="true">{mos}</div>
</div></section>
<section class="band hub-cats"><div class="wrap">
  <div class="sec-head"><div><p class="kicker">Ürün kategorileri</p><h2>Kilitleme noktanıza göre seçin</h2></div><p class="hub-note">{len(C["categories"])} kategori · {TOTAL} ürün</p></div>
  <div class="hub-grid">{cards}</div>
</div></section>
<section class="hub-help"><div class="wrap hub-help-grid">
  <div><p class="kicker">Ürün seçiminde destek</p><h2>Aradığınız ürünü bulamadınız mı?</h2><p class="lead">Makine tipini, kilitlenecek noktayı veya elinizdeki ürünün fotoğrafını paylaşın. Uygun kilitleme ekipmanını ürün koduyla birlikte önerelim.</p></div>
  <div class="hub-help-actions">
    <a class="help-card" href="iletisim.html?konu={quote("Ürün seçiminde yardım")}#teklif">{ICO["doc"]}<span><b>Teklif formu</b><small>İhtiyacınızı ayrıntılı yazın</small></span>{S.I["arrow"]}</a>
    <a class="help-card" href="{wa("Merhaba, ürün seçiminde yardım almak istiyorum.")}">{I["wa"]}<span><b>WhatsApp</b><small>Fotoğraf gönderin, hızlı yanıt alın</small></span>{S.I["arrow"]}</a>
    <a class="help-card" href="tel:{TEL}">{I["phone"]}<span><b>{TEL_H}</b><small>Teknik ekiple görüşün</small></span>{S.I["arrow"]}</a>
  </div>
</div></section>
'''
    return page('Ürünler | Endüstriyel Kilitleme ve Etiketleme Ekipmanları | İNC Loto',
                f'{TOTAL} EKED / LOTO ürünü, {len(C["categories"])} kategori: emniyet asma kilitler, devre kesici, vana, kablo ve pnömatik kilitleme, grup kutuları, istasyonlar, etiketler ve setler.',
                'urunler.html', 'urunler.html', main, '', ld(itemlist))


# ------------------------------------------------------------------ YAZ
written = []
def write(rel, txt):
    p = ROOT / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(txt, encoding='utf-8'); written.append(rel)

write('urunler.html', products_hub())
for c in C['categories']:
    write(c['page'], category_page(c))
for old in (ROOT / 'urun').glob('*.html'):
    old.unlink()
for p in C['products']:
    write(p['url'], product_page(p))
for name in ('index.html', 'egitim-ve-danismanlik.html', 'kurumsal.html', 'iletisim.html'):
    f = ROOT / name
    f.write_text(S.apply_shell(f.read_text(encoding='utf-8'), name), encoding='utf-8')

# arama verisi (tek kaynak: catalog.json)
cat_idx = {c['id']: i for i, c in enumerate(C['categories'])}
search = {'cats': [{'n': c['name'], 'p': c['page'], 'img': c['cover'], 'count': c['count']} for c in C['categories']],
          'items': [{'n': p['name'], 'c': cat_idx[p['cat']], 'id': p['id'], 'u': p['url'], 'img': p['images'][0]['sm'],
                     'code': p['code'], 'col': ' - '.join(p['colors']), 'f': FAM_BY[p['family']]['name'] if p.get('family') else ''} for p in C['products']]}
(ROOT / 'assets/data/products.json').write_text(json.dumps(search, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')

# sitemap
static = ['', 'urunler.html', 'egitim-ve-danismanlik.html', 'kurumsal.html', 'iletisim.html'] + [c['page'] for c in C['categories']]
urls = static + [p['url'] for p in C['products']]
(ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{SITE}/{u}</loc></url>\n' for u in urls) + '</urlset>\n', encoding='utf-8')

# vercel: eski incloto.com adresleri -> yeni sayfalar
vc = json.loads((ROOT / 'vercel.json').read_text(encoding='utf-8'))
vc['redirects'] = [{'source': '/tr/urun/:slug', 'destination': '/urun/:slug.html', 'permanent': True},
                   {'source': '/tr/urunler/eku/:cat', 'destination': '/:cat.html', 'permanent': True},
                   {'source': '/tr/urunler', 'destination': '/urunler.html', 'permanent': True},
                   {'source': '/tr/iletisim', 'destination': '/iletisim.html', 'permanent': True},
                   {'source': '/tr/egitim-ve-danismanlik', 'destination': '/egitim-ve-danismanlik.html', 'permanent': True}]
(ROOT / 'vercel.json').write_text(json.dumps(vc, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(f'{len(written)} sayfa yazıldı ({len(C["products"])} ürün detay) · sitemap {len(urls)} adres')
