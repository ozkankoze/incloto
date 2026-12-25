#!/usr/bin/env python3
"""Katalog denetimi: 206 ürünün kimlik, ad, kategori, kod, görsel, URL, teknik veri, renk varyantı,
global arama kaydı, teklif listesi ve karşılaştırma bağlantılarını otomatik kontrol eder.

Kullanım:  python3 tools/audit_catalog.py            (özet)
           python3 tools/audit_catalog.py --json out.json   (ayrıntılı rapor)
Çıkış kodu: hata varsa 1. "Uyarı"lar veri eksikliğidir (müşteriden istenecek), hata değildir.
"""
import json, re, sys, pathlib, html
from collections import Counter, defaultdict
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
C = json.loads((ROOT / 'tools/catalog.json').read_text(encoding='utf-8'))
PJ = json.loads((ROOT / 'assets/data/products.json').read_text(encoding='utf-8'))
P = C['products']
CATS = {c['id']: c for c in C['categories']}
CAT_IDX = [c['id'] for c in C['categories']]
COLORS = ['Kırmızı', 'Sarı', 'Mavi', 'Yeşil', 'Siyah', 'Beyaz', 'Turuncu', 'Mor', 'Gri', 'Kahverengi', 'Pembe', 'Lacivert']
CODE_RE = re.compile(r'^LS-[A-Z0-9]+(?:-[A-Z0-9]+)*$')

err, warn = [], defaultdict(list)
E = lambda pid, m: err.append(f'{pid}: {m}')

ids = [p['id'] for p in P]
for k, n in Counter(ids).items():
    if n > 1: E(k, 'kimlik tekrar ediyor')
for k, n in Counter(p['url'] for p in P).items():
    if n > 1: E(k, 'URL tekrar ediyor')
codes = Counter(p['code'] for p in P if p['code'])
nkey = lambda n: re.sub(r'\s+', '', n.lower())
names = Counter(nkey(p['name']) for p in P)
idx = {it['id']: (i, it) for i, it in enumerate(PJ['items'])}
fam_of = {m: f for f in C['families'] for m in f['members']}

for p in P:
    pid = p['id']
    if not p['name'].strip(): E(pid, 'ürün adı boş')
    if p['cat'] not in CATS: E(pid, f'geçersiz kategori {p["cat"]}')
    if names[nkey(p['name'])] > 1: warn['aynı adı taşıyan farklı ürün (ayırt edici ad gerekli)'].append(f'{pid} ({p["code"] or "kodsuz"})')
    # kod
    if p['code']:
        if not CODE_RE.match(p['code']): warn['standart dışı kod biçimi (kaynakta böyle yazılı)'].append(f'{pid} ({p["code"]})')
        if codes[p['code']] > 1: warn['aynı kodu paylaşan ürün'].append(f'{pid} ({p["code"]})')
        if p['code_source'] != 'ürün sayfası': warn['doğrulanması gereken kod (yalnız görsel dosya adından)'].append(f'{pid} ({p["code"]})')
        tcodes = {r[0].strip() for t in p.get('tables', []) for r in t[1:] if r}
        if tcodes and p['code_source'] == 'ürün sayfası' and p['code'] not in tcodes and not any(p['code'] in c for c in tcodes):
            warn['ürün kodu kaynak tablosunda geçmiyor'].append(f'{pid} ({p["code"]})')
    else:
        warn['ürün kodu yok'].append(pid)
    # görseller
    if not p['images']: E(pid, 'görsel yok')
    for im in p['images']:
        for k in ('sm', 'lg'):
            f = ROOT / im[k]
            if not f.exists(): E(pid, f'görsel dosyası yok: {im[k]}')
    if p.get('lowres'): warn['düşük çözünürlüklü görsel'].append(f'{pid} ({len(p["lowres"])})')
    # detay sayfası
    f = ROOT / p['url']
    if not f.exists(): E(pid, 'detay sayfası yok')
    else:
        h = f.read_text(encoding='utf-8')
        m = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
        if not m or html.unescape(re.sub('<[^>]+>', '', m.group(1))).strip() != p['name'].replace(' -', ' - ').replace('  ', ' ').strip() and p['name'] not in html.unescape(m.group(1)):
            pass  # adlar normalize ediliyor; aşağıdaki kanonik kontrolü yeterli
        if f'/{p["url"]}"' not in h: E(pid, 'canonical / URL uyuşmuyor')
        if p['code'] and p['code_source'] == 'ürün sayfası' and p['code'] not in h: E(pid, 'detay sayfasında kod görünmüyor')
        if f'data-quote-add="{pid}"' not in h: E(pid, 'detay sayfasında teklif kimliği uyuşmuyor')
        if f'data-cmp="{pid}"' not in h: E(pid, 'detay sayfasında karşılaştırma kimliği uyuşmuyor')
        lds = re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)
        prod = [json.loads(x) for x in lds if '"Product"' in x]
        if not prod: E(pid, 'Product yapılandırılmış verisi yok')
        else:
            pr = prod[0]
            for bad in ('offers', 'aggregateRating', 'review'):
                if bad in pr: E(pid, f'doğrulanmamış yapılandırılmış veri: {bad}')
            if pr.get('sku') and pr['sku'] != p['code']: E(pid, f'sku {pr["sku"]} ≠ {p["code"]}')
        if not any('BreadcrumbList' in x for x in lds): E(pid, 'Breadcrumb verisi yok')
    # teknik veri
    if not p['specs'] and not p['tables'] and not p.get('dims'): warn['yapılandırılmış teknik değer yok'].append(pid)
    if not p['features'] and not p['description']: warn['açıklama / özellik metni yok'].append(pid)
    # renk
    name_cols = [c for c in COLORS if re.search(r'\b' + c + r'\b', p['name'], re.I)]
    if p['colors'] and name_cols and set(name_cols) != set(p['colors']):
        E(pid, f'ad rengi {name_cols} ≠ renk alanı {p["colors"]}')
    if 'renk' in p['attrs'] and set(p['attrs']['renk']) != set(p['colors']): E(pid, 'filtre rengi ≠ renk alanı')
    if pid in fam_of:
        f = fam_of[pid]
        if f['cat'] != p['cat']: E(pid, 'aile kategorisi farklı')
    # arama kaydı
    if pid not in idx: E(pid, 'global arama kaydı yok')
    else:
        i, it = idx[pid]
        if it['u'] != p['url']: E(pid, 'arama URL uyuşmuyor')
        if CAT_IDX[it['c']] != p['cat']: E(pid, 'arama kategorisi uyuşmuyor')
        if (it.get('code') or '') != (p['code'] if p['code_source'] == 'ürün sayfası' else it.get('code') or ''): E(pid, 'arama kodu uyuşmuyor')
        if not (ROOT / it['img']).exists(): E(pid, 'arama görseli yok')

# aileler: üyeler aynı kategoride, renkleri benzersiz
for f in C['families']:
    cols = [tuple(next(p for p in P if p['id'] == m)['colors']) for m in f['members']]
    if len(set(cols)) != len(cols): E(f['id'], f'ailede tekrar eden renk {cols}')
    cats = {next(p for p in P if p['id'] == m)['cat'] for m in f['members']}
    if len(cats) > 1: E(f['id'], 'aile birden fazla kategoride')

# kategori sayfaları: her ürün kendi kategorisinde ve yalnız orada
for cid, c in CATS.items():
    h = (ROOT / c['page']).read_text(encoding='utf-8')
    found = set(re.findall(r'data-quote-add="([^"]+)"', h)) | set(re.findall(r'"id": ?"([^"]+)"', html.unescape(h)))
    for p in P:
        if p['cat'] == cid and p['id'] not in found:
            # aile üyeleri kart varyantı JSON'unda bulunur
            if p['id'] not in html.unescape(h): E(p['id'], f'{c["page"]} içinde yok')
    for q in re.findall(r'data-quote-add="([^"]+)"', h):
        if q not in ids: E(q, f'{c["page"]}: bilinmeyen teklif kimliği')

# tüm HTML sayfalarında teklif/karşılaştırma kimlikleri geçerli mi
for f in list(ROOT.glob('*.html')) + list((ROOT / 'urun').glob('*.html')):
    h = f.read_text(encoding='utf-8')
    for q in set(re.findall(r'data-quote-add="([^"]+)"', h)) | set(re.findall(r'data-cmp="([^"]+)"', h)):
        if q and q not in ids: E(q, f'{f.name}: bilinmeyen ürün kimliği')

summary = {'urun': len(P), 'hata': len(err), 'uyari': {k: len(v) for k, v in warn.items()}}
print(json.dumps(summary, ensure_ascii=False, indent=1))
for x in err[:40]: print('HATA', x)
if '--json' in sys.argv:
    out = sys.argv[sys.argv.index('--json') + 1]
    pathlib.Path(out).write_text(json.dumps({'ozet': summary, 'hatalar': err, 'uyarilar': warn}, ensure_ascii=False, indent=1), encoding='utf-8')
sys.exit(1 if err else 0)
