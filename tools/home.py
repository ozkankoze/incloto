"""Aşama 5: Ana sayfa (index.html). build_pages.py içinden home.build(ctx) ile çağrılır.

Tüm ürün bilgileri (ad, kod, kategori, sayılar, görseller) tools/catalog.json'dan gelir.
Ürün kesimleri: assets/img/cut/<ürün-id>.webp (tools/build_cutouts.py; yalnız beyaz zemin kaldırıldı).
"""
import json, html, pathlib
from urllib.parse import quote

ROOT = pathlib.Path(__file__).resolve().parent.parent
e = html.escape
CUT = json.loads((ROOT / 'tools/cutouts.json').read_text(encoding='utf-8'))
PHOTOS = json.loads((ROOT / 'tools/photo-credits.json').read_text(encoding='utf-8'))

LOCKS = ['76mm-uzun-celik-cene-emniyet-asma-kilit--kirmizi', '38mm-plastik-cene-emniyet-asma-kilit-sari', '38mm-celik-cene-emniyet-asma-kilit---mavi',
         'plastik-govde-celik-kablo-emniyet-asma-kilit---siyah', '38mm-plastik-cene-emniyet-asma-kilit---yesil', '76mm-uzun-celik-cene-emniyet-asma-kilit---kahverengi',
         '38mm-celik-cene-emniyet-asma-kilit---mor', '76mm-uzun-celik-cene-emniyet-asma-kilit---gri', '38mm-plastik-cene-emniyet-asma-kilit---kirmizi']
TAGS = ['kilitleme-etiketi', 'guvenlik-uyari-etiketi', 'kilitleme-etiketi4']
HASPS = ['6-delikli-vinil-kapli-celik-cene-38mm-coklandirici', '6-delikli-celik-25mm-coklandirici', 'akrep-tip-6-delikli-plastik-coklayici']
EQUIP = ['universal-minyatur-salter-kilitleme-ekipmani', 'abs-plastik-elektrik-guvenligi-fis-kilitleme-ekipmani',
         'ayarlanabilir-kuresel-vana-kilitleme-ekipmani-buyuk-boy', 'tekerlek-tip-2mtr-vinil-kapli-kablo-kilitleme-ekipmani']
HERO = ['76mm-uzun-celik-cene-emniyet-asma-kilit---sari', '38mm-plastik-cene-emniyet-asma-kilit---mavi',
        '38mm-celik-cene-emniyet-asma-kilit--kirmizi', 'plastik-govde-celik-kablo-emniyet-asma-kilit---siyah']


def cut(pid, h, cls='', eager=False, alt='', small=False, sizes=None, preload_hint=False):
    """small=True: 360 px yüksekliğindeki hafif sürüm (<id>-s.webp). sizes verilirse srcset ile ikisi birden."""
    m = CUT[pid]
    w = round(m['w'] * h / m['h'])
    sw = round(m['w'] * min(360, m['h']) / m['h'])
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    if sizes:
        src = f'src="assets/img/cut/{pid}.webp" srcset="assets/img/cut/{pid}-s.webp {sw}w, assets/img/cut/{pid}.webp {m["w"]}w" sizes="{sizes}"'
    else:
        src = f'src="assets/img/cut/{pid}{"-s" if small else ""}.webp"'
    return f'<img class="{cls}" {src} alt="{e(alt)}" width="{w}" height="{h}" {load}>'


def photo_img(name, sizes, eager=False, cls=''):
    p = PHOTOS[name]
    src = ', '.join(f'assets/img/foto/{name}-{w}.webp {w}w' for w in (800, 1400, 2000))
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return f'<img class="{cls}" src="assets/img/foto/{name}-1400.webp" srcset="{src}" sizes="{sizes}" alt="" width="2000" height="{round(2000 * p["h"] / p["w"])}" {load}>'


def build(ctx):
    S, C, page, I, ICO, wa, TOTAL = ctx['S'], ctx['C'], ctx['page'], ctx['I'], ctx['ICO'], ctx['wa'], ctx['TOTAL']
    CAT_BY, P_BY, card, ld, SITE, FAM_BY = ctx['CAT_BY'], ctx['P_BY'], ctx['card'], ctx['ld'], ctx['SITE'], ctx['FAM_BY']
    cats = C['categories']
    n_cats, n_fam = len(cats), len(C['families'])
    n_var = sum(len(f['members']) for f in C['families'])
    A = S.I['arrow']

    def item(pid):
        p = P_BY[pid]; c = CAT_BY[p['cat']]
        return {'id': pid, 'n': p['name'], 'k': p['code'], 'c': c['name'], 'cp': c['page'], 'u': p['url'], 'i': p['images'][0]['sm'],
                'col': ' - '.join(p['colors'])}

    # ------------------------------------------------------------ HERO
    hero_imgs = ''
    for i, pid in enumerate(HERO):
        hero_imgs += f'<a class="hp hp-{i + 1}" href="{P_BY[pid]["url"]}" aria-label="{e(P_BY[pid]["name"])}{" – " + e(P_BY[pid]["code"]) if P_BY[pid]["code"] else ""}">{cut(pid, 760, eager=True, sizes='(max-width: 899px) 22vw, 150px')}</a>'
    hero_list = ''.join(f'<li><a href="{P_BY[pid]["url"]}">{e(P_BY[pid]["code"] or P_BY[pid]["name"])}</a></li>' for pid in HERO)
    strip = f'''<div class="hstrip"><div class="wrap hstrip-in">
      <ul class="hstats" aria-label="Katalog bilgileri">
        <li><b>{TOTAL}</b><span class="hs-l">Ürün</span><span class="hs-s">tek katalogda, detay sayfalarıyla</span></li>
        <li><b>{n_cats}</b><span class="hs-l">Kategori</span><span class="hs-s">asma kilitten set ürünlere</span></li>
        <li><b>{n_fam}</b><span class="hs-l">Renk seçenekli aile</span><span class="hs-s">{n_var} renk varyantı</span></li>
      </ul>
      <a class="hstrip-link" href="urunler.html">Kataloğu açın {A}</a>
    </div></div>'''
    hero = f'''
<section class="hx" aria-labelledby="hx-t">
  <div class="hx-bg" aria-hidden="true"><img src="assets/img/foto/hero-bg-1280.webp" srcset="assets/img/foto/hero-bg-720.webp 720w, assets/img/foto/hero-bg-1280.webp 1280w, assets/img/foto/hero-bg-1920.webp 1920w" sizes="(max-width: 899px) 40vw, 100vw" alt="" width="1920" height="1280" fetchpriority="high"></div>
  <span class="ph-note hx-note">Arka plan: temsili görsel · Ürünler: gerçek İNC Loto ürünleri</span>
  <div class="wrap hx-grid">
    <div class="hx-text">
      <p class="hx-kicker">EKED / LOTO ekipmanları · Eğitim · Teknik danışmanlık</p>
      <h1 id="hx-t">Endüstriyel güvenlikte <span>kontrol sizde.</span></h1>
      <p class="hx-lead">EKED / LOTO ekipmanları, tesisinize özel kilitleme çözümleri, eğitim ve teknik danışmanlık.</p>
      <div class="hx-ctas"><a class="btn btn-red btn-lg" href="urunler.html">Ürünleri Keşfet {A}</a><a class="btn btn-outline-light btn-lg" href="iletisim.html?tur=proje#talep">Projeniz İçin Teklif Al</a></div>
      <form class="hx-search" role="search" data-hub-search>
        <label class="sr" for="hx-q">Ürün adı, ürün kodu veya kategori ara</label>
        {I["search"]}<input id="hx-q" type="search" name="q" autocomplete="off" placeholder="Ürün adı veya kodu ara" data-ph-wide="Ürün adı, kodu veya kategori (ör. LS-G01, vana)">
        <button class="btn btn-white btn-sm" type="submit">Ara</button>
      </form>
    </div>
    <div class="hx-stage">
      <div class="hx-glow" aria-hidden="true"></div>
      <div class="hx-products">{hero_imgs}</div>
      <div class="hx-floor" aria-hidden="true"></div>
      <div class="hx-cap"><span>Görseldeki ürünler</span><ul>{hero_list}</ul></div>
    </div>
  </div>
  {strip}
</section>'''

    # ------------------------------------------------------------ İSTASYON
    data = {pid: item(pid) for pid in LOCKS + TAGS + HASPS + EQUIP}

    def si(pid, h, cls='si'):
        d = data[pid]
        label = d['n'] + (f' – {d["k"]}' if d['k'] else '')
        return f'<a class="{cls}" href="{d["u"]}" data-sid="{pid}" aria-label="{e(label)}">{cut(pid, h, small=True)}</a>'
    hooks = ''.join(f'<li class="hook">{si(pid, 230 if "76mm" in pid or "kablo" in pid else 190)}</li>' for pid in LOCKS)
    tags = ''.join(si(pid, 120) for pid in TAGS)
    hasps = ''.join(si(pid, 170 if 'akrep' not in pid else 190) for pid in HASPS)
    equip = ''.join(si(pid, 110 if 'kablo' not in pid else 100) for pid in EQUIP)
    groups = [('Emniyet kilitleri', LOCKS, 'emniyet-asma-kilitler.html'), ('Çoklandırıcılar', HASPS, 'kilit-coklandiricilar.html'),
              ('Uyarı etiketleri', TAGS, 'tehlike-uyari-etiketleri.html'), ('Kilitleme ekipmanları', EQUIP, 'urunler.html')]
    mob = ''
    for gi, (gname, ids, gpage) in enumerate(groups):
        tiles = ''.join(f'<li><button type="button" class="mt" data-sid="{pid}" aria-pressed="false" aria-label="{e(data[pid]["n"])}{" – " + e(data[pid]["k"]) if data[pid]["k"] else ""}">{cut(pid, 150, small=True)}<span>{e(data[pid]["col"] or data[pid]["k"] or data[pid]["n"].split(" ")[0])}</span></button></li>' for pid in ids)
        mob += f'''<section class="mg" aria-labelledby="mg-{gi}"><div class="mg-head"><h3 id="mg-{gi}">{gname}</h3><span class="mg-pos" data-mg-pos aria-hidden="true">1–2 / {len(ids)}</span>
          <span class="mg-nav"><button type="button" class="mg-btn" data-mg-step="-1" aria-label="{gname}: önceki ürünler">‹</button><button type="button" class="mg-btn" data-mg-step="1" aria-label="{gname}: sonraki ürünler">›</button></span></div>
          <ul class="mg-track" data-mg-track>{tiles}</ul>
          <div class="mg-info" data-mg-info aria-live="polite"><p class="mg-hint">Bilgi için bir ürüne dokunun. <a href="{gpage}">Tümünü görün</a></p></div></section>'''
    station = f'''
<section class="stx" id="istasyon" aria-labelledby="stx-t"><div class="wrap">
  <div class="stx-head reveal"><div><p class="kicker">İnteraktif lockout istasyonu</p><h2 id="stx-t">İstasyondaki her ürün, kataloğumuzdaki gerçek bir ürün.</h2></div>
  <p class="stx-sub">Bir ürünün üzerine gelin veya dokunun; adını ve varsa ürün kodunu görün, detay sayfasına geçin.</p></div>
  <div class="stx-grid" data-station='{e(json.dumps(data, ensure_ascii=False))}'>
    <div class="board" role="group" aria-label="Lockout istasyonu">
      <i class="scr s1"></i><i class="scr s2"></i><i class="scr s3"></i><i class="scr s4"></i>
      <div class="board-top"><b>LOCKOUT STATION</b><span>İNC Loto</span></div>
      <ul class="hooks">{hooks}</ul>
      <div class="bays">
        <div class="bay bay-tags"><div class="bay-in tagpocket">{tags}</div><p class="bay-l">Uyarı etiketleri</p></div>
        <div class="bay bay-hasps"><span class="peg"></span><div class="bay-in">{hasps}</div><p class="bay-l">Çoklandırıcılar</p></div>
        <div class="bay bay-equip"><div class="bay-in shelf">{equip}</div><span class="lip"></span><p class="bay-l">Kilitleme ekipmanları</p></div>
      </div>
    </div>
    <aside class="sinfo" data-sinfo aria-live="polite">
      <div class="sinfo-def"><p class="sinfo-k">İstasyonda {len(data)} ürün</p><h3>Bir ürün seçin</h3><p>Masaüstünde üzerine gelin, dokunmatik ekranda dokunun. Ürünün adı, varsa doğrulanmış kodu ve detay sayfası burada görünür.</p>
      <ul class="sinfo-cats"><li><a href="emniyet-asma-kilitler.html">Emniyet Asma Kilitler</a></li><li><a href="kilit-coklandiricilar.html">Kilit Çoklandırıcılar</a></li><li><a href="tehlike-uyari-etiketleri.html">Tehlike Uyarı Etiketleri</a></li><li><a href="lockout-istasyon-canta.html">Lockout İstasyon ve Çanta</a></li></ul></div>
      <div class="sinfo-card" data-sinfo-card hidden></div>
    </aside>
  </div>
  <div class="stx-mobile">{mob}</div>
</div></section>'''

    # ------------------------------------------------------------ KATEGORİLER
    tiles = ''
    for i, c in enumerate(cats):
        cls = 'cx-big' if i == 0 else ('cx-wide' if i == len(cats) - 1 else '')
        desc = f'<span class="cx-d">{e(c["desc"])}</span>' if cls else ''
        tiles += f'''<a class="cx {cls}" href="{c["page"]}"><span class="cx-img"><img src="{c["cover"]}" alt="" width="900" height="900" loading="lazy" decoding="async"></span>
          <span class="cx-t"><span class="cx-n">{i + 1:02d}</span><b>{e(c["name"])}</b>{desc}<span class="cx-c">{c["count"]} ürün</span></span><span class="cx-go" aria-hidden="true">{A}</span></a>'''
    catsec = f'''
<section class="cxs" aria-labelledby="cxs-t"><div class="wrap">
  <div class="sec-head"><div><p class="kicker">Ürün grupları</p><h2 id="cxs-t">{n_cats} kategoride {TOTAL} ürün.</h2></div><a class="link-arrow" href="urunler.html">Tüm ürünleri görün {A}</a></div>
  <div class="cx-grid reveal">{tiles}</div>
</div></section>'''

    # ------------------------------------------------------------ İHTİYACA GÖRE KEŞİF
    def catlink(cid, q='', label=None):
        c = CAT_BY[cid]
        n = c['count']
        if q:
            k, v = q.split('=')
            grp = next(g for g in C['filters'][cid] if g['key'] == k)
            n = next(x['n'] for x in grp['values'] if x['s'] == v)
        thumbs = ''.join(f'<img src="{p["images"][0]["sm"]}" alt="" width="480" height="480" loading="lazy">' for p in
                         [p for p in c['items'] if (not q or v in [S.slug(x) for x in p['attrs'].get(k, [])])][:3])
        href = c['page'] + (f'?{q}' if q else '')
        return f'<a class="dx-cat" href="{href}"><span class="dx-th" aria-hidden="true">{thumbs}</span><span><b>{e(label or c["name"])}</b><small>{n} ürün</small></span>{A}</a>'
    needs = [('Elektrik panoları ve devre kesiciler', 'sigorta-panosu', 'Minyatür ve kompakt şalterler, butonlar, soketler ve elektrik fişleri için kilitleme ekipmanları.',
              [catlink('elektrik-devre-kesiciler'), catlink('elektrik-ve-pnomatik-kilitleme-ekipmanlari', 'enerji=elektrik', 'Elektrik fişi kilitleri')]),
             ('Vana sistemleri', 'endustriyel-borular', 'Küresel, kelebek ve sürgülü vanalar ile kör flanşlar için kilitleme ekipmanları.',
              [catlink('vana-kilitleme-ekipmanlari'), catlink('vana-kilitleme-ekipmanlari', 'vana-tipi=kuresel-vana', 'Küresel vana kilitleri')]),
             ('Pnömatik ekipmanlar', 'eldivenli-bakim', 'Pnömatik hızlı bağlantılar, silindir ve tank kilitleme ekipmanları.',
              [catlink('elektrik-ve-pnomatik-kilitleme-ekipmanlari', 'enerji=pnomatik', 'Pnömatik kilitleme ekipmanları')]),
             ('Birden fazla kilitleme noktası', 'saha-denetimi', 'Tek bir kabloyla birden fazla enerji noktasını kilitlemeye yarayan ayarlanabilir kablo kilitleri.',
              [catlink('kablo-kilitleme-ekipmanlari')]),
             ('Grup kilitleme', 'tesis-buyuk-makine', 'Bir noktaya birden çok çalışanın kilidini takmak için çoklandırıcılar ve anahtarların toplandığı grup kilit kutuları.',
              [catlink('kilit-coklandiricilar'), catlink('grup-kilit-kutusu')]),
             ('Hazır EKED setleri', 'depo-raflar', 'İçeriği hazır kilitleme setleri, istasyonlar ve taşıma çantaları.',
              [catlink('set-urunler'), catlink('lockout-istasyon-canta')])]
    tabs = ''.join(f'<button type="button" role="tab" id="dx-tab-{i}" aria-controls="dx-p-{i}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}"><span>{i + 1:02d}</span>{t}</button>' for i, (t, *_r) in enumerate(needs))
    panels = ''
    for i, (t, ph, d, links) in enumerate(needs):
        panels += f'''<div class="dx-p" role="tabpanel" id="dx-p-{i}" aria-labelledby="dx-tab-{i}" tabindex="0"{"" if i == 0 else " hidden"}>
          <figure class="dx-ph">{photo_img(ph, '(min-width:900px) 40vw, 100vw')}<figcaption class="ph-note">Temsili görsel</figcaption></figure>
          <div class="dx-body"><h3>{t}</h3><p>{d}</p><div class="dx-cats">{"".join(links)}</div></div></div>'''
    discover = f'''
<section class="dx" aria-labelledby="dx-t"><div class="wrap">
  <div class="dx-head"><div><p class="kicker kicker-dark">İhtiyacınıza göre keşfedin</p><h2 id="dx-t">Hangi ekipmanı kilitlemek istiyorsunuz?</h2></div>
  <p>Kullanım alanını seçin, ilgili ürün gruplarına geçin. Bu yönlendirme ürün grubunu bulmanıza yardımcı olur; ekipmanınıza uygunluk ölçü ve model bilgisiyle teyit edilmelidir.</p></div>
  <div class="dx-grid reveal">
    <div class="dx-tabs" role="tablist" aria-label="Kilitlenecek ekipman">{tabs}</div>
    <div class="dx-panels">{panels}</div>
  </div>
  <p class="dx-help"><span>Emin değil misiniz? Makinenizin veya noktanın fotoğrafını paylaşın, doğru ürünü birlikte seçelim.</span><a class="btn btn-white btn-sm" href="iletisim.html?tur=proje#talep">Teknik destek alın</a><a class="btn btn-outline-light btn-sm" href="{wa("Merhaba, kilitleme ekipmanı seçiminde teknik destek almak istiyorum.")}">{I["wa"]} WhatsApp</a></p>
</div></section>'''

    # ------------------------------------------------------------ ÜRÜN SEÇKİSİ
    picks = []
    for c in cats:
        first = c['items'][0]
        mem = [P_BY[i] for i in FAM_BY[first['family']]['members']] if first.get('family') else [first]
        if c['id'] == 'emniyet-asma-kilitler':
            fam = next(f for f in C['families'] if f['name'].startswith('38mm Çelik Çene'))
            mem = [P_BY[i] for i in fam['members']]
        picks.append(card(mem))
    showcase = f'''
<section class="sx" aria-labelledby="sx-t"><div class="wrap">
  <div class="sec-head"><div><p class="kicker">Her kategoriden bir ürün</p><h2 id="sx-t">Ürünlerimizi keşfedin</h2></div>
  <p class="sx-note">Renk seçeneklerini kart üzerinde değiştirebilir, ürünü doğrudan teklif listenize ekleyebilirsiniz.</p></div>
  <div class="sx-track prods-v2" data-showcase>{"".join(picks)}</div>
  <p class="sx-more"><a class="btn btn-dark" href="urunler.html">{TOTAL} ürünün tamamını görün {A}</a></p>
</div></section>'''

    # ------------------------------------------------------------ EKED CANLANDIRMASI
    lock_img = cut('38mm-plastik-cene-emniyet-asma-kilit---kirmizi', 120, alt='')
    tag_img = cut('kilitleme-etiketi', 92, alt='')
    steps = [('Enerjiyi kesin', 'Makineyi durdurun ve ilgili şalteri kapalı konuma getirin.', 'Şalteri kapat', [('elektrik-devre-kesiciler.html', 'Devre kesiciler')]),
             ('Kilitleme aparatını takın', 'Şalter kolunu kapalı konumda sabitleyen devre kesici kilidini takın.', 'Aparatı tak', [('elektrik-devre-kesiciler.html', 'Devre kesici kilitleri')]),
             ('Kişisel kilidinizi ve etiketinizi asın', 'Anahtarı sizde kalan emniyet asma kilidini ve kimin, neden kilitlediğini gösteren etiketi takın.', 'Kilit ve etiketi as',
              [('emniyet-asma-kilitler.html', 'Emniyet asma kilitler'), ('tehlike-uyari-etiketleri.html', 'Uyarı etiketleri')]),
             ('Enerjisiz olduğunu doğrulayın', 'Çalışmaya başlamadan önce makinenin çalışmadığını ve enerjinin kesildiğini kontrol edin.', 'Çalıştırmayı dene', [])]
    st_html = ''.join(f'<li data-lstep="{i}"><span class="lx-n">{i + 1}</span><div><b>{t}</b><p>{d}</p>{'<p class="lx-links">' + ' · '.join(f'<a href="{h}">{l}</a>' for h, l in links) + '</p>' if links else ''}</div></li>' for i, (t, d, b, links) in enumerate(steps))
    labels = json.dumps([b for _, _, b, _ in steps], ensure_ascii=False)
    breakers = ''.join(f'<div class="lx-mcb{" lx-target" if k == 2 else ""}"><span class="lx-cap">{l}</span><span class="lx-body"><span class="lx-slot"><span class="lx-lever"></span></span></span>'
                       + ('<span class="lx-clamp"></span><span class="lx-lock">' + lock_img + '</span><span class="lx-tag">' + tag_img + '</span>' if k == 2 else '') + '</div>'
                       for k, l in enumerate(['C10', 'C16', 'C32', 'C16', 'C10']))
    demo = f'''
<section class="lx" id="eked-canlandirma" aria-labelledby="lx-t"><div class="wrap lx-grid reveal">
  <div class="lx-text">
    <p class="kicker">Farkındalık canlandırması</p>
    <h2 id="lx-t">Bakımdan önce: kes, kilitle, etiketle, doğrula.</h2>
    <p class="lead">Kapatılan bir şalter, haberiniz olmadan yeniden açılabilir. Kilit ve etiket bu riski azaltmak için kullanılır. Adımları panoda kendiniz deneyin.</p>
    <ol class="lx-steps" data-lx-steps>{st_html}</ol>
    <div class="lx-acts"><button class="btn btn-red" type="button" data-lx-next data-labels='{e(labels)}'>Şalteri kapat</button><button class="btn btn-ghost" type="button" data-lx-reset hidden>Baştan başla</button></div>
    <p class="lx-note"><b>Önemli:</b> Bu canlandırma yalnızca farkındalık amaçlıdır; eksiksiz bir EKED talimatı veya saha eğitimi değildir. Gerçek uygulamalar, tesise ve makineye özel enerji kontrol prosedürlerine göre yetkin kişilerce belirlenmelidir. <a href="egitim-ve-danismanlik.html">Eğitim ve danışmanlık</a></p>
  </div>
  <div class="lx-panel" data-lx data-step="0">
    <div class="lx-door">
      <div class="lx-plate"><b>PANO A · HAT 2</b><span class="lx-status" data-lx-status aria-live="polite"><i></i><span>Enerji var · makine çalışıyor</span></span></div>
      <div class="lx-rail">{breakers}</div>
      <div class="lx-foot"><span>Canlandırma · ölçeksizdir</span><button type="button" class="lx-test" data-lx-test disabled>Başlat</button></div>
    </div>
  </div>
</div></section>'''

    # ------------------------------------------------------------ EĞİTİM
    edu_items = [('Saha keşfi', 'Makineler ve enerji kaynakları yerinde incelenir, kilitleme noktaları listelenir.'),
                 ('Prosedür hazırlığı', 'Her makine için görev ve sorumlulukları içeren kilitleme talimatı hazırlanır.'),
                 ('Eğitim', 'Grup veya bireysel; 4 saat (3 teorik + 1 pratik) ya da 8 saat.'),
                 ('Danışmanlık', 'Uygulamanın nasıl yürütüleceği ve periyodik denetim birlikte planlanır.')]
    edu_html = ''.join(f'<li><span>{i + 1:02d}</span><b>{t}</b><p>{d}</p></li>' for i, (t, d) in enumerate(edu_items))
    edu = f'''
<section class="ex" aria-labelledby="ex-t">
  <figure class="ex-ph">{photo_img('ekip-makine-basinda', '(min-width:1100px) 55vw, 100vw')}<figcaption class="ph-note">Temsili görsel</figcaption></figure>
  <div class="ex-panel"><div class="ex-in reveal">
    <p class="kicker kicker-dark">Eğitim ve danışmanlık</p>
    <h2 id="ex-t">EKED yalnızca ekipman değil, bir güvenlik programıdır.</h2>
    <p class="ex-lead">Kilitler rafta durduğunda risk azalmaz. Enerji noktalarını birlikte belirliyor, makineye özel talimatları hazırlıyor ve ekiplerinizi eğitiyoruz.</p>
    <ol class="ex-list">{edu_html}</ol>
    <div class="ex-ctas"><a class="btn btn-white" href="egitim-ve-danismanlik.html">Eğitim ve Danışmanlığı Keşfet</a><a class="btn btn-red" href="egitim-ve-danismanlik.html#talep">Eğitim Talebi Oluştur</a></div>
  </div></div>
</section>'''

    # ------------------------------------------------------------ TEKLİF SİSTEMİ
    s1, s2, s3 = '38mm-celik-cene-emniyet-asma-kilit--kirmizi', 'universal-minyatur-salter-kilitleme-ekipmani', 'kilitleme-etiketi'
    mini = lambda pid, q: f'<li><img src="{P_BY[pid]["images"][0]["sm"]}" alt="" width="480" height="480" loading="lazy"><span><b>{e(P_BY[pid]["name"])}</b><small>{e(P_BY[pid]["code"])}</small></span><em>{q} adet</em></li>'
    b2b = f'''
<section class="bx" aria-labelledby="bx-t"><div class="wrap bx-grid reveal">
  <div class="bx-text">
    <p class="kicker">Toplu teklif listesi</p>
    <h2 id="bx-t">İhtiyacınız olan ürünleri seçin, tek seferde teklif alın.</h2>
    <p class="lead">Farklı kategorilerden ürünleri adetleriyle listeye ekleyin; ürün kodları ve adetleri içeren tek bir talep hazırlayın. Fiyat ve stok bilgisi teklifte bildirilir; sitede sipariş veya ödeme alınmaz.</p>
    <div class="bx-ctas"><a class="btn btn-dark" href="urunler.html">Ürünleri İncele</a><a class="btn btn-ghost" href="teklif-listesi.html">{I["quote"]} Teklif Listemi Görüntüle</a></div>
  </div>
  <ol class="bx-steps">
    <li><span class="bx-n">1</span><div><b>Ürünleri keşfedin</b><p>Kategori, filtre ve aramayla doğru ürünü bulun.</p></div>
      <div class="bx-ui bx-ui1" aria-hidden="true"><img src="{P_BY[s1]["images"][0]["sm"]}" alt="" width="480" height="480" loading="lazy"><span><small>{e(P_BY[s1]["code"])}</small><b>{e(P_BY[s1]["name"])}</b></span></div></li>
    <li><span class="bx-n">2</span><div><b>Adetleri belirleyip listeye ekleyin</b><p>Renk ve varyantlar ayrı satırda tutulur.</p></div>
      <div class="bx-ui bx-ui2" aria-hidden="true"><span class="bx-qty"><i>−</i><b>25</b><i>+</i></span><span class="bx-add">{ICO["plus"]} Teklif Listesine Ekle</span></div></li>
    <li><span class="bx-n">3</span><div><b>Toplu teklif talebinizi hazırlayın</b><p>WhatsApp, e-posta, kopyalama veya CSV ile kendiniz gönderin.</p></div>
      <div class="bx-ui bx-ui3" aria-hidden="true"><ul>{mini(s1, 25)}{mini(s2, 10)}{mini(s3, 50)}</ul><span class="bx-sum"><b>3 ürün · 85 adet</b><span>Talep metnini hazırla</span></span></div></li>
  </ol>
</div><p class="wrap bx-cap">Görseller örnek liste görünümüdür.</p></section>'''

    # ------------------------------------------------------------ KURUMSAL
    corp_items = [('Ürün çeşitliliği', f'{n_cats} kategoride {TOTAL} ürün; asma kilitten grup kutularına, vanadan elektrik fişine.'),
                  ('Teknik ürün desteği', 'Telefon ve WhatsApp üzerinden ürün seçimi ve teknik bilgilendirme.'),
                  ('Tedarik çözümleri', 'Tek üründen tesis genelindeki ihtiyaca; stok ve teslim bilgisi teklifte netleşir.'),
                  ('Eğitim ve danışmanlık', 'Saha keşfi, prosedür, eğitim ve periyodik denetim.')]
    corp_html = ''.join(f'<li><b>{t}</b><p>{d}</p></li>' for t, d in corp_items)
    corp = f'''
<section class="kx" aria-labelledby="kx-t"><div class="wrap kx-grid reveal">
  <div><p class="kicker">İNC Loto Ekipmanları</p><h2 id="kx-t">Tehlikeli enerjinin kontrolünde ürün, bilgi ve tedarik bir arada.</h2>
  <a class="link-arrow" href="kurumsal.html">Kurumsal yaklaşımımız {A}</a></div>
  <ul class="kx-list">{corp_html}</ul>
</div></section>'''

    # ------------------------------------------------------------ KAPANIŞ
    final = f'''
<section class="fx" aria-labelledby="fx-t"><div class="wrap fx-grid">
  <h2 id="fx-t">Tesisiniz için doğru kilitleme çözümünü birlikte belirleyelim.</h2>
  <div class="fx-side"><p>Makinelerinizi ve kilitleme noktalarınızı paylaşın; uygun ekipmanı ve fiyat teklifini size iletelim.</p>
  <div class="fx-ctas"><a class="btn btn-red btn-lg" href="iletisim.html?tur=proje#talep">Projeniz İçin Teklif Al {A}</a><a class="btn btn-outline-light btn-lg" href="{S.WA}">{I["wa"]} WhatsApp’tan yazın</a></div></div>
</div></section>'''

    main = hero + station + catsec + discover + showcase + demo + edu + b2b + corp + final
    org = {"@context": "https://schema.org", "@graph": [
        {"@type": "Organization", "@id": SITE + "/#org", "name": "İNC Loto Ekipmanları", "url": SITE + "/", "logo": SITE + "/assets/img/logo.png",
         "email": S.MAIL, "telephone": S.TEL,
         "address": {"@type": "PostalAddress", "streetAddress": "Örnek Mah. Şehit Cahar Dudayev Cad. No:28 K:4 D:5", "addressLocality": "Ataşehir", "addressRegion": "İstanbul", "addressCountry": "TR"}},
        {"@type": "WebSite", "name": "İNC Loto Ekipmanları", "url": SITE + "/", "publisher": {"@id": SITE + "/#org"}, "inLanguage": "tr-TR"}]}
    preload = '<link rel="preload" as="image" href="assets/img/foto/hero-bg-1280.webp" imagesrcset="assets/img/foto/hero-bg-720.webp 720w, assets/img/foto/hero-bg-1280.webp 1280w, assets/img/foto/hero-bg-1920.webp 1920w" imagesizes="(max-width: 899px) 40vw, 100vw" fetchpriority="high">\n'
    return {'index.html': page('İNC Loto | EKED / LOTO Etiketleme Kilitleme Ekipmanları, Eğitim ve Danışmanlık',
                               f'{n_cats} kategoride {TOTAL} EKED / LOTO ürünü: emniyet asma kilitler, devre kesici, vana ve kablo kilitleme ekipmanları, grup kilit kutuları, istasyonlar ve setler. Eğitim ve teknik danışmanlık.',
                               '', 'index.html', main, '', preload + ld(org), f'{SITE}/assets/img/kapak-emniyet-asma-kilitler.jpg', cta=False)}
