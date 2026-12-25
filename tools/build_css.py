#!/usr/bin/env python3
"""Sayfa grubuna göre CSS paketleri üretir (performans).

Kaynak tek dosyadır: assets/css/style.css (düzenleme yalnız burada yapılır).
Her sayfa grubu için, o gruptaki HTML'de veya main.js içinde geçen sınıf adlarını kullanan
kurallar seçilir ve küçültülmüş tek bir dosyaya yazılır:

  assets/css/home.min.css       index.html
  assets/css/katalog.min.css    urunler.html + 10 kategori sayfası
  assets/css/urun.min.css       urun/*.html (206 ürün detay)
  assets/css/kurumsal.min.css   egitim-ve-danismanlik.html, kurumsal.html, iletisim.html, 404
  assets/css/araclar.min.css    teklif-listesi.html, karsilastir.html
  assets/css/style.min.css      tam paket (yedek; hiçbir sayfa grubuna girmeyen sayfalar için)

Güvenlik payı: main.js'te tırnak içinde geçen her sınıf benzeri kelime tüm gruplara "kullanılıyor"
sayılır (JS'in sonradan eklediği durum sınıfları kaybolmasın). Sınıf içermeyen kurallar
(etiket seçiciler, :root, @font-face, @keyframes) her pakete girer.
Kullanım: build_pages.py sonunda otomatik çağrılır; tek başına da çalışır.
"""
import re, pathlib, json
import tinycss2, rcssmin

ROOT = pathlib.Path(__file__).resolve().parent.parent
CLS_RE = re.compile(r'\.(-?[_a-zA-Z][_a-zA-Z0-9-]*)')


def groups():
    cat_pages = [c['page'] for c in json.loads((ROOT / 'tools/catalog.json').read_text(encoding='utf-8'))['categories']]
    return {
        'home': ['index.html'],
        'katalog': ['urunler.html'] + cat_pages,
        'urun': sorted(str(p.relative_to(ROOT)) for p in (ROOT / 'urun').glob('*.html')),
        'kurumsal': ['egitim-ve-danismanlik.html', 'kurumsal.html', 'iletisim.html'],
        'araclar': ['teklif-listesi.html', 'karsilastir.html'],
    }


def page_classes(files):
    out = set()
    for f in files:
        h = (ROOT / f).read_text(encoding='utf-8')
        for m in re.finditer(r'class="([^"]*)"', h):
            out.update(m.group(1).split())
        for m in re.finditer(r"class='([^']*)'", h):
            out.update(m.group(1).split())
        out.update(re.findall(r'class=([A-Za-z][\w-]*)', h))  # tırnaksız
    return out


def js_classes():
    js = (ROOT / 'assets/js/main.js').read_text(encoding='utf-8')
    toks = set()
    for lit in re.findall(r"'([^'\n]*)'|\"([^\"\n]*)\"|`([^`]*)`", js):
        for s in lit:
            toks.update(re.findall(r'[a-zA-Z][a-zA-Z0-9_-]*', s))
    # 'cols-' + n gibi birleştirilerek üretilen sınıflar için önek kaydı
    toks.update(['PREFIX:' + t for t in toks if t.endswith('-')])
    return toks


def strip_not(sel):
    out, i = '', 0
    while True:
        j = sel.find(':not(', i)
        if j < 0:
            return out + sel[i:]
        out += sel[i:j]; k, depth = j + 5, 1
        while k < len(sel) and depth:
            depth += {'(': 1, ')': -1}.get(sel[k], 0); k += 1
        i = k


def rule_used(prelude, used):
    """Seçici listesindeki herhangi bir seçicinin tüm sınıfları kullanılıyorsa kural gerekir."""
    for sel in prelude.split(','):
        sel = re.sub(r'\[[^\]]*\]|"[^"]*"', '', sel)
        sel = strip_not(sel)  # :not(.x) eşleşmesi .x'in yokluğunda da geçerli
        cls = set(CLS_RE.findall(sel))
        prefixes = [u[7:] for u in used if u.startswith('PREFIX:')]
        if not cls or all(c in used or any(c.startswith(pf) for pf in prefixes) for c in cls):
            return True
    return False


def filter_rules(rules, used):
    out = []
    for r in rules:
        if r.type in ('whitespace', 'comment'):
            continue
        if r.type == 'qualified-rule':
            if rule_used(tinycss2.serialize(r.prelude), used):
                out.append(r.serialize())
        elif r.type == 'at-rule' and r.lower_at_keyword in ('media', 'supports') and r.content is not None:
            inner = filter_rules(tinycss2.parse_rule_list(r.content), used)
            if inner:
                out.append('@' + r.at_keyword + tinycss2.serialize(r.prelude) + '{' + ''.join(inner) + '}')
        else:
            out.append(r.serialize())
    return out


def build():
    src = (ROOT / 'assets/css/style.css').read_text(encoding='utf-8')
    rules = tinycss2.parse_stylesheet(src, skip_comments=True, skip_whitespace=True)
    jsc = js_classes()
    sizes = {}
    full = rcssmin.cssmin(src)
    (ROOT / 'assets/css/style.min.css').write_text(full, encoding='utf-8')
    sizes['style'] = len(full)
    for name, files in groups().items():
        used = page_classes(files) | jsc
        css = rcssmin.cssmin(''.join(filter_rules(rules, used)))
        (ROOT / f'assets/css/{name}.min.css').write_text(css, encoding='utf-8')
        sizes[name] = len(css)
    return sizes


GROUP_OF = None


def group_for(path):
    """HTML dosyasının hangi CSS paketini kullanacağı."""
    global GROUP_OF
    if GROUP_OF is None:
        GROUP_OF = {f: g for g, fs in groups().items() for f in fs}
    if path.startswith('urun/'):
        return 'urun'
    return GROUP_OF.get(path or 'index.html', 'style')


if __name__ == '__main__':
    print({k: f'{v / 1024:.1f} KB' for k, v in build().items()})
