#!/usr/bin/env python3
"""Kategoriye özel filtre niteliklerini yalnızca doğrulanmış kaynak metinden çıkarır.

Kaynaklar: üreticinin ürün adı (incloto.com) ve ürün sayfasındaki teknik satırlar.
Bir nitelik ancak bu metinlerde açıkça yazıyorsa atanır; yoksa boş kalır (tahmin yok).
Çıktı: tools/catalog.json içine
  products[].attrs  = {grup_anahtarı: [değer, ...]}
  products[].material / dims  (karşılaştırma için, kaynak satırlarından)
  filters[kategori] = [{key, label, values:[{v, slug}]}]
Kullanım: python3 tools/build_attributes.py   (build_catalog.py'den sonra)
"""
import json, re, pathlib, unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
CAT = ROOT / 'tools/catalog.json'
C = json.loads(CAT.read_text(encoding='utf-8'))


def fold(s):
    s = s.replace('İ', 'i').replace('I', 'ı').lower()
    for a, b in (('ı', 'i'), ('ğ', 'g'), ('ü', 'u'), ('ş', 's'), ('ö', 'o'), ('ç', 'c')):
        s = s.replace(a, b)
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', fold(s)).strip('-')


# (grup anahtarı, etiket, [(değer, regex(katlanmış ürün adı üzerinde))])
# Regex'ler yalnızca ürün adında açıkça geçen ifadeleri yakalar.
RULES = {
 'emniyet-asma-kilitler': [
  ('cene-malzemesi', 'Çene malzemesi', [('Çelik', r'celik cene'), ('Plastik', r'plastik cene|ince plastik'), ('Çelik kablo', r'celik kablo')]),
  ('cene-uzunlugu', 'Çene uzunluğu', [('25 mm', r'\b25 ?mm'), ('38 mm', r'\b38 ?mm'), ('76 mm', r'\b76 ?mm')]),
  ('cene-tipi', 'Çene tipi', [('Uzun çene', r'\buzun\b'), ('İnce çene', r'\bince\b')]),
  ('toz-korumasi', 'Toz koruması', [('Toz korumalı', r'toz korumali')]),
  ('kilit-tipi', 'Kilit tipi', [('Kısa gövde', r'kisa govde'), ('Kare tip (alüminyum alaşımlı)', r'kare tip'), ('Kablolu (plastik gövde)', r'plastik govde')]),
 ],
 'elektrik-devre-kesiciler': [
  ('kesici-tipi', 'Kesici / uygulama tipi', [('Minyatür devre kesici (MCB)', r'minyatur|\bmcb\b'), ('Kompakt şalter (MCCB)', r'kompakt'),
     ('Acil stop butonu', r'acil stop'), ('Soket', r'soket'), ('Bıçak / çubuk şalter', r'cubuk salter|bicak'), ('Pano kapağı, buton ve şalter kolu', r'pano kapak'),
     ('Şalter kolu', r'kol kilitleme')]),
  ('boyut', 'Boyut', [('Küçük boy', r'kucuk boy'), ('Büyük boy', r'buyuk boy')]),
  ('gerilim', 'Gerilim (ürün adında)', [('120 / 277 V', r'120 ?/ ?277'), ('480 – 600 V', r'480 ?(v )?(/|ila) ?600'), ('600 V ve üstü', r'600v ve ustu')]),
  ('mekanizma', 'Kilitleme mekanizması', [('Vidalı', r'vidali'), ('Sıkıştırmalı', r'sikistirmali'), ('Yapışkanlı', r'yapis(kanli|tirmali)')]),
  ('model', 'Ürün modeli', [('POS', r'\(pos\)'), ('PIS', r'\(pis\)'), ('POW', r'\(pow\)'), ('TBLO', r'\(tblo\)'), ('Universal', r'universal'), ('Çok kutuplu (3 faz)', r'multi pole')]),
  ('malzeme', 'Malzeme (ürün adında)', [('Alüminyum', r'aluminyum'), ('Polipropilen', r'polipropilen')]),
 ],
 'kablo-kilitleme-ekipmanlari': [
  ('urun-tipi', 'Ürün tipi', [('Çok amaçlı', r'cok amacli|cok fonksiyonlu'), ('Ayarlanabilir', r'ayarlanabilir'), ('Tekerlek tip', r'tekerlek'),
     ('Otomatik geri çekilebilir', r'geri cekilebilir'), ('Akrep tip', r'akrep'), ('Kablo güvenlik kilidi', r'kablo guvenlik kilidi|guvenlik kablosu kilidi')]),
  ('kablo-malzemesi', 'Kablo malzemesi', [('Paslanmaz çelik', r'paslanmaz'), ('Çelik', r'celik yalitim')]),
  ('kaplama', 'Kaplama', [('Vinil kaplı', r'vinil kapli'), ('Kılıflı', r'kilifli'), ('Yalıtımlı', r'yalitim')]),
  ('kablo-uzunlugu', 'Kablo uzunluğu (ürün adında)', [('2 m', r'\b2 ?(mtr|m)\b'), ('2,4 m', r'2[.,]4 ?metre')]),
  ('delik', 'Delik sayısı', [('6 delikli', r'6 delikli')]),
 ],
 'vana-kilitleme-ekipmanlari': [
  ('vana-tipi', 'Vana tipi', [('Küresel vana', r'kuresel'), ('Kelebek vana', r'kelebek'), ('Sürgülü vana', r'surgulu'), ('Universal', r'universal'),
     ('Kör flanş', r'kor flans'), ('Flanşlı küresel vana', r'flansli'), ('Kapak valfi', r'kapak valfi')]),
  ('olcu', 'Ürün ölçüsü', [('Küçük boy', r'kucuk boy'), ('Orta boy', r'orta boy'), ('Büyük boy', r'buyuk boy')]),
  ('ekipman-tipi', 'Kilitleme ekipmanı tipi', [('Ayarlanabilir', r'ayalanabilir|ayarlanabilir'), ('Kablolu', r'kablo ile'), ('Çubuklu', r'cubuklu'),
     ('Kollu', r'kollu'), ('Bariyerli', r'bariyerli')]),
  ('malzeme', 'Malzeme (ürün adında)', [('Çelik', r'celik'), ('Polipropilen', r'polipropilen'), ('Döküm metal', r'dokum metal'), ('Demir', r'demir')]),
 ],
 'kilit-coklandiricilar': [
  ('delik', 'Delik sayısı', [('5 delikli', r'5 delikli'), ('6 delikli', r'6 delikli'), ('12 delikli', r'12 delikli'), ('24 delikli', r'24 delikli')]),
  ('malzeme', 'Malzeme', [('Çelik', r'celik'), ('Alüminyum', r'aluminyum'), ('Plastik', r'plastik(?! sapli)'), ('Naylon', r'naylon')]),
  ('tip', 'Çoklandırıcı tipi', [('Akrep tip', r'akrep'), ('Kelebek tip', r'kelebek'), ('Sürgülü', r'surgulu'), ('Etiketli', r'etiketli'),
     ('Çift başlı', r'cift basli'), ('İletken olmayan', r'iletken olmayan'), ('Vinil kaplı', r'vinil kapli')]),
  ('cene-capi', 'Çene çapı (ürün adında)', [('25 mm', r'\b25 ?mm'), ('38 mm', r'\b38 ?mm')]),
 ],
 'elektrik-ve-pnomatik-kilitleme-ekipmanlari': [
  ('enerji', 'Enerji türü', [('Elektrik', r'elektrik'), ('Pnömatik', r'pnomatik'), ('Gaz', r'\bgaz\b')]),
  ('ekipman-tipi', 'Ekipman tipi', [('Fiş kilidi', r'fis'), ('Hızlı bağlantı kilidi', r'hizli baglanti'), ('Silindir / tank kilidi', r'silindir'),
     ('Gaz kaynağı kilidi', r'gaz kaynagi'), ('Torba kilit', r'torba')]),
  ('malzeme', 'Malzeme (ürün adında)', [('ABS plastik', r'\babs\b'), ('Polistiren', r'polistiren'), ('Plastik', r'plastik silindir')]),
 ],
 'grup-kilit-kutusu': [
  ('kutu-tipi', 'Kutu tipi', [('Grup kilit kutusu', r'grup'), ('Emniyet / güvenlik kilit kutusu', r'(emniyet|guvenlik) (kilidi|kilit|kilitleme) kutusu'),
     ('Kilitleme kiti', r'kiti'), ('Asma kilit istasyonu', r'istasyonu'), ('Loto kutusu', r'loto kutusu')]),
  ('malzeme', 'Malzeme (ürün adında)', [('Çelik', r'celik'), ('Metal', r'metal'), ('Plastik', r'plastik')]),
  ('tasinabilirlik', 'Taşınabilirlik', [('Taşınabilir / portatif', r'tasinabilir|portatif')]),
  ('kapasite', 'Kapasite (ürün adında)', [('12 asma kilit', r'12 asma kilit'), ('Büyük kapasiteli', r'buyuk kapasiteli')]),
 ],
 'lockout-istasyon-canta': [
  ('urun-turu', 'İstasyon / çanta / dolap', [('İstasyon', r'istasyon'), ('Dolap / kabin', r'dolab|kabin'), ('Çanta', r'canta'), ('Torba', r'torba'),
     ('Askı / aparat', r'aski|aparat')]),
  ('kapak', 'Kapak', [('Kapaklı', r'kapakli'), ('Kapaksız', r'kapaksiz')]),
  ('kapasite', 'Kilit kapasitesi (ürün adında)', [('5 veya 10 asma kilit', r'5 veya 10'), ('10 veya 20 asma kilit', r'10 veya 20')]),
  ('montaj', 'Montaj / kullanım', [('Duvara asılabilir / monte', r'duvara'), ('Taşınabilir', r'tasinabilir|bel cantasi')]),
  ('malzeme', 'Malzeme (ürün adında)', [('Plastik', r'plastik'), ('Metal', r'metal'), ('Alüminyum', r'aluminyum')]),
  ('boyut', 'Boyut', [('Küçük boy', r'kucuk boy'), ('Büyük boy', r'buyuk')]),
 ],
 'tehlike-uyari-etiketleri': [
  ('etiket-tipi', 'Etiket tipi', [('Kilitleme etiketi', r'kilitleme etiketi'), ('Güvenlik uyarı etiketi', r'guvenlik uyari'), ('Kimlik etiketi', r'kimlik'),
     ('İskele etiketi', r'iskele')]),
  ('malzeme', 'Malzeme (ürün adında)', [('ABS plastik', r'\babs\b')]),
 ],
 'set-urunler': [
  ('kullanim', 'Kullanım alanı', [('Elektriksel', r'elektri'), ('Mekanik', r'mekanik'), ('Pnömatik', r'pnomatik'), ('Vana', r'vana'),
     ('Universal', r'universal'), ('Kişisel', r'kisisel'), ('Grup', r'grup')]),
  ('set-tipi', 'Set tipi', [('İstasyon seti', r'istasyon'), ('Kutu seti', r'kutusu'), ('Bel çantası seti', r'bel cantasi|3 gozlu')]),
 ],
}

# Teknik satırlardan (kaynak) gelen ölçü filtreleri
SPEC_FILTERS = {
 'tehlike-uyari-etiketleri': ('olcu', 'Ölçü', r'(boyut|ebat)', r'(\d+\s*[x×*]\s*\d+\s*mm)'),
}

MAT_KEY = re.compile(r'^(malzeme|materyal)$', re.I)
DIM_KEY = re.compile(r'(boyut|ebat|ölçü|çap|uzunluk|genişlik|yükseklik|kalınlık)', re.I)

filters = {}
report = []
for cat in C['categories']:
    cid = cat['id']
    prods = [p for p in C['products'] if p['cat'] == cid]
    groups = []
    for p in prods:
        p['attrs'] = {}
        f = fold(p['name'])
        for key, label, vals in RULES.get(cid, []):
            hit = [v for v, rx in vals if re.search(rx, f)]
            if hit:
                p['attrs'][key] = hit
        if p['colors']:
            p['attrs']['renk'] = list(p['colors'])
        if cid in SPEC_FILTERS:
            key, label, krx, vrx = SPEC_FILTERS[cid]
            for k, v in p['specs']:
                if re.search(krx, fold(k)):
                    m = re.search(vrx, v)
                    if m:
                        p['attrs'][key] = [re.sub(r'\s*[x×*]\s*', ' × ', m.group(1)).replace('mm', ' mm').replace('  ', ' ')]
        p['material'] = next((v for k, v in p['specs'] if MAT_KEY.match(k.strip())), '')
        p['dims'] = [[k, v] for k, v in p['specs'] if DIM_KEY.search(k)]
    defs = [(k, l) for k, l, _ in RULES.get(cid, [])]
    if cid in SPEC_FILTERS:
        defs.append(SPEC_FILTERS[cid][:2])
    if any(p['colors'] for p in prods):
        defs.append(('renk', 'Renk'))
    for key, label in defs:
        order = []
        for k, l, vals in RULES.get(cid, []):
            if k == key:
                order = [v for v, _ in vals]
        counts = {}
        for p in prods:
            for v in p['attrs'].get(key, []):
                counts[v] = counts.get(v, 0) + 1
        if key == 'renk':
            order = [c for c in C['colors'] if c in counts]
        if not order:
            order = sorted(counts)
        values = [v for v in order if counts.get(v)]
        covered = sum(1 for p in prods if p['attrs'].get(key))
        # Gerçek verisi olmayan veya ayırt edici olmayan filtreyi gösterme
        if not values or covered < 2 or (len(values) == 1 and covered == len(prods)):
            report.append(f'{cat["name"]}: "{label}" filtresi gösterilmedi (yeterli doğrulanmış veri yok)')
            continue
        groups.append({'key': key, 'label': label, 'values': [{'v': v, 's': slug(v), 'n': counts[v]} for v in values], 'covered': covered})
    filters[cid] = groups

C['filters'] = filters
CAT.write_text(json.dumps(C, ensure_ascii=False, indent=1), encoding='utf-8')
for cid, gs in filters.items():
    n = sum(1 for p in C['products'] if p['cat'] == cid)
    print(f'\n{cid} ({n})')
    for g in gs:
        print(f"  {g['label']} [{g['covered']}/{n}]: " + ', '.join(f"{v['v']}({v['n']})" for v in g['values']))
print('\n' + '\n'.join(report))
