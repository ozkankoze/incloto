#!/usr/bin/env python3
"""Bir ürünün görsellerini ekler veya değiştirir (bakım aracı).

Kullanım:
  python3 tools/urun_gorseli.py <ürün-id> foto1.jpg [foto2.png ...]          # görselleri DEĞİŞTİR
  python3 tools/urun_gorseli.py <ürün-id> --ekle foto3.jpg                    # mevcutların sonuna EKLE

Ne yapar: Görseli kırpmadan, oranını koruyarak beyaz kare zemine yerleştirir (ürünün görünümü
değişmez) ve assets/img/p/<ürün-id>-<n>-{480,960}.webp dosyalarını üretir; catalog.json'daki
"images" alanını günceller (önce tools/catalog.json.bak yedeği alınır).
Sonra:  python3 tools/build_pages.py
Not: 600 px'ten küçük kaynak görseller "lowres" listesine yazılır (müşteriden yüksek çözünürlüklü görsel istenmeli).
"""
import json, sys, shutil, pathlib
from PIL import Image, ImageOps

ROOT = pathlib.Path(__file__).resolve().parent.parent
CAT = ROOT / 'tools/catalog.json'
OUT = ROOT / 'assets/img/p'


def render(src, pid, n):
    im = ImageOps.exif_transpose(Image.open(src))
    w0, h0 = im.size
    if im.mode in ('P', 'LA', 'RGBA'):
        im = im.convert('RGBA'); bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im); im = bg
    im = im.convert('RGB')
    out = []
    for size in (480, 960):
        if size == 960 and max(w0, h0) < 600:
            out.append(out[-1]); continue
        pad = round(size * 0.06); box = size - 2 * pad
        k = min(box / im.width, box / im.height)
        k = min(k, 1.0) if size == 960 else min(k, 1.6)
        r = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
        can = Image.new('RGB', (size, size), (255, 255, 255))
        can.paste(r, ((size - r.width) // 2, (size - r.height) // 2))
        name = f'{pid}-{n}-{size}.webp'
        can.save(OUT / name, 'WEBP', quality=82, method=5)
        out.append('assets/img/p/' + name)
    return {'sm': out[0], 'lg': out[1], 'w': w0, 'h': h0}, max(w0, h0) < 600


def main():
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(1)
    pid, files = sys.argv[1], sys.argv[2:]
    append = files[0] == '--ekle'
    if append: files = files[1:]
    C = json.loads(CAT.read_text(encoding='utf-8'))
    p = next((x for x in C['products'] if x['id'] == pid), None)
    if not p:
        sys.exit(f'Ürün bulunamadı: {pid}')
    shutil.copy(CAT, CAT.with_suffix('.json.bak'))
    imgs = list(p['images']) if append else []
    low = list(p.get('lowres', [])) if append else []
    for f in files:
        meta, is_low = render(f, pid, len(imgs) + 1)
        imgs.append(meta)
        if is_low: low.append(meta['sm'])
        print('eklendi:', meta['sm'], f'({meta["w"]}×{meta["h"]})', '— düşük çözünürlük' if is_low else '')
    p['images'], p['lowres'] = imgs, low
    CAT.write_text(json.dumps(C, ensure_ascii=False, indent=1), encoding='utf-8')
    print('catalog.json güncellendi. Şimdi: python3 tools/build_pages.py')


if __name__ == '__main__':
    main()
