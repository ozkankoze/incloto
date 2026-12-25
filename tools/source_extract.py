#!/usr/bin/env python3
"""incloto.com kaynak ürün sayfalarından ham veriyi çıkarır.

Girdi : <src>/list.json (kategori listeleri) ve <src>/det/<slug>.html (ürün detay sayfaları)
Çıktı : tools/source/incloto_source.json  (doğrulanabilir ham veri; elle düzenlenmez)
Kullanım: python3 tools/source_extract.py /path/to/src
"""
import html, json, re, sys, pathlib
from html.parser import HTMLParser

SRC = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/src')
OUT = pathlib.Path(__file__).resolve().parent / 'source' / 'incloto_source.json'


def clean(t):
    t = html.unescape(t).replace('\xa0', ' ')
    return re.sub(r'\s+', ' ', t).strip()


def lines(frag):
    frag = re.sub(r'(?is)<table.*?</table>', '\n', frag)
    frag = re.sub(r'(?i)<br\s*/?>', '\n', frag)
    frag = re.sub(r'(?i)</(p|li|div|h\d)>', '\n', frag)
    t = re.sub(r'<[^>]+>', '', frag)
    return [l for l in (clean(x) for x in html.unescape(t).split('\n')) if l]


class TableParser(HTMLParser):
    """Tabloları satır/sütun listesine çevirir; rowspan/colspan hücrelerini yayar."""
    def __init__(self):
        super().__init__(); self.tables = []; self.stack = []
    def handle_starttag(self, tag, a):
        a = dict(a)
        if tag == 'table':
            self.stack.append({'rows': [], 'row': None, 'cell': None})
        elif not self.stack:
            return
        elif tag == 'tr':
            self.stack[-1]['row'] = []
        elif tag in ('td', 'th'):
            self.stack[-1]['cell'] = {'t': '', 'rs': int(a.get('rowspan', 1) or 1), 'cs': int(a.get('colspan', 1) or 1)}
        elif tag == 'br' and self.stack[-1]['cell'] is not None:
            self.stack[-1]['cell']['t'] += ' / '
    def handle_endtag(self, tag):
        if not self.stack:
            return
        cur = self.stack[-1]
        if tag in ('td', 'th') and cur['cell'] is not None:
            cur['cell']['t'] = clean(cur['cell']['t']).strip(' /')
            cur['row'].append(cur['cell']); cur['cell'] = None
        elif tag == 'tr' and cur['row'] is not None:
            cur['rows'].append(cur['row']); cur['row'] = None
        elif tag == 'table':
            self.tables.append(self.expand(self.stack.pop()['rows']))
    def handle_data(self, d):
        if self.stack and self.stack[-1]['cell'] is not None:
            self.stack[-1]['cell']['t'] += d
    @staticmethod
    def expand(rows):
        grid, pending = [], {}
        for r in rows:
            out, ci, cells = [], 0, list(r)
            while cells or ci in pending:
                if ci in pending:
                    txt, left = pending[ci]; out.append(txt)
                    pending[ci] = (txt, left - 1)
                    if pending[ci][1] <= 0: del pending[ci]
                    ci += 1; continue
                c = cells.pop(0)
                for k in range(c['cs']):
                    out.append(c['t'])
                    if c['rs'] > 1: pending[ci] = (c['t'], c['rs'] - 1)
                    ci += 1
            if any(x for x in out): grid.append(out)
        return grid


lst = json.loads((SRC / 'list.json').read_text(encoding='utf-8'))
res = {}
for cat, items in lst.items():
    for order, it in enumerate(items):
        slug = it['href'].rsplit('/', 1)[-1]
        s = (SRC / 'det' / f'{slug}.html').read_text(encoding='utf-8')
        h1 = re.search(r'<h1 id="body_h_title">(.*?)</h1>', s, re.S)
        code = re.search(r'Ürün Kodu:</strong>\s*(.*?)</span>', s, re.S)
        feat = re.search(r'<h3>Özellikleri</h3>(.*?)<div class="buy-checkbox-btn">', s, re.S)
        desc = re.search(r'<div class="table-responsive">(.*?)</div>\s*</div>\s*</div>\s*</div>', s, re.S)
        gal = re.search(r'pro-dec-big-img-slider">(.*?)<div class="product-dec-slider', s, re.S)
        big = [html.unescape(x) for x in re.findall(r'href="(/Upload/[^"]+)"', gal.group(1))] if gal else []
        sim = re.search(r'id="body_div_benzer_urunler"(.*?)</section>', s, re.S)
        similar = [h.rsplit('/', 1)[-1] for h in re.findall(r'<a href="(/tr/urun/[^"]+)"', sim.group(1))] if sim else []
        tables = []
        if desc:
            tp = TableParser(); tp.feed(desc.group(1)); tables = [t for t in tp.tables if t]
        res[slug] = {
            'cat': cat, 'order': order, 'list_name': it['name'], 'list_img': it['img'],
            'title': clean(h1.group(1)) if h1 else '',
            'code': clean(code.group(1)) if code else '',
            'features': lines(feat.group(1)) if feat else [],
            'desc': lines(desc.group(1)) if desc else [],
            'tables': tables, 'images': list(dict.fromkeys(big)), 'similar': similar,
            'source_url': 'https://www.incloto.com' + it['href'],
        }
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
print(len(res), 'ürün ·', sum(1 for r in res.values() if r['tables']), 'tablolu ·', sum(len(r['images']) for r in res.values()), 'görsel')
