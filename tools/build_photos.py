#!/usr/bin/env python3
"""Temsili endüstriyel fotoğrafları WebP'ye çevirir (800 / 1400 / 2000 px).
Kaynak: tools/source/photos/<pexels-id>.jpg  (Pexels lisansı, ücretsiz ticari kullanım)
Bu görseller İNC Loto'nun tesisi, çalışanı veya eğitimi DEĞİLDİR; sayfada "Temsili görsel" etiketiyle kullanılır.
"""
import json, pathlib
from PIL import Image, ImageOps
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / 'tools/source/photos', ROOT / 'assets/img/foto'
OUT.mkdir(parents=True, exist_ok=True)
NAMES = {  # pexels id -> dosya adı, açıklama
 '17842832': ('saha-elektrik-panosu', 'Baretli teknisyen elektrik panosunda çalışıyor'),
 '2760241': ('tesis-buyuk-makine', 'Yelekli çalışan tesis içinde büyük bir makine milini gösteriyor'),
 '3862627': ('ekip-makine-basinda', 'Üç kişilik teknik ekip makine başında dizüstü bilgisayarla çalışıyor'),
 '5582597': ('teknik-cizim', 'Teknik çizim üzerinde cetvel ve kalemle çalışma'),
 '8961065': ('saha-denetimi', 'İki teknik personel sahada yapıyı inceliyor'),
 '4483610': ('depo-raflar', 'Düzenli raflarla dolu geniş depo koridoru'),
 '7859953': ('eldivenli-bakim', 'Eldivenli eller bir tesisat ünitesinde bakım yapıyor'),
 '257700': ('rafineri', 'Mavi gökyüzü önünde rafineri kuleleri'),
 '1145434': ('kivilcim-metal', 'Metal kesimi sırasında saçılan kıvılcımlar'),
 '257736': ('sigorta-panosu', 'Elektrik panosundaki sigortalara uzanan el'),
 '2569842': ('endustriyel-borular', 'Kırmızı borular ve vanalarla dolu endüstriyel tesisat'),
}
credits = {}
for pid, (name, alt) in NAMES.items():
    im = ImageOps.exif_transpose(Image.open(SRC / f'{pid}.jpg')).convert('RGB')
    for w in (800, 1400, 2000):
        k = w / im.width
        im.resize((w, round(im.height * k)), Image.LANCZOS).save(OUT / f'{name}-{w}.webp', 'WEBP', quality=78, method=5)
    credits[name] = {'alt': alt, 'kaynak': f'https://www.pexels.com/photo/{pid}/', 'lisans': 'Pexels License', 'w': im.width, 'h': im.height}
(ROOT / 'tools/photo-credits.json').write_text(json.dumps(credits, ensure_ascii=False, indent=1), encoding='utf-8')
print(len(credits), 'fotoğraf')
