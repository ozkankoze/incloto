#!/usr/bin/env python3
"""Merkezi ürün veri modeli: tools/catalog.json

Kaynak: tools/source/incloto_source.json (incloto.com'dan çıkarılan ham veri)
       assets/data/products.json (Aşama 1 arama verisi: eski #u- kimlikleri için)
       <img_src>/  (incloto.com'dan indirilen orijinal görseller)
Üretir: tools/catalog.json, assets/img/p/<slug>-<n>-{480,960}.webp
Kural : Yalnız kaynakta bulunan bilgi kullanılır; hiçbir değer tahmin edilmez.
"""
import hashlib, json, re, sys, pathlib, unicodedata
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMG_SRC = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/src/img')
SRC = json.loads((ROOT / 'tools/source/incloto_source.json').read_text(encoding='utf-8'))
OLD = json.loads((ROOT / 'assets/data/products.json').read_text(encoding='utf-8'))
OUT_IMG = ROOT / 'assets/img/p'
OUT_IMG.mkdir(parents=True, exist_ok=True)

CATS = [
 ('emniyet-asma-kilitler', 'Emniyet Asma Kilitler', 'kapak-emniyet-asma-kilitler.jpg',
  'Çelik ve plastik çeneli, güvenliğe ayrılmış silindirli emniyet asma kilitler. Anahtar tutma özelliği kilidin açık bırakılmasını önler.'),
 ('elektrik-devre-kesiciler', 'Elektrik Devre Kesiciler', 'kapak-elektrik-devre-kesiciler.jpg',
  'Minyatür ve kompakt şalterleri kapalı konumda sabitleyen kilitleme ekipmanları. Tek ve çok kutuplu kesicilere uygun modeller; OEM üretim desteği.'),
 ('kablo-kilitleme-ekipmanlari', 'Kablo Kilitleme Ekipmanları', 'kapak-kablo-kilitleme.jpg',
  'Ayarlanabilir çelik veya vinil kaplı kabloyla birden fazla enerji noktasını tek seferde kilitleyen ekipmanlar.'),
 ('vana-kilitleme-ekipmanlari', 'Vana Kilitleme Ekipmanları', 'kapak-vana-kilitleme.jpg',
  'Küresel, kelebek ve sürgülü vanaları kapalı konumda sabitleyen ayarlanabilir ve universal kilitleme ekipmanları.'),
 ('kilit-coklandiricilar', 'Kilit Çoklandırıcılar', 'kapak-kilit-coklandiricilar.jpg',
  'Aynı enerji noktasına birden fazla çalışanın kendi kilidini takmasını sağlayan çelik, alüminyum ve naylon çoklandırıcılar.'),
 ('elektrik-ve-pnomatik-kilitleme-ekipmanlari', 'Elektrik ve Pnömatik Kilitleme', 'kapak-elektrik-pnomatik.jpg',
  'Elektrik fişleri, pnömatik hızlı bağlantılar ve gaz silindirleri için kilitleme ekipmanları.'),
 ('grup-kilit-kutusu', 'Grup Kilit Kutusu', 'kapak-grup-kilit-kutusu.jpg',
  'Çok kişili bakımlarda anahtarları tek kutuda toplayan taşınabilir grup kilitleme kutuları ve kitleri.'),
 ('lockout-istasyon-canta', 'Lockout İstasyon ve Çanta', 'kapak-lockout-istasyon-canta.jpg',
  'Kilitleme ekipmanını düzenli saklamak ve sahaya taşımak için duvar istasyonları, dolaplar ve çantalar.'),
 ('tehlike-uyari-etiketleri', 'Tehlike Uyarı Etiketleri', 'kapak-tehlike-uyari-etiketleri.jpg',
  'Kilidi kimin, ne zaman ve neden taktığını gösteren kilitleme etiketleri ve güvenlik işaretleri.'),
 ('set-urunler', 'Set Ürünler', 'kapak-set-urunler.jpg',
  'Elektrik, mekanik ve vana işleri için içeriği hazır, kutusundan çıktığı gibi kullanılan LOTO setleri.'),
]

COLORS = {  # ad: (swatch hex, dosya adı belirteçleri)
 'Kırmızı': ('#d4202a', ['RED', 'KIRMIZI']), 'Sarı': ('#f5c400', ['YLW', 'YELLOW', 'SARI', 'SAIR']),
 'Mavi': ('#1f5fbf', ['BLUE', 'MAVI']), 'Yeşil': ('#1f9a4a', ['GRN', 'GREEN', 'YESIL']),
 'Siyah': ('#1b1c1e', ['BLACK', 'SIYAH']), 'Turuncu': ('#f07a1a', ['ORJ', 'ORANGE', 'TURUNCU']),
 'Mor': ('#6b3fa0', ['PRP', 'PURPLE', 'MOR']), 'Gri': ('#8a8f96', ['GRAY', 'GREY', 'GRI']),
 'Kahverengi': ('#6b4428', ['BROWN', 'KAHVE']), 'Beyaz': ('#f4f4f4', ['WHT', 'WHITE', 'BEYAZ']),
}
ALIAS = {'Saır': 'Sarı'}
CNAMES = '|'.join(list(COLORS) + list(ALIAS))
COLOR_TAIL = re.compile(rf'^(.*?\S)\s*[-–]\s*((?:{CNAMES})(?:\s*[-–]\s*(?:{CNAMES}))*)\s*$')


def fold(s):
    s = s.replace('İ', 'I').replace('ı', 'i').upper()
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    return s


def split_color(name):
    m = COLOR_TAIL.match(name)
    if not m:
        return name.strip(), []
    cols = [ALIAS.get(c.strip(), c.strip()) for c in re.split(r'\s*[-–]\s*', m.group(2))]
    return m.group(1).strip(), cols


def tokens_in(path):
    f = fold(path.rsplit('/', 1)[-1])
    found = set()
    for c, (_, toks) in COLORS.items():
        for t in toks:
            if re.search(rf'(?<![A-Z]){t}(?![A-Z])', f):
                found.add(c)
    return found


def code_from_img(path):
    m = re.search(r'(LS-[A-Z0-9]+(?:-[A-Z0-9]+)*)', path.rsplit('/', 1)[-1].upper())
    return m.group(1) if m else ''


def img_file(url):
    return IMG_SRC / (hashlib.md5(url.encode()).hexdigest()[:12] + '.' + url.rsplit('.', 1)[-1].lower())


def render(url, slug, n):
    """Ürünü kırpmadan, oranını koruyarak beyaz kare zemine yerleştirir (görünüm değişmez)."""
    p = img_file(url)
    im = Image.open(p)
    w0, h0 = im.size
    if im.mode in ('P', 'LA', 'RGBA'):
        im = im.convert('RGBA'); bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im); im = bg
    im = im.convert('RGB')
    out = []
    for size in (480, 960):
        if size == 960 and max(w0, h0) < 600:
            out.append(out[-1]); continue
        pad = round(size * 0.06)
        box = size - 2 * pad
        k = min(box / im.width, box / im.height)
        k = min(k, 1.0) if size == 960 else min(k, 1.6)
        r = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
        can = Image.new('RGB', (size, size), (255, 255, 255))
        can.paste(r, ((size - r.width) // 2, (size - r.height) // 2))
        name = f'{slug}-{n}-{size}.webp'
        can.save(OUT_IMG / name, 'WEBP', quality=82, method=5)
        out.append('assets/img/p/' + name)
    return {'sm': out[0], 'lg': out[1], 'w': w0, 'h': h0}


# --- eski (Aşama 1) kimlikleri ada göre eşle
old_by_name = {}
for it in OLD['items']:
    old_by_name.setdefault((OLD['cats'][it['c']]['p'], it['n']), []).append(it['id'])

products, missing, notes = [], [], []
for slug, s in SRC.items():
    cat = s['cat']
    name = s['title'] or s['list_name']
    base, cols = split_color(s['list_name'])
    code = s['code']
    code_src = 'ürün sayfası' if code else ''
    if not code:
        code = code_from_img(s['list_img']) or next((code_from_img(u) for u in s['images'] if code_from_img(u)), '')
        code_src = 'görsel dosya adı' if code else ''
    # görseller: aile içinde başka renge ait olduğu dosya adından anlaşılan görseller elenir
    imgs = s['images'] or [s['list_img']]
    if cols:
        keep = [u for u in imgs if not (tokens_in(u) - set(cols))]
        if not keep:
            notes.append(f'{slug}: galerideki tüm görseller başka renk adı taşıyor, ilk görsel korundu')
            keep = imgs[:1]
        imgs = keep
    imgs = [u for u in imgs if img_file(u).exists() and img_file(u).stat().st_size > 0] or [s['list_img']]
    gallery = [render(u, slug, i + 1) for i, u in enumerate(imgs[:8])]
    lowres = [f'{u.rsplit("/", 1)[-1]} ({g["w"]}×{g["h"]})' for u, g in zip(imgs, gallery) if max(g['w'], g['h']) < 600]
    # özellik satırları: "Anahtar: değer" -> tablo; diğerleri madde
    specs, bullets = [], []
    for line in s['features']:
        m = re.match(r'^([^:]{2,32}):\s*(.+)$', line)
        if m and not m.group(1).strip().isdigit():
            specs.append([m.group(1).strip(), m.group(2).strip()])
        else:
            bullets.append(line)
    fset = set(s['features'])
    desc = [l for l in s['desc'] if l not in fset]
    # seri tablosu: ürün kodu tablodaysa veya tabloda hiç kod yoksa göster; aksi halde tutarsız say
    tables, dropped = [], []
    base_code = re.sub(r'(-[A-Z]{3,5}|DP)$', '', code.upper()) if code else ''
    for t in s['tables']:
        cells = ' '.join(c for r in t for c in r).upper()
        has_codes = re.search(r'LS-[A-Z0-9]', cells)
        if not has_codes or (base_code and base_code in cells):
            tables.append(t)
        else:
            dropped.append(t)
    if dropped:
        notes.append(f'{slug}: kaynak sayfadaki seri tablosu bu ürünün koduyla eşleşmediği için gösterilmedi')
    old_ids = old_by_name.get((f'{cat}.html', s['list_name']), [])
    products.append({
        'id': slug, 'slug': slug, 'url': f'urun/{slug}.html', 'cat': cat, 'order': s['order'],
        'name': name, 'base': base, 'colors': cols, 'code': code, 'code_source': code_src,
        'images': gallery, 'features': bullets, 'specs': specs, 'description': desc,
        'tables': tables, 'similar': s['similar'], 'legacy_ids': old_ids,
        'source_url': s['source_url'], 'lowres': lowres,
    })
    gaps = []
    if not code: gaps.append('ürün kodu')
    if not s['features'] and not desc: gaps.append('açıklama/özellik')
    if not specs: gaps.append('yapılandırılmış teknik değer')
    if len(gallery) < 2: gaps.append('ek görsel')
    missing.append({'slug': slug, 'name': name, 'cat': cat, 'gaps': gaps, 'lowres': lowres})

# --- aileler: aynı kategoride, yalnız renk ekiyle ayrışan ürünler
fam = {}
for p in products:
    if p['colors']:
        fam.setdefault((p['cat'], p['base'].lower().replace(' ', '')), []).append(p)
families = []
for (cat, key), mem in fam.items():
    if len(mem) < 2:
        continue
    mem.sort(key=lambda x: x['order'])
    fid = 'f-' + re.sub(r'[^a-z0-9]+', '-', fold(mem[0]['base']).lower()).strip('-')
    for p in mem:
        p['family'] = fid
    families.append({'id': fid, 'cat': cat, 'name': mem[0]['base'], 'members': [p['id'] for p in mem]})

catalog = {
    'categories': [{'id': c, 'name': n, 'cover': 'assets/img/' + img, 'desc': d, 'page': f'{c}.html'} for c, n, img, d in CATS],
    'colors': {k: v[0] for k, v in COLORS.items()},
    'families': families, 'products': products,
}
(ROOT / 'tools/catalog.json').write_text(json.dumps(catalog, ensure_ascii=False, indent=1), encoding='utf-8')
(ROOT / 'tools/eksik-veri-raporu.json').write_text(json.dumps({'urunler': missing, 'notlar': notes}, ensure_ascii=False, indent=1), encoding='utf-8')
print(f'{len(products)} ürün · {len(families)} aile ({sum(len(f["members"]) for f in families)} varyant) · '
      f'{sum(len(p["images"]) for p in products)} görsel · eski id eşleşmesi {sum(1 for p in products if p["legacy_ids"])}')
print('notlar:', len(notes))
