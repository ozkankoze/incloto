{
  const WA = '905519426212';
  const waLink = (text) => 'https://wa.me/' + WA + '?text=' + encodeURIComponent(text);

  // Mobil menü
  const menuBtn = document.querySelector('.menu-btn');
  const nav = document.getElementById('nav');
  if (menuBtn && nav) {
    menuBtn.addEventListener('click', () => {
      const open = nav.classList.toggle('open');
      menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  // Yıl
  document.querySelectorAll('[data-year]').forEach((el) => { el.textContent = new Date().getFullYear(); });

  // İstasyondaki kilitler: dokununca öne çıkar
  const hooks = document.querySelectorAll('.hook[data-code]');
  const hookOut = document.getElementById('hook-out');
  document.querySelectorAll('.ystation [data-info]').forEach((el) => {
    const say = () => { if (hookOut) hookOut.textContent = el.dataset.info; };
    el.addEventListener('mouseenter', say);
    el.addEventListener('focus', say);
  });
  hooks.forEach((h) => {
    h.addEventListener('mouseenter', () => { if (hookOut) hookOut.textContent = h.dataset.code + ' · ' + h.dataset.name; });
    h.addEventListener('click', () => {
      hooks.forEach((x) => { x.classList.remove('on'); x.setAttribute('aria-pressed', 'false'); });
      h.classList.add('on');
      h.setAttribute('aria-pressed', 'true');
      if (hookOut) hookOut.textContent = h.dataset.code + ' · ' + h.dataset.name;
    });
  });

  // Şalter kilitleme demosu
  const panel = document.getElementById('panel');
  if (panel) {
    const btn = document.getElementById('demo-next');
    const reset = document.getElementById('demo-reset');
    const target = panel.querySelector('.mcb.target');
    const statusText = document.getElementById('status-text');
    const items = document.querySelectorAll('#demo-steps li');
    const labels = ['Şalteri indir', 'Kilitleme aparatını tak', 'Kilidi ve etiketi as', 'Tekrar dene'];
    const states = ['Enerji var · çalışıyor', 'Şalter kapalı · kilitsiz', 'Aparat takılı · kilit bekleniyor', 'Kilitli · bakım başlayabilir'];
    let step = 0;
    const draw = () => {
      panel.dataset.step = String(step);
      target.classList.toggle('off', step > 0);
      statusText.textContent = states[step];
      btn.textContent = labels[step];
      items.forEach((li, i) => {
        li.classList.toggle('done', i < step);
        li.classList.toggle('now', i === step);
        li.querySelector('.tick').textContent = i < step ? '✓' : String(i + 1);
      });
      reset.hidden = step === 0;
    };
    btn.addEventListener('click', () => { step = step >= 3 ? 0 : step + 1; draw(); });
    reset.addEventListener('click', () => { step = 0; draw(); });
    draw();
  }

  // Sekmeler (Kurumsal)
  document.querySelectorAll('[role=tablist]').forEach((list) => {
    const tabs = [...list.querySelectorAll('[role=tab]')];
    const show = (t) => {
      tabs.forEach((x) => {
        const on = x === t;
        x.setAttribute('aria-selected', on ? 'true' : 'false');
        x.tabIndex = on ? 0 : -1;
        document.getElementById(x.getAttribute('aria-controls')).hidden = !on;
      });
    };
    tabs.forEach((t, i) => {
      t.addEventListener('click', () => show(t));
      t.addEventListener('keydown', (e) => {
        if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
          const n = tabs[(i + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length];
          show(n); n.focus();
        }
      });
    });
    const h = (location.hash || '').slice(1);
    const pre = tabs.find((t) => t.dataset.hash === h);
    if (pre) show(pre);
  });

  // Kategori sayfası: ürün arama
  const filt = document.querySelector('[data-filter]');
  if (filt) {
    const prods = [...document.querySelectorAll('.prod')];
    const empty = document.querySelector('.empty-note');
    const norm = (x) => x.toLocaleLowerCase('tr');
    filt.addEventListener('input', () => {
      const q = norm(filt.value.trim());
      let n = 0;
      prods.forEach((p) => { const ok = !q || p.dataset.q.includes(q); p.hidden = !ok; if (ok) n++; });
      empty.hidden = n > 0;
    });
  }

  // Ürünler: aktif kategori çipi
  const chips = document.querySelectorAll('.chips a');
  if (chips.length && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (en.isIntersecting) {
          chips.forEach((c) => c.classList.toggle('on', c.getAttribute('href') === '#' + en.target.id));
        }
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    document.querySelectorAll('.pgroup').forEach((s) => io.observe(s));
  }

  // Teklif formları: WhatsApp mesajına dönüştür
  document.querySelectorAll('form[data-wa]').forEach((form) => {
    const out = form.parentElement.querySelector('.form-out');
    const pre = new URLSearchParams(location.search).get('konu');
    if (pre && form.elements.konu) form.elements.konu.value = pre;
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      let ok = true;
      form.querySelectorAll('[required]').forEach((inp) => {
        const bad = !inp.value.trim();
        inp.closest('.field').classList.toggle('bad', bad);
        if (bad && ok) { inp.focus(); ok = false; }
      });
      if (!ok) return;
      const f = form.elements;
      const types = [...form.querySelectorAll('input[name=tur]:checked')].map((x) => x.value).join(', ');
      const lines = [
        'Merhaba İNC Loto, teklif almak istiyorum.',
        'Firma: ' + f.firma.value,
        'Ad soyad: ' + f.ad.value,
        'Telefon: ' + f.tel.value,
        f.konu ? 'Konu: ' + f.konu.value : '',
        types ? 'Enerji türü: ' + types : '',
        f.nokta && f.nokta.value ? 'Kilitlenecek nokta sayısı: ' + f.nokta.value : '',
        f.mesaj.value ? 'Not: ' + f.mesaj.value : ''
      ].filter(Boolean);
      const text = lines.join('\n');
      const wa = out.querySelector('[data-out=wa]');
      const mail = out.querySelector('[data-out=mail]');
      wa.href = waLink(text);
      mail.href = 'mailto:info@incloto.com?subject=' + encodeURIComponent('Teklif talebi: ' + f.firma.value) + '&body=' + encodeURIComponent(text);
      out.querySelector('[data-out=text]').textContent = text;
      out.classList.add('show');
      out.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    });
    const copy = out && out.querySelector('[data-out=copy]');
    if (copy) {
      copy.addEventListener('click', async () => {
        try {
          await navigator.clipboard.writeText(out.querySelector('[data-out=text]').textContent);
          copy.textContent = 'Kopyalandı';
        } catch (err) {
          copy.textContent = 'Kopyalanamadı, metni seçip kopyalayın';
        }
      });
    }
  });
}
