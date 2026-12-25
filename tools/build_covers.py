#!/usr/bin/env python3
"""Kategori kapak görsellerinin (assets/img/kapak-*.jpg) WebP sürümleri: 120 / 480 / 900 px."""
import pathlib
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent
for f in sorted((ROOT / 'assets/img').glob('kapak-*.jpg')):
    im = Image.open(f).convert('RGB')
    for w in (120, 480, 900):
        im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(f.with_name(f'{f.stem}-{w}.webp'), 'WEBP', quality=80, method=5)
    print(f.name, im.size)
# Ana sayfa hero arka planı: dekoratif, düşük opaklıkta kullanıldığı için gri tonlu ve sıkıştırılmış hafif sürüm
src = ROOT / 'tools/source/photos/2569842.jpg'
from PIL import ImageFilter
im = Image.open(src).convert('L').filter(ImageFilter.GaussianBlur(2.2)).convert('RGB')
for w in (720, 1280, 1920):
    im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(ROOT / f'assets/img/foto/hero-bg-{w}.webp', 'WEBP', quality=45, method=6)
