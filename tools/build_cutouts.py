#!/usr/bin/env python3
"""Ürün görsellerinden şeffaf arka planlı kesimler üretir (yalnızca beyaz zemin kaldırılır;
ürünün biçimi, rengi ve etiketleri değiştirilmez). Ana sayfa hero ve lockout istasyonu için.
Kaynak: catalog.json'daki ürünün ilk görseli (WebP 960/480)  →  assets/img/cut/<id>.webp
Gereksinim: pip install rembg onnxruntime
"""
import json, pathlib, sys
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent
C = json.loads((ROOT / 'tools/catalog.json').read_text(encoding='utf-8'))
P = {p['id']: p for p in C['products']}
IDS = ['76mm-uzun-celik-cene-emniyet-asma-kilit--kirmizi', '38mm-plastik-cene-emniyet-asma-kilit-sari', '38mm-celik-cene-emniyet-asma-kilit---mavi',
       'plastik-govde-celik-kablo-emniyet-asma-kilit---siyah', '38mm-plastik-cene-emniyet-asma-kilit---yesil', '76mm-uzun-celik-cene-emniyet-asma-kilit---kahverengi',
       '38mm-celik-cene-emniyet-asma-kilit---mor', '76mm-uzun-celik-cene-emniyet-asma-kilit---gri', '38mm-plastik-cene-emniyet-asma-kilit---kirmizi',
       '76mm-uzun-celik-cene-emniyet-asma-kilit---sari', '38mm-plastik-cene-emniyet-asma-kilit---mavi', '38mm-celik-cene-emniyet-asma-kilit--kirmizi',
       'kilitleme-etiketi', '6-delikli-vinil-kapli-celik-cene-38mm-coklandirici', 'akrep-tip-6-delikli-plastik-coklayici',
       'universal-minyatur-salter-kilitleme-ekipmani', 'abs-plastik-elektrik-guvenligi-fis-kilitleme-ekipmani',
       'ayarlanabilir-kuresel-vana-kilitleme-ekipmani-buyuk-boy', 'tekerlek-tip-2mtr-vinil-kapli-kablo-kilitleme-ekipmani',
       'guvenlik-uyari-etiketi', 'kilitleme-etiketi4', '6-delikli-celik-25mm-coklandirici']
OUT = ROOT / 'assets/img/cut'; OUT.mkdir(parents=True, exist_ok=True)
FILL = {'kilitleme-etiketi', 'guvenlik-uyari-etiketi', 'kilitleme-etiketi4'}
SMALL_H = 360  # istasyon ve mobil kartlar için küçük sürüm (<id>-s.webp)


def make_small(pid):
    im = Image.open(OUT / f'{pid}.webp')
    if im.height > SMALL_H:
        im = im.resize((round(im.width * SMALL_H / im.height), SMALL_H), Image.LANCZOS)
    im.save(OUT / f'{pid}-s.webp', 'WEBP', quality=82, method=6)


if sys.argv[1:] == ['--small-only']:
    for pid in IDS: make_small(pid)
    sys.exit()
if len(sys.argv) > 1: IDS = sys.argv[1:]
from rembg import remove, new_session
sess = new_session('isnet-general-use')
meta = {}
for pid in IDS:
    p = P[pid]
    src = ROOT / p['images'][0]['lg']
    im = Image.open(src).convert('RGB')
    cut = remove(im, session=sess)
    if pid in FILL:  # düz etiketler: iç beyaz alanlar ürünün parçasıdır, maskedeki boşlukları doldur
        from scipy.ndimage import binary_fill_holes
        import numpy as np
        m = np.array(cut.split()[-1]) > 24
        m = binary_fill_holes(m)
        cut.putalpha(Image.fromarray((m * 255).astype('uint8')))
        cut = Image.composite(cut, Image.new('RGBA', cut.size, (0, 0, 0, 0)), cut.split()[-1])
        rgb = im.convert('RGBA'); rgb.putalpha(cut.split()[-1]); cut = rgb
    a = cut.split()[-1].point(lambda v: 255 if v > 24 else 0)
    box = a.getbbox()
    cut = cut.crop(box)
    if cut.height > 900:
        cut = cut.resize((round(cut.width * 900 / cut.height), 900), Image.LANCZOS)
    cut.save(OUT / f'{pid}.webp', 'WEBP', quality=86, method=5)
    make_small(pid)
    meta[pid] = {'w': cut.width, 'h': cut.height, 'src_w': p['images'][0]['w']}
    print(pid, cut.size)
mf = ROOT / 'tools/cutouts.json'
old = json.loads(mf.read_text(encoding='utf-8')) if mf.exists() else {}
old.update(meta)
mf.write_text(json.dumps(old, indent=1), encoding='utf-8')
