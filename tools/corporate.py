"""Aşama 4: Eğitim ve Danışmanlık, Kurumsal ve İletişim sayfaları.

build_pages.py içinden çağrılır: corporate.build(ctx) -> {dosya: html}
İçerik kaynakları:
  - incloto.com mevcut metinleri (eğitim içeriği, süre, hakkımızda, misyon, vizyon, referanslar)
  - tools/catalog.json (sayılar, ürün görselleri)
  - tools/photo-credits.json (temsili fotoğraflar, Pexels lisansı)
  - tools/refs.json (incloto.com/tr/referanslar sayfasında yayımlanan logolar)
"""
import json, html, pathlib
from urllib.parse import quote

ROOT = pathlib.Path(__file__).resolve().parent.parent
e = html.escape
PHOTOS = json.loads((ROOT / 'tools/photo-credits.json').read_text(encoding='utf-8'))
REFS = json.loads((ROOT / 'tools/refs.json').read_text(encoding='utf-8'))

SERVICES = ['EKED / LOTO eğitimi', 'Saha keşfi', 'Makineye özel kilitleme prosedürleri', 'Ekipman seçimi ve tedariki', 'Uygulama danışmanlığı', 'Periyodik denetim']
TOPICS = ['EKED / LOTO (Lockout Tagout) nedir?', 'EKED ile ilgili mevzuat', 'İş kazaları ve EKED', 'EKED’in adımları', 'Tehlikeli enerji noktaları',
          'Artık enerjinin boşaltılması', 'EKED’de kullanılan tanımlar', 'Güvenlik kilitleri ve aparatların önemi', 'Kilit kaldırma prosedürü',
          'Tek kişi ve çok kişi çalışmalarında EKED', 'EKED başlama – bitirme döngüsü']


def photo(name, cls='', sizes='100vw', eager=False, note=True, alt=None):
    p = PHOTOS[name]
    src = ', '.join(f'assets/img/foto/{name}-{w}.webp {w}w' for w in (800, 1400, 2000))
    ratio = f'width="{2000}" height="{round(2000 * p["h"] / p["w"])}"'
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    cap = '<figcaption class="ph-note">Temsili görsel</figcaption>' if note else ''
    return (f'<figure class="ph {cls}"><img src="assets/img/foto/{name}-1400.webp" srcset="{src}" sizes="{sizes}" '
            f'alt="{e(alt if alt is not None else p["alt"])}" {ratio} {load}>{cap}</figure>')


def field(name, label, kind='text', req=False, attrs='', wide=False, hint='', dl=None):
    dl = dl or label
    star = ' <i aria-hidden="true">*</i>' if req else ''
    rq = ' required aria-required="true"' if req else ''
    cls = 'field' + (' f-wide' if wide else '')
    if kind == 'textarea':
        ctl = f'<textarea name="{name}" data-label="{e(dl)}" rows="4"{rq} {attrs}></textarea>'
    else:
        ctl = f'<input name="{name}" type="{kind}" data-label="{e(dl)}"{rq} {attrs}>'
    h = f'<small class="f-hint">{hint}</small>' if hint else ''
    return f'<label class="{cls}"><span>{e(label)}{star}</span>{ctl}{h}</label>'


def checks(name, label, options, wide=True):
    opts = ''.join(f'<label class="ck"><input type="checkbox" name="{name}" value="{e(o)}"><span class="ck-box" aria-hidden="true"></span>{e(o)}</label>' for o in options)
    return f'<fieldset class="field f-checks{" f-wide" if wide else ""}" data-label="{e(label)}"><legend>{e(label)}</legend><div class="ck-grid">{opts}</div></fieldset>'


def contact_fields():
    return (field('firma', 'Firma adı', dl='Firma', attrs='autocomplete="organization" maxlength="120"') +
            field('yetkili', 'Yetkili adı', dl='Yetkili', req=True, attrs='autocomplete="name" maxlength="80"') +
            field('telefon', 'Telefon', 'tel', attrs='autocomplete="tel" inputmode="tel" maxlength="25"', hint='Telefon veya e-postadan en az biri gerekli.') +
            field('eposta', 'E-posta', 'email', attrs='autocomplete="email" maxlength="120"'))


def output_panel():
    return '''<div class="req-out" data-req-out hidden tabindex="-1">
      <div class="req-out-head"><p class="kicker">Talebiniz hazır</p><h3>Mesajı siz gönderin</h3>
      <p>Aşağıdaki seçeneklerden biri kendi WhatsApp veya e-posta uygulamanızı açar; <b>gönder</b> tuşuna bastığınızda talebiniz bize ulaşır. Bu sayfa hiçbir bilgiyi kaydetmez veya kendiliğinden göndermez.</p></div>
      <label class="sr" for="{id}">Talep metni</label><textarea id="{id}" data-req-text readonly rows="11"></textarea>
      <p class="q-limit" data-req-limit hidden role="status"></p>
      <div class="req-out-acts">
        <a class="btn btn-wa" data-req-wa href="#" target="_blank" rel="noopener">{wa} WhatsApp ile gönder</a>
        <a class="btn btn-dark" data-req-mail href="#">{mail} E-posta ile gönder</a>
        <button class="btn btn-white" type="button" data-req-copy>Metni kopyala</button>
      </div>
      <p class="req-file">Fotoğraf, Excel veya PDF eklemek isterseniz dosyayı açılan WhatsApp ya da e-posta mesajına kendiniz ekleyebilirsiniz.</p>
    </div>'''


def build(ctx):
    S, C, page, I, ICO, wa, TOTAL = ctx['S'], ctx['C'], ctx['page'], ctx['I'], ctx['ICO'], ctx['wa'], ctx['TOTAL']
    CAT_BY, P_BY = ctx['CAT_BY'], ctx['P_BY']
    ld = ctx['ld']; SITE = ctx['SITE']
    out_panel = output_panel().replace('{wa}', I['wa']).replace('{mail}', I['mail'])
    n_cats, n_fam = len(C['categories']), len(C['families'])
    out = {}

    def prod_img(pid, size='sm'):
        return P_BY[pid]['images'][0][size]

    # ================================================================ EĞİTİM
    topics = ''.join(f'<li><span>{i + 1:02d}</span>{e(t)}</li>' for i, t in enumerate(TOPICS))
    vana = CAT_BY['vana-kilitleme-ekipmanlari']['items'][1]['id']
    equip = [p for p in ['38mm-celik-cene-emniyet-asma-kilit--kirmizi', 'universal-mcb-minyatur-salter-kilitleme-ekipmani', vana,
                         'kilitleme-etiketi', '6-delikli-celik-38mm-coklandirici', 'tasinabilir-loto-cantasi'] if p in P_BY]
    equip_html = ''.join(f'<a class="eq-item" href="{P_BY[p]["url"]}"><img src="{prod_img(p)}" alt="{e(P_BY[p]["name"])}" width="480" height="480" loading="lazy"></a>' for p in equip)
    steps = [('İhtiyaç analizi', 'Makine sayınız, sektörünüz ve mevcut uygulamanız birlikte değerlendirilir.'),
             ('Saha keşfi', 'Makineler ve enerji kaynakları yerinde incelenir, kilitleme noktaları listelenir.'),
             ('Prosedür hazırlığı', 'Her makine için görev ve sorumlulukları içeren kilitleme talimatı hazırlanır.'),
             ('Ekipman seçimi', 'Belirlenen noktalara uygun kilit, aparat, etiket ve istasyonlar seçilir.'),
             ('Eğitim ve uygulama', 'Teorik ve uygulamalı eğitimle program sahada devreye alınır.'),
             ('Denetim', 'Uygulamanın sürdürülebilirliği periyodik olarak kontrol edilir.')]
    steps_html = ''.join(f'<li class="st"><span class="st-n">{i + 1}</span><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(steps))
    aud = [('İş güvenliği uzmanları', 'Programın kurgusu, mevzuat başlıkları ve denetim adımları.'),
           ('Bakım ekipleri', 'Kilitleme, artık enerjinin boşaltılması ve kilit kaldırma uygulaması.'),
           ('Üretim ekipleri', 'Operatörlerin görev ve sorumlulukları, etiketlerin anlamı.'),
           ('Teknik yöneticiler', 'Makineye özel prosedürler ve uygulama planı.'),
           ('Tesis yöneticileri', 'Programın sürdürülebilirliği ve periyodik kontrol.'),
           ('Kurumsal satın alma ekipleri', 'Kilitleme noktalarına uygun ekipman listesi ve tedarik.')]
    aud_html = ''.join(f'<li><b>{a}</b><span>{d}</span></li>' for a, d in aud)
    faq = [('EKED ile LOTO aynı şey mi?', 'Evet. EKED (Etiketleme Kilitleme) uygulamasının uluslararası adı LOTO’dur (Lockout / Tagout). İkisi de bakım sırasında tehlikeli enerjinin kontrol altına alınmasını anlatır.'),
           ('Eğitim kimlere verilir?', 'Kilitleme yapacak bakım çalışanlarına, makineyi kullanan operatörlere ve çalışma alanında bulunan diğer çalışanlara; her gruba görev ve sorumluluğuna göre. İşletmenin belirlediği sorumluların da katılması gerekir.'),
           ('Eğitim ne kadar sürer?', 'Eğitimler günde 4 saat (3 saat teorik, 1 saat pratik) ya da 8 saat olarak verilebilir.'),
           ('Eğitim grup halinde mi yapılır?', 'Eğitimler gruplar halinde veya bireysel olarak verilebilir.'),
           ('Eğitim nerede yapılır?', 'Eğitim organizasyonları firmanın belirlediği uygun ortamlarda yapılır; uygulamalı bölüm tesisinizde gerçekleştirilebilir.'),
           ('Eğitimden önce ne hazırlamalıyız?', 'Anlatım firmanızın belirlediği prosedüre göre yapılır. Bu prosedürün eğitimden 2 gün önce bize gönderilmesi gerekir.'),
           ('Ekipmanı başka yerden aldık, yine eğitim alabilir miyiz?', 'Evet. Mevcut ekipmanınızı da programa dahil ediyor, eksik kalan noktalar için öneride bulunuyoruz.')]
    faq_html = ''.join(f'<details class="acc"><summary><span>{q}</span><span class="acc-ico" aria-hidden="true"></span></summary><div class="acc-body"><p>{a}</p></div></details>' for q, a in faq)
    edu_form = f'''<form class="req-form" data-req-form data-req-type="egitim" novalidate>
      <div class="req-grid">
        {contact_fields()}
        {field('sektor', 'Sektör', attrs='maxlength="80" placeholder="ör. Gıda, otomotiv, kimya"')}
        {field('katilimci', 'Yaklaşık katılımcı sayısı', 'text', attrs='inputmode="numeric" maxlength="5" data-int')}
        {checks('ihtiyac', 'Eğitim veya danışmanlık ihtiyacı', SERVICES)}
        {field('aciklama', 'Açıklama', 'textarea', wide=True, attrs='maxlength="1500" placeholder="Makine sayısı, tercih ettiğiniz tarih aralığı gibi ayrıntılar (isteğe bağlı)"')}
      </div>
      <p class="req-err" data-req-err role="alert" hidden></p>
      <div class="req-submit"><button class="btn btn-red btn-lg" type="submit">Talep metnini hazırla</button><p>Zorunlu alanlar <i>*</i> ile işaretlidir.</p></div>
      {out_panel.replace('{id}', 'req-text-egitim')}
    </form>'''
    edu = f'''
<section class="eh" aria-labelledby="eh-t">
  {photo('saha-elektrik-panosu', 'eh-media', eager=True, alt='')}
  <div class="wrap eh-in">
    <p class="crumbs crumbs-dark"><a href="index.html">Ana sayfa</a><span>/</span>Eğitim ve Danışmanlık</p>
    <p class="eh-kicker">EKED / LOTO eğitim ve danışmanlık</p>
    <h1 id="eh-t">Güvenli çalışma, doğru bir EKED programıyla başlar.</h1>
    <p class="eh-lead">Tesisinizin ihtiyaçlarına uygun etiketleme ve kilitleme programları, saha keşfi, eğitim ve danışmanlık çözümleri.</p>
    <div class="eh-ctas"><a class="btn btn-red btn-lg" href="#talep">Eğitim Talebi Oluştur</a><a class="btn btn-outline-light btn-lg" href="#hizmetler">Danışmanlık Hizmetlerini İncele</a></div>
  </div>
  <div class="eh-facts"><div class="wrap"><dl>
    <div><dt>Eğitim biçimi</dt><dd>Grup veya bireysel</dd></div>
    <div><dt>Süre</dt><dd>4 saat (3 teorik + 1 pratik) veya 8 saat</dd></div>
    <div><dt>Yer</dt><dd>Firmanızın belirlediği uygun ortam</dd></div>
  </dl></div></div>
</section>

<section class="svc-sec" id="hizmetler" aria-labelledby="svc-t"><div class="wrap">
  <header class="svc-head"><p class="kicker">Hizmetler</p><h2 id="svc-t">Programın her aşamasında sahadayız.</h2>
  <p class="lead">Ekipmanı doğru yere takmak, ekipmanın kendisi kadar önemlidir. Tesisinize özel enerji kontrol programını keşiften denetime kadar birlikte kuruyoruz.</p></header>

  <article class="svc svc-a">
    {photo('ekip-makine-basinda', 'svc-ph', sizes='(min-width:900px) 50vw, 100vw')}
    <div class="svc-tx">
      <p class="svc-no">01</p><h3>{SERVICES[0]}</h3>
      <p>Amacımız, EKED’in önemini çalışanlara doğru biçimde aktarmak. Eğitimler gruplar halinde veya bireysel olarak, firmanızın belirlediği ortamda verilir. Anlatım firmanızın kilitleme prosedürüne göre yapılır; uygulamanın nasıl yürütüleceği ve denetimlerin nasıl yapılacağı da eğitimde ele alınır.</p>
      <h4>Eğitimde ele alınan konular</h4>
      <ol class="topics">{topics}</ol>
    </div>
  </article>

  <article class="svc svc-b">
    <div class="svc-tx">
      <div class="svc-pair"><p class="svc-no">02</p><h3>{SERVICES[1]}</h3><p>Makineler ve enerji kaynakları yerinde incelenir; tehlikeli enerji noktaları ve kilitleme noktaları listelenir.</p></div>
      <div class="svc-pair"><p class="svc-no">03</p><h3>{SERVICES[2]}</h3><p>Her makine için ayrı prosedür yazılır. Prosedürde çalışanların görev ve sorumlulukları, kilitleme ve kilit kaldırma adımları belirtilir.</p></div>
    </div>
    {photo('teknik-cizim', 'svc-ph', sizes='(min-width:900px) 50vw, 100vw')}
  </article>

  <article class="svc svc-c">
    <div class="eq-grid" aria-label="İNC Loto ürünlerinden örnekler">{equip_html}</div>
    <div class="svc-tx">
      <p class="svc-no">04</p><h3>{SERVICES[3]}</h3>
      <p>Belirlenen her noktaya uygun asma kilit, kilitleme aparatı, etiket ve istasyon {n_cats} kategoride {TOTAL} ürünlük İNC Loto kataloğundan seçilir. Mevcut ekipmanınız da programa dahil edilir; eksik kalan noktalar için öneri sunulur.</p>
      <p class="svc-links"><a class="link-arrow" href="urunler.html">Ürün kataloğunu inceleyin {S.I["arrow"]}</a><a class="link-arrow" href="teklif-listesi.html">Teklif listesi oluşturun {S.I["arrow"]}</a></p>
    </div>
  </article>

  <article class="svc svc-d">
    <div class="svc-tx">
      <div class="svc-pair"><p class="svc-no">05</p><h3>{SERVICES[4]}</h3><p>Sürecin uygulanma aşamasında nasıl bir yol izleneceği ekiplerinizle birlikte belirlenir; program kararlı ve bilinçli biçimde devreye alınır.</p></div>
      <div class="svc-pair"><p class="svc-no">06</p><h3>{SERVICES[5]}</h3><p>EKED’in uygulanabilirliği işlemler sonrasında denetlenmelidir. Uygulama periyodik olarak kontrol edilir, uygunsuzluklar için öneri sunulur.</p></div>
    </div>
    {photo('saha-denetimi', 'svc-ph', sizes='(min-width:900px) 50vw, 100vw')}
  </article>
</div></section>

<section class="proc" id="surec" aria-labelledby="proc-t"><div class="wrap">
  <header class="proc-head"><p class="kicker kicker-dark">Uygulama süreci</p><h2 id="proc-t">İhtiyaçtan denetime, altı adımda kurulu bir program.</h2></header>
  <ol class="track">{steps_html}</ol>
</div></section>

<section class="aud" id="kimler" aria-labelledby="aud-t"><div class="wrap aud-grid">
  <div class="aud-intro"><p class="kicker">Kimler için uygun?</p><h2 id="aud-t">Programın her sahibi için ayrı bir içerik.</h2>
  <p class="lead">Eğitim; kilitleme yapacak bakım çalışanlarına, makineyi kullanan operatörlere ve çalışma alanındaki diğer çalışanlara, her grubun görev ve sorumluluğuna göre verilir. İşletmenin belirlediği sorumluların da eğitime katılması gerekir.</p></div>
  <ul class="aud-list">{aud_html}</ul>
</div></section>

<section class="info" id="bilgi" aria-labelledby="info-t"><div class="wrap info-grid">
  <aside class="info-side">
    <p class="kicker">Bilgi</p>
    <h2 id="info-t">EKED neden uygulanmalıdır?</h2>
    <blockquote class="pull"><p>EKED lüks değil, ihtiyaçtır. Her işveren ve çalışan evine sağlıklı dönmelidir.</p></blockquote>
  </aside>
  <div class="info-body">
    <p>EKED / LOTO; makinelerin veya ekipmanların beklenmedik şekilde enerjilenmesinin, çalışmaya başlamasının ya da depolanmış enerjinin açığa çıkmasının çalışanlara zarar verebileceği servis ve bakım işlerini kapsar.</p>
    <p>İşverenin bir program oluşturması, enerji yalıtım noktalarına uygun kilitleme ve etiketleme cihazlarını takması ve depolanan enerjiyi güvenli biçimde devre dışı bırakması gerekir. Bu program; enerji kontrol prosedürlerinden, çalışan eğitiminden ve periyodik muayenelerden oluşur.</p>
    <p>Makine veya ekipman enerji kaynağından ayrılmalı ve çalışmaz hale getirilmelidir. Her makine için ayrı prosedür yazılmalı, prosedürde çalışanların görev ve sorumlulukları belirtilmelidir.</p>
    <div class="law">
      <h3>Kanun ne diyor?</h3>
      <p>6331 sayılı İş Sağlığı ve Güvenliği Kanunu, işverenin yükümlülükleri arasında şunları sayar:</p>
      <ol>
        <li>Mesleki risklerin önlenmesi, eğitim ve bilgi verilmesi dahil her türlü tedbirin alınması, gerekli araç ve gereçlerin sağlanması.</li>
        <li>Alınan iş sağlığı ve güvenliği tedbirlerine uyulup uyulmadığının izlenmesi, denetlenmesi ve uygunsuzlukların giderilmesi.</li>
        <li>İş sağlığı ve güvenliği tedbirlerinin maliyetinin çalışanlara yansıtılmaması.</li>
      </ol>
      <p class="law-note">Bu bölüm genel bilgilendirme amaçlıdır; tesisinize özel yükümlülükler için iş güvenliği uzmanınıza danışın.</p>
    </div>
    <p>Pek çok işveren bu sistemi bir mali yük olarak görür. İNC Loto olarak hem işveren hem de çalışan sağlığını korumak için EKED / LOTO sistemini en uygun maliyetle kurmayı ilke ediniyoruz.</p>
  </div>
</div></section>

<section class="faq" id="sss" aria-labelledby="faq-t"><div class="wrap faq-grid">
  <div><p class="kicker">Sık sorulanlar</p><h2 id="faq-t">Eğitim hakkında merak edilenler</h2><p class="lead">Cevabını bulamadığınız sorular için <a href="tel:{S.TEL}">{S.TEL_H}</a> numarasından bize ulaşın.</p></div>
  <div class="acc-list">{faq_html}</div>
</div></section>

<section class="req-sec" id="talep" aria-labelledby="talep-t" data-req><div class="wrap req-sec-grid">
  <div class="req-side">
    <p class="kicker kicker-dark">Eğitim talebi</p>
    <h2 id="talep-t">Tesisiniz için programı birlikte planlayalım.</h2>
    <ol class="how"><li><b>Formu doldurun</b><span>Ekip büyüklüğünüzü ve ihtiyacınızı yazın.</span></li><li><b>Talep metni hazırlanır</b><span>Bilgileriniz düzenli bir mesaja dönüşür.</span></li><li><b>Mesajı siz gönderirsiniz</b><span>WhatsApp veya e-posta uygulamanızdan.</span></li></ol>
    <p class="req-side-c">Telefon: <a href="tel:{S.TEL}">{S.TEL_H}</a><br>E-posta: <a href="mailto:{S.MAIL}">{S.MAIL}</a></p>
  </div>
  {edu_form}
</div></section>
'''
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    out['egitim-ve-danismanlik.html'] = page('EKED / LOTO Eğitim ve Danışmanlık | İNC Loto',
        'Tesisinize uygun EKED / LOTO programı: saha keşfi, makineye özel kilitleme prosedürleri, ekipman seçimi, eğitim, uygulama danışmanlığı ve periyodik denetim.',
        'egitim-ve-danismanlik.html', 'egitim-ve-danismanlik.html', edu, '', ld(faq_ld), f'{SITE}/assets/img/foto/saha-elektrik-panosu-1400.webp', cta=False)

    # ================================================================ KURUMSAL
    focus = [('Uzmanlık alanı', 'Tehlikeli enerjinin kontrolü: etiketleme ve kilitleme (EKED / LOTO) ekipmanları.'),
             ('Ürün yaklaşımı', 'Asma kilitten grup kilit kutusuna, devre kesiciden vana kilidine kadar her enerji noktası için ürün; nadir bulunan güvenlik araçları ve sektöre özel çözümler.'),
             ('Tedarik kabiliyeti', f'{n_cats} kategoride {TOTAL} ürünlük katalog; ihtiyacınız ölçeğinde tedarik ve gerektiğinde ayrıntılı teknik bilgilendirme.'),
             ('Eğitim ve danışmanlık', 'Saha keşfi, makineye özel prosedür, eğitim ve periyodik denetimle programın sahada doğru uygulanması.')]
    focus_html = ''.join(f'<div><dt><span>{i + 1:02d}</span>{t}</dt><dd>{d}</dd></div>' for i, (t, d) in enumerate(focus))
    why = [('Ürün çeşitliliği', f'{n_cats} kategoride {TOTAL} ürün: emniyet asma kilitleri, devre kesici, vana, kablo ve pnömatik kilitleme ekipmanları, grup kilit kutuları, istasyonlar, etiketler ve setler.'),
           ('Teknik ürün desteği', 'Doğru ürünü seçmeniz için telefon ve WhatsApp üzerinden ürün bilgilendirmesi; ihtiyaç halinde ayrıntılı teknik açıklama.'),
           ('Tedarik çözümleri', 'Tek bir üründen tesis genelindeki ihtiyaca kadar; farklı kategorilerdeki ürünleri teklif listesinde toplayıp tek talep oluşturun. Stok ve teslim bilgisi teklifte netleştirilir.'),
           ('Eğitim ve danışmanlık', 'EKED programının kurulması ve sürdürülmesi için saha keşfi, prosedür, eğitim ve denetim desteği.'),
           ('OEM üretim desteği', 'Elektrik devre kesici kilitleme ekipmanlarında OEM üretim desteği sunulur. Kapsam ve koşullar için bizimle görüşün.')]
    why_html = ''.join(f'<li><span class="why-n">{i + 1:02d}</span><div><h3>{t}</h3><p>{d}</p></div></li>' for i, (t, d) in enumerate(why))
    nums = [(TOTAL, 'ürün', 'Tek katalogda, detay sayfalarıyla', 'urunler.html', 'Kataloğu inceleyin'),
            (n_cats, 'ürün kategorisi', 'Asma kilitten set ürünlere', 'urunler.html#kategoriler', 'Kategorileri görün'),
            (n_fam, 'renk seçenekli ürün ailesi', 'Ekip ve bölge renklendirmesi için', 'emniyet-asma-kilitler.html?renk=mavi', 'Renkli kilitleri görün')]
    nums_html = ''.join(f'<li><a href="{h}"><b class="num">{n}</b><span class="num-l">{l}</span><span class="num-s">{s}</span><span class="num-go">{g} {S.I["arrow"]}</span></a></li>' for n, l, s, h, g in nums)
    cats_html = ''.join(f'<a href="{c["page"]}">{e(c["name"])}</a>' for c in C['categories'])
    # Referans logoları yalnız müşteri kullanım iznini onayladığında yayımlanır: tools/refs.json › "onay": true
    approved = [r for r in REFS if r.get('onay')]
    refs_html = ''.join(f'<li><img src="{r["f"]}" alt="{e(r["n"])}" width="{r["w"]}" height="{r["h"]}" loading="lazy" decoding="async"></li>' for r in approved)
    refs_sec = ('''<section class="refs" aria-labelledby="refs-t"><div class="wrap">
  <div class="refs-head"><div><p class="kicker">Referanslar</p><h2 id="refs-t">Ürün tedarik ettiğimiz kuruluşlardan bazıları</h2></div><p class="refs-note">Logolar ilgili kuruluşlara aittir.</p></div>
  <ul class="refs-grid">''' + refs_html + '''</ul>
</div></section>

''') if approved else ''
    cta_imgs = ''.join(f'<img src="{prod_img(p)}" alt="" width="480" height="480" loading="lazy">' for p in equip[:4])
    corp = f'''
<section class="kh" aria-labelledby="kh-t">
  <div class="wrap kh-top">
    <div class="kh-title">
      <p class="crumbs"><a href="index.html">Ana sayfa</a><span>/</span>Kurumsal</p>
      <p class="kh-kicker">İNC Loto Ekipmanları</p>
      <h1 id="kh-t">Endüstriyel güvenlikte güvenilir çözüm ortağınız.</h1>
    </div>
    <div class="kh-side">
      <p class="kh-lead">Endüstride faaliyet gösteren ve tehlikeli enerjiyle çalışılan işyerlerine etiketleme ve kilitleme (EKED / LOTO) ürünleri tedarik ediyor; eğitim ve danışmanlıkla programın sahada doğru uygulanmasını destekliyoruz.</p>
      <p class="kh-links"><a class="btn btn-dark" href="urunler.html">Ürünleri keşfet</a><a class="link-arrow" href="#hikaye">Hakkımızda {S.I["arrow"]}</a></p>
    </div>
  </div>
  {photo('tesis-buyuk-makine', 'kh-photo', eager=True)}
</section>

<section class="story" id="hikaye" aria-labelledby="story-t"><div class="wrap story-grid">
  <div class="story-side">
    <p class="kicker">Hakkımızda</p>
    <h2 id="story-t">Standartların üzerinde kalite, sahada gerçekten işe yarayan ekipman.</h2>
    {photo('depo-raflar', 'story-ph', sizes='(min-width:1100px) 40vw, 100vw')}
  </div>
  <div class="story-body">
    <p class="story-lead">İNC Loto Ekipmanları, endüstri alanında faaliyet gösteren ve bu kapsamdaki araç ve gereçlerin kullanıldığı tüm işyerleri için güvenlik ürünleri tedarik eder. Ürünlerimizi, asgari gereksinimlerin üzerinde sonuç alınabilmesi için en nitelikli biçimde tedarik ediyoruz.</p>
    <p>İş kazalarının azaltılması, yasal yükümlülüklere uyum ve iş sürekliliğinin güvenle sağlanması bakımından bu ürünler, tehlikeli iş kollarındaki bütün işletmeler için temel ihtiyaçlardandır. Bu yüzden ürünlerimizin ihtiyacı gerçekten karşılamasından sorumlu hissediyoruz.</p>
    <p>Ticari hayatın en büyük ihtiyaçlarından biri olan maliyet avantajını da gözetiyor; ürünlerimize uygun fiyat ve hızlı tedarik hedefiyle ulaşmanızı sağlıyoruz. Uzman ekibimiz ihtiyacınızı karşılamak için çalışır ve gerektiğinde sizi ayrıntılı biçimde bilgilendirir.</p>
    <dl class="focus">{focus_html}</dl>
  </div>
</div></section>

<section class="nums" aria-labelledby="nums-t"><div class="wrap">
  <div class="nums-head"><p class="kicker kicker-dark">Rakamlarla İNC Loto</p><h2 id="nums-t">Her kilitleme noktası için bir çözüm.</h2></div>
  <ul class="nums-list">{nums_html}</ul>
  <nav class="nums-cats" aria-label="Ürün kategorileri">{cats_html}</nav>
  <p class="nums-note">Sayılar ürün kataloğundan otomatik hesaplanır.</p>
</div></section>

<section class="why" aria-labelledby="why-t"><div class="wrap why-grid">
  <div class="why-side"><p class="kicker">Neden İNC Loto?</p><h2 id="why-t">Ürün, bilgi ve tedarik bir arada.</h2>
    <figure class="why-prod"><img src="assets/img/kapak-lockout-istasyon-canta.jpg" alt="İNC Loto lockout istasyonu ve çantası" width="900" height="900" loading="lazy"></figure></div>
  <ol class="why-list">{why_html}</ol>
</div></section>

<section class="mv mv-mission" aria-labelledby="mis-t">
  <div class="mv-text"><div class="mv-in">
    <p class="kicker kicker-dark">Misyonumuz</p>
    <h2 id="mis-t">Doğru ekipmanı, doğru bilgiyle birlikte sunmak.</h2>
    <p>İş kazalarını azaltmak, işletmelerin yasal yükümlülüklerine uymasını kolaylaştırmak ve iş sürekliliğini güvenle sağlamak için doğru etiketleme kilitleme ekipmanını, doğru bilgiyle birlikte sunuyoruz.</p>
    <p>Her ürünün sahada gerçekten işe yaramasından sorumlu hissediyor; kaliteyi uygun maliyet ve hızlı tedarik hedefiyle bir araya getiriyoruz.</p>
  </div></div>
  {photo('eldivenli-bakim', 'mv-ph', sizes='(min-width:900px) 50vw, 100vw')}
</section>

<section class="mv mv-vision" aria-labelledby="vis-t">
  {photo('rafineri', 'mv-ph', sizes='(min-width:900px) 50vw, 100vw')}
  <div class="mv-text"><div class="mv-in">
    <p class="kicker">Vizyonumuz</p>
    <h2 id="vis-t">Dünya standartlarındaki ürünlere erişiminizi sağlamak.</h2>
    <p>En verimli ve güvenli sonuçları alabileceğiniz dünya standartlarındaki ürünlere erişmenizi sağlamak istiyoruz. Ürün gruplarımızda nadir bulunan güvenlik araçlarına ve sektörünüze özel çözümlere ulaşabilirsiniz.</p>
    <p>LOTO ürünlerinin tedarikinde en güvenilir çözüm ortağınız olmayı, müşteri memnuniyeti ilkesiyle hedefliyoruz.</p>
  </div></div>
</section>

{refs_sec}<section class="kcta" aria-label="Kapanış"><div class="wrap kcta-grid">
  <a class="kcta-a" href="urunler.html"><span class="kcta-imgs" aria-hidden="true">{cta_imgs}</span><span class="kcta-t"><small>{TOTAL} ürün · {n_cats} kategori</small><b>Ürünleri keşfedin</b><span class="link-arrow">Kataloğa git {S.I["arrow"]}</span></span></a>
  <a class="kcta-b" href="iletisim.html?tur=proje#talep"><span class="kcta-t"><small>Proje ve teknik destek</small><b>Tesisiniz için teklif alın</b><span class="kcta-go">Talep oluştur {S.I["arrow"]}</span></span></a>
</div></section>
'''
    org_ld = {"@context": "https://schema.org", "@type": "Organization", "name": "İNC Loto Ekipmanları", "url": SITE + "/",
              "logo": SITE + "/assets/img/logo.png", "email": S.MAIL, "telephone": S.TEL,
              "address": {"@type": "PostalAddress", "streetAddress": "Örnek Mah. Şehit Cahar Dudayev Cad. No:28 K:4 D:5", "addressLocality": "Ataşehir", "addressRegion": "İstanbul", "addressCountry": "TR"}}
    out['kurumsal.html'] = page('Kurumsal | İNC Loto Ekipmanları – Endüstriyel güvenlik çözüm ortağınız',
        f'İNC Loto Ekipmanları: {n_cats} kategoride {TOTAL} etiketleme ve kilitleme (EKED / LOTO) ürünü, teknik ürün desteği, tedarik, eğitim ve danışmanlık.',
        'kurumsal.html', 'kurumsal.html', corp, '', ld(org_ld), f'{SITE}/assets/img/foto/tesis-buyuk-makine-1400.webp', cta=False)

    # ================================================================ İLETİŞİM
    cat_opts = '<option value="">Seçin (isteğe bağlı)</option>' + ''.join(f'<option value="{c["id"]}">{e(c["name"])}</option>' for c in C['categories']) + '<option value="emin-degilim">Emin değilim</option>'
    types = [('urun', 'Ürün Teklifi', 'Belirli ürünler, ürün kodları ve adetler için fiyat ve stok bilgisi.', f'<img src="{prod_img(equip[0])}" alt="" width="480" height="480">'),
             ('proje', 'Proje ve Teknik Destek', 'Tesisiniz veya makineleriniz için doğru kilitleme çözümünün belirlenmesi.', f'<img src="assets/img/foto/sigorta-panosu-800.webp" alt="" width="800" height="532">'),
             ('egitim', 'Eğitim ve Danışmanlık', 'EKED / LOTO eğitimi, saha keşfi, prosedür, uygulama ve denetim.', f'<img src="assets/img/foto/ekip-makine-basinda-800.webp" alt="" width="800" height="534">')]
    tiles = ''.join(f'''<label class="rt rt-{k}"><input type="radio" name="tur" value="{k}"{" checked" if i == 0 else ""}><span class="rt-media" aria-hidden="true">{img}</span><span class="rt-body"><span class="rt-n">0{i + 1}</span><b>{t}</b><span class="rt-d">{d}</span></span><span class="rt-check" aria-hidden="true"></span></label>'''
                    for i, (k, t, d, img) in enumerate(types))
    contact_form = f'''<form class="req-form req-form-contact" data-req-form novalidate aria-labelledby="form-t">
      <div class="req-form-head"><h2 id="form-t"><span data-req-title>Ürün teklifi</span> bilgileri</h2><p>Zorunlu alanlar <i>*</i> ile işaretlidir.</p></div>
      <div class="req-prod" data-req-prod hidden></div>
      <div class="req-quote" data-req-quote hidden></div>
      <div class="req-grid">
        {contact_fields()}
        <div class="req-dyn" data-show="urun">
          <label class="field"><span>İlgili kategori</span><select name="kategori" data-label="Kategori">{cat_opts}</select></label>
          {field('urun', 'İlgili ürün', attrs='maxlength="160" list="urun-listesi" placeholder="Ürün adı"')}
          {field('kod', 'Ürün kodu', attrs='maxlength="60" placeholder="ör. LS-G01-RED"')}
          {field('adet', 'Adet', 'text', attrs='inputmode="numeric" maxlength="6" data-int')}
          {field('aciklama', 'Açıklama', 'textarea', wide=True, attrs='maxlength="1500" placeholder="Renk, teslim yeri veya diğer ayrıntılar (isteğe bağlı)"')}
        </div>
        <div class="req-dyn" data-show="proje" hidden>
          {field('sektor', 'Sektör', attrs='maxlength="80" placeholder="ör. Gıda, otomotiv, enerji"')}
          {field('nokta', 'Yaklaşık kilitleme noktası sayısı', 'text', attrs='inputmode="numeric" maxlength="6" data-int')}
          {checks('enerji', 'Enerji türü', ['Elektrik', 'Pnömatik', 'Hidrolik / vana', 'Grup kilitleme'])}
          {field('proje', 'Proje açıklaması', 'textarea', wide=True, attrs='maxlength="2000" placeholder="Makineler, mevcut uygulamanız ve ihtiyacınız (isteğe bağlı)"')}
        </div>
        <div class="req-dyn" data-show="egitim" hidden>
          {field('katilimci', 'Tahmini katılımcı sayısı', 'text', attrs='inputmode="numeric" maxlength="5" data-int')}
          {checks('ihtiyac', 'Eğitim ihtiyacı', SERVICES)}
          {field('egitim_aciklama', 'Açıklama', 'textarea', wide=True, attrs='maxlength="1500" placeholder="Makine sayısı, tarih tercihi gibi ayrıntılar (isteğe bağlı)"')}
        </div>
      </div>
      <datalist id="urun-listesi">{"".join(f'<option value="{e(p["name"])}">' for p in C["products"])}</datalist>
      <p class="req-err" data-req-err role="alert" hidden></p>
      <div class="req-submit"><button class="btn btn-red btn-lg" type="submit">Talep metnini hazırla</button><p class="req-privacy">Bilgileriniz yalnızca oluşturulan mesaj metnine eklenir; bu sayfa bilgilerinizi kaydetmez veya göndermez.</p></div>
      {out_panel.replace('{id}', 'req-text-iletisim')}
    </form>'''
    ADDR = 'Örnek Mah. Şehit Cahar Dudayev Cad. No:28 K:4 D:5 Ataşehir / İstanbul'
    dirs = 'https://www.google.com/maps/dir/?api=1&destination=' + quote(S.MAPQ)
    embed = 'https://www.google.com/maps?q=' + quote(S.MAPQ) + '&output=embed'
    contact = f'''
<section class="ih" id="teklif" aria-labelledby="ih-t" data-req><div class="wrap">
  <div class="ih-top">
    <div>
      <p class="crumbs"><a href="index.html">Ana sayfa</a><span>/</span>İletişim</p>
      <h1 id="ih-t">Projeniz için doğru çözümü birlikte belirleyelim.</h1>
    </div>
    <ul class="ih-quick">
      <li><a href="tel:{S.TEL}">{I["phone"]}<span><small>Telefon</small>{S.TEL_H}</span></a></li>
      <li><a href="{S.WA}">{I["wa"]}<span><small>WhatsApp</small>{S.TEL_H}</span></a></li>
      <li><a href="mailto:{S.MAIL}">{I["mail"]}<span><small>E-posta</small>{S.MAIL}</span></a></li>
    </ul>
  </div>
  <fieldset class="rtypes"><legend class="rtypes-q">Ne tür bir talep oluşturmak istiyorsunuz?</legend><div class="rtypes-grid">{tiles}</div></fieldset>
</div></section>

<section class="ic" id="talep" aria-label="Talep formu ve iletişim bilgileri"><div class="wrap ic-grid">
  {contact_form}
  <aside class="cpanel" aria-labelledby="cp-t">
    <h2 id="cp-t">İletişim bilgileri</h2>
    <dl>
      <div><dt>Telefon</dt><dd><a href="tel:{S.TEL}">{S.TEL_H}</a></dd></div>
      <div><dt>WhatsApp</dt><dd><a href="{S.WA}">{S.TEL_H}</a></dd></div>
      <div><dt>E-posta</dt><dd><a href="mailto:{S.MAIL}">{S.MAIL}</a></dd></div>
      <div><dt>Adres</dt><dd>{ADDR}</dd></div>
    </dl>
    <p class="cpanel-acts"><a class="btn btn-white btn-sm" href="{S.MAPS}" target="_blank" rel="noopener">Haritada aç</a><a class="btn btn-outline-light btn-sm" href="{dirs}" target="_blank" rel="noopener">Yol tarifi al</a></p>
    <div class="cpanel-how"><h3>Talebiniz nasıl iletilir?</h3><ol><li>Talep türünü seçip formu doldurun.</li><li>Bilgileriniz düzenli bir mesaj metnine dönüşür.</li><li>Mesajı WhatsApp veya e-posta uygulamanızdan siz gönderirsiniz.</li></ol></div>
  </aside>
</div></section>

<section class="loc" aria-labelledby="loc-t"><div class="wrap loc-grid">
  <div class="loc-tx"><p class="kicker">Konum</p><h2 id="loc-t">Ataşehir, İstanbul</h2><address>{ADDR}</address>
  <p class="loc-acts"><a class="link-arrow" href="{S.MAPS}" target="_blank" rel="noopener">Google Haritalar’da aç {S.I["arrow"]}</a><a class="link-arrow" href="{dirs}" target="_blank" rel="noopener">Yol tarifi al {S.I["arrow"]}</a></p></div>
  <div class="map" data-map="{embed}">
    <div class="map-ph"><span class="map-pin" aria-hidden="true">{I["pin"]}</span><p>Harita, Google Haritalar’dan yalnızca siz istediğinizde yüklenir.</p><button class="btn btn-dark" type="button" data-map-load>Haritayı göster</button></div>
  </div>
</div></section>
'''
    out['iletisim.html'] = page('İletişim ve Teklif Talebi | İNC Loto',
        'Ürün teklifi, proje ve teknik destek ya da eğitim ve danışmanlık talebinizi oluşturun. Telefon, WhatsApp, e-posta ve Ataşehir / İstanbul adres bilgileri.',
        'iletisim.html', 'iletisim.html', contact, '', '', f'{SITE}/assets/img/foto/sigorta-panosu-1400.webp', cta=False)
    return out
