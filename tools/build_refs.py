#!/usr/bin/env python3
"""incloto.com/tr/referanslar sayfasında yayımlanan referans logolarını boyutlandırır (logo görünümü değiştirilmez).
Kaynak: tools/source/refs  →  assets/img/ref/<ad>.webp  +  tools/refs.json (ad, dosya, zemin rengi)
"""
import json, pathlib
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / 'tools/source/refs', ROOT / 'assets/img/ref'
OUT.mkdir(parents=True, exist_ok=True)
NAMES = [('Tupraslogo.jpg', 'Tüpraş'), ('enerjisalogo.jpg', 'Enerjisa'), ('ref1.jpg', 'Turkcell'), ('ref11.png', 'Henkel'), ('ref16.jpg', 'Erdemir'),
 ('ref12.jpg', 'SASA Polyester'), ('ref5.png', 'Rönesans Holding'), ('ref9.jpg', 'Evyap'), ('ref2.png', 'Banvit'), ('ref20.png', 'Kastamonu'),
 ('ref3.jpg', 'MMK Metalurji'), ('ref4.jpg', 'Çimentaş'), ('ref8.jpg', 'Ficosa'), ('ref10.jpg', 'Tarkett Aspen'), ('ref6.png', 'Aşkale Çimento'),
 ('ref7.png', 'İSPARK'), ('ref18.png', 'Demak Group'), ('somcim-logo.jpg', 'Somçim'), ('ref17.png', 'Yarış'), ('ref19.png', 'Opsan'),
 ('POELSAN.jpg', 'Poelsan'), ('SOLUFERT.jpg', 'Solufert'), ('egis.jpg', 'Egis'), ('MODERN.jpg', 'Modern Ambalaj'), ('ref15.jpg', 'Fater')]
out = []
for f, name in NAMES:
    im = Image.open(SRC / f)
    im = im.convert('RGBA')
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im); im = bg.convert('RGB')
    c = im.getpixel((1, 1))
    im.thumbnail((360, 180), Image.LANCZOS)
    slug = f.rsplit('.', 1)[0].lower()
    im.save(OUT / f'{slug}.webp', 'WEBP', quality=88)
    out.append({'n': name, 'f': f'assets/img/ref/{slug}.webp', 'bg': '#%02x%02x%02x' % c, 'w': im.width, 'h': im.height})
(ROOT / 'tools/refs.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print(len(out), 'logo')
