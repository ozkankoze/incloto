{
  const WA = '905519426212';
  const waLink = (text) => 'https://wa.me/' + WA + '?text=' + encodeURIComponent(text);


  /* ================= Header: kompakt durum ================= */
  const header = document.getElementById('site-header');
  const onScroll = () => { if (header) header.classList.toggle('is-compact', window.scrollY > 40); };
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* ================= Mega menü ================= */
  const trigger = document.querySelector('.mm-trigger');
  const mega = document.getElementById('mega');
  if (trigger && mega) {
    let openT = 0, closeT = 0;
    const isOpen = () => mega.classList.contains('is-open');
    const open = () => { clearTimeout(closeT); mega.classList.add('is-open'); trigger.setAttribute('aria-expanded', 'true'); };
    const close = (focusBack) => {
      clearTimeout(openT); mega.classList.remove('is-open'); trigger.setAttribute('aria-expanded', 'false');
      if (focusBack) trigger.focus();
    };
    const fine = window.matchMedia('(hover: hover) and (pointer: fine)');
    trigger.addEventListener('click', () => {
      if (isOpen()) { close(false); return; }
      open();
    });
    trigger.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowDown' || (e.key === 'Tab' && !e.shiftKey && isOpen())) { e.preventDefault(); open(); const f = mega.querySelector('a'); if (f) f.focus(); }
    });
    const enter = () => { if (!fine.matches) return; clearTimeout(closeT); openT = setTimeout(open, 90); };
    const leave = () => { if (!fine.matches) return; clearTimeout(openT); closeT = setTimeout(() => close(false), 220); };
    trigger.addEventListener('mouseenter', enter);
    trigger.addEventListener('mouseleave', leave);
    mega.addEventListener('mouseenter', () => clearTimeout(closeT));
    mega.addEventListener('mouseleave', leave);
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && isOpen()) close(true); });
    document.addEventListener('click', (e) => { if (isOpen() && !mega.contains(e.target) && !trigger.contains(e.target)) close(false); });
    mega.addEventListener('focusout', (e) => { if (!mega.contains(e.relatedTarget) && e.relatedTarget !== trigger) close(false); });
    window.addEventListener('resize', () => { if (window.innerWidth <= 1100 && isOpen()) close(false); });
  }

  /* ================= Odak tuzağı yardımcıları ================= */
  const focusables = (root) => [...root.querySelectorAll('a[href],button:not([disabled]),input,select,textarea,[tabindex]:not([tabindex="-1"])')].filter((el) => el.offsetParent !== null);
  const trap = (root, e) => {
    if (e.key !== 'Tab') return;
    const f = focusables(root); if (!f.length) return;
    const first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  };

  /* ================= Mobil menü ================= */
  const mnav = document.getElementById('mnav');
  const mToggle = document.querySelector('.menu-toggle');
  if (mnav && mToggle) {
    const panel = mnav.querySelector('.mnav-panel');
    const openM = () => {
      mnav.classList.add('is-open'); mnav.setAttribute('aria-hidden', 'false'); mToggle.setAttribute('aria-expanded', 'true');
      document.body.classList.add('is-locked');
      setTimeout(() => { const c = mnav.querySelector('[data-mnav-close].icon-btn'); if (c) c.focus(); }, 50);
    };
    const closeM = () => {
      mnav.classList.remove('is-open'); mnav.setAttribute('aria-hidden', 'true'); mToggle.setAttribute('aria-expanded', 'false');
      document.body.classList.remove('is-locked'); mToggle.focus();
    };
    mToggle.addEventListener('click', openM);
    mnav.querySelectorAll('[data-mnav-close]').forEach((b) => b.addEventListener('click', closeM));
    mnav.addEventListener('keydown', (e) => { if (e.key === 'Escape') closeM(); trap(panel, e); });
    mnav.querySelectorAll('.mnav-acc > button').forEach((b) => {
      b.addEventListener('click', () => {
        const box = document.getElementById(b.getAttribute('aria-controls'));
        const on = b.getAttribute('aria-expanded') !== 'true';
        b.setAttribute('aria-expanded', on ? 'true' : 'false'); box.hidden = !on;
      });
    });
    window.addEventListener('resize', () => { if (window.innerWidth > 1100 && mnav.classList.contains('is-open')) closeM(); });
  }

  /* ================= Global ürün araması ================= */
  const sp = document.getElementById('search-panel');
  if (sp) {
    const input = sp.querySelector('#site-search');
    const list = sp.querySelector('#search-results');
    const countEl = sp.querySelector('[data-search-count]');
    const catsEl = sp.querySelector('[data-search-cats]');
    const openers = document.querySelectorAll('[data-search-open]');
    let data = null, loading = null, active = -1, lastFocus = null;
    const fold = (t) => t.toLocaleLowerCase('tr').replace(/ı/g, 'i').replace(/ğ/g, 'g').replace(/ü/g, 'u').replace(/ş/g, 's').replace(/ö/g, 'o').replace(/ç/g, 'c').replace(/[^\p{L}\p{N}]+/gu, ' ');
    const esc = (t) => String(t).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    const ROOT = document.documentElement.dataset.root || '';
    const load = () => loading || (loading = fetch(ROOT + 'assets/data/products.json').then((r) => r.json()).then((d) => {
      d.items.forEach((it) => { const c = d.cats[it.c]; it.cat = c.n; it.page = c.p; it.f = fold(it.n + ' ' + (it.col || '') + ' ' + (it.f || '')); it.fc = fold(c.n); it.fk = fold(it.code || '').replace(/ /g, ''); });
      d.cats.forEach((c) => { c.f = fold(c.n); });
      data = d; return d;
    }));
    const mark = (name, tokens) => {
      const f = fold(name); const hits = new Array(name.length).fill(false);
      tokens.forEach((t) => { let i = f.indexOf(t); while (i > -1 && t) { for (let k = i; k < i + t.length && k < name.length; k++) hits[k] = true; i = f.indexOf(t, i + t.length); } });
      let out = '', on = false;
      for (let i = 0; i < name.length; i++) {
        if (hits[i] && !on) { out += '<mark>'; on = true; }
        if (!hits[i] && on) { out += '</mark>'; on = false; }
        out += esc(name[i]);
      }
      return out + (on ? '</mark>' : '');
    };
    const setActive = (i) => {
      const links = list.querySelectorAll('a'); if (!links.length) { active = -1; return; }
      active = (i + links.length) % links.length;
      links.forEach((a, k) => { a.classList.toggle('is-active', k === active); a.setAttribute('aria-selected', k === active ? 'true' : 'false'); });
      links[active].scrollIntoView({ block: 'nearest' });
    };
    const render = () => {
      if (!data) return;
      const q = fold(input.value).trim();
      const tokens = q.split(/\s+/).filter(Boolean);
      const qk = q.replace(/ /g, '');
      active = -1;
      if (!tokens.length) {
        countEl.textContent = data.items.length + ' ürün içinde arayın';
        catsEl.innerHTML = data.cats.map((c) => '<a href="' + esc(ROOT + c.p) + '">' + esc(c.n) + '</a>').join('');
        list.innerHTML = '<li class="search-tip">Ürün adı (ör. <b>kelebek vana</b>), ürün grubu (ör. <b>çoklandırıcı</b>) ya da ürün kodu (ör. <b>LS-X07UN</b>) yazın.</li>';
        return;
      }
      const cats = data.cats.filter((c) => tokens.every((t) => c.f.includes(t)));
      catsEl.innerHTML = cats.map((c) => '<a href="' + esc(ROOT + c.p) + '">' + esc(c.n) + ' · ' + c.count + ' ürün</a>').join('');
      const res = [];
      data.items.forEach((it) => {
        const hay = it.f + ' ' + it.fc + ' ' + it.fk;
        if (!tokens.every((t) => hay.includes(t)) && !(qk.length > 2 && it.fk.includes(qk))) return;
        let score = 0;
        if (it.fk && qk.length > 2 && it.fk.includes(qk)) score += 100;
        if (it.f.startsWith(tokens[0])) score += 20;
        tokens.forEach((t) => { if (it.f.includes(t)) score += 10; });
        res.push([score, it]);
      });
      res.sort((a, b) => b[0] - a[0]);
      countEl.textContent = res.length ? res.length + ' ürün bulundu' : 'Sonuç bulunamadı';
      if (!res.length) {
        list.innerHTML = '<li class="search-empty"><b>“' + esc(input.value.trim()) + '” için ürün bulunamadı</b>Farklı bir kelime deneyin ya da aradığınız ürünü bize sorun.<br><a class="btn btn-red btn-sm" href="' + waLink('Merhaba, sitede bulamadığım bir ürünü arıyorum: ' + input.value.trim()) + '">WhatsApp\'tan sorun</a></li>';
        return;
      }
      list.innerHTML = res.slice(0, 40).map(([, it]) =>
        '<li><a role="option" aria-selected="false" href="' + esc(ROOT + it.u) + '"><img src="' + esc(ROOT + it.img) + '" alt="" width="52" height="52" loading="lazy"><span><b>' + mark(it.n, tokens) + '</b><small><span>' + esc(it.cat) + '</span>' + (it.col ? '<span>' + esc(it.col) + '</span>' : '') + (it.code ? '<span class="code">' + esc(it.code) + '</span>' : '') + '</small></span></a></li>'
      ).join('') + (res.length > 40 ? '<li class="search-tip">İlk 40 sonuç gösteriliyor. Aramayı daraltın.</li>' : '');
    };
    const openS = (q) => {
      lastFocus = document.activeElement;
      if (typeof q === 'string') input.value = q;
      sp.hidden = false; void sp.offsetWidth; sp.classList.add('is-open');
      openers.forEach((b) => b.setAttribute('aria-expanded', 'true'));
      document.body.classList.add('is-locked');
      input.focus();
      load().then(render).catch(() => { list.innerHTML = '<li class="search-empty"><b>Ürün listesi yüklenemedi</b>Sayfayı yenileyip tekrar deneyin.</li>'; });
    };
    const closeS = () => {
      sp.classList.remove('is-open'); openers.forEach((b) => b.setAttribute('aria-expanded', 'false'));
      document.body.classList.remove('is-locked');
      setTimeout(() => { sp.hidden = true; }, 200);
      if (lastFocus && lastFocus.focus) lastFocus.focus();
    };
    openers.forEach((b) => b.addEventListener('click', () => openS()));
    document.querySelectorAll('[data-hub-search]').forEach((f) => f.addEventListener('submit', (e) => { e.preventDefault(); openS(f.querySelector('input').value); }));
    sp.querySelectorAll('[data-search-close]').forEach((b) => b.addEventListener('click', closeS));
    sp.addEventListener('click', (e) => { if (e.target === sp) closeS(); });
    input.addEventListener('input', render);
    sp.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') { e.preventDefault(); closeS(); return; }
      if (e.key === 'ArrowDown') { e.preventDefault(); setActive(active + 1); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); setActive(active - 1); }
      else if (e.key === 'Enter' && document.activeElement === input) {
        const links = list.querySelectorAll('a[role=option]');
        const target = links[active > -1 ? active : 0];
        if (target) { e.preventDefault(); location.href = target.href; }
      }
      trap(sp.querySelector('.search-box'), e);
    });
    document.addEventListener('keydown', (e) => {
      const typing = /input|textarea|select/i.test(document.activeElement.tagName);
      if (!sp.hidden) return;
      if ((e.key === '/' && !typing) || ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k')) { e.preventDefault(); openS(); }
    });
    // Aynı sayfadaki ürüne gidildiyse paneli kapat ve ürünü göster
    list.addEventListener('click', (e) => {
      const a = e.target.closest('a'); if (!a) return;
      const url = new URL(a.href);
      if (url.pathname === location.pathname) { closeS(); }
    });
  }

  /* Hedef ürüne yumuşak odak */
  const hit = () => {
    document.querySelectorAll('.prod.is-hit,.pc.is-hit').forEach((x) => x.classList.remove('is-hit'));
    if (!location.hash.startsWith('#u-')) return;
    const el = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (!el) return;
    const card = el.closest('.pc');
    if (card) { card.classList.add('is-hit'); card.hidden = false; card.dispatchEvent(new CustomEvent('pc:select', { detail: +el.dataset.v || 0 })); setTimeout(() => card.scrollIntoView({ block: 'center' }), 50); return; }
    el.hidden = false; el.classList.add('is-hit');
  };
  hit(); window.addEventListener('hashchange', hit);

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

  /* ================= Katalog listesi (kategori sayfaları) ================= */
  const prods = document.querySelector('[data-prods]');
  if (prods) {
    const cards = Array.from(prods.querySelectorAll('.pc'));
    const fold = (t) => t.toLocaleLowerCase('tr').replace(/ı/g, 'i').replace(/ğ/g, 'g').replace(/ü/g, 'u').replace(/ş/g, 's').replace(/ö/g, 'o').replace(/ç/g, 'c').replace(/[^\p{L}\p{N}]+/gu, ' ');
    const size = +prods.dataset.pageSize || 12;
    const more = document.querySelector('[data-more]');
    const countEl = document.querySelector('[data-count]');
    const empty = document.querySelector('[data-empty]');
    const qIn = document.querySelector('[data-cat-search]');
    const sortSel = document.querySelector('[data-sort]');
    let shown = size, q = '';
    cards.forEach((c) => { c._q = fold(c.dataset.q); });
    // Aşama 3 filtreleri için kayıt noktası: INC.filters[id] = (kart) => boolean; ardından INC.refresh()
    window.INC = window.INC || {}; window.INC.filters = window.INC.filters || {};
    const apply = () => {
      const fq = fold(q).trim();
      const tokens = fq.split(/\s+/).filter(Boolean);
      const qk = fq.replace(/ /g, '');
      const f = Object.values(window.INC.filters);
      const match = cards.filter((c) => (!tokens.length || tokens.every((t) => c._q.includes(t)) || (qk.length > 2 && c._q.replace(/ /g, '').includes(qk))) && f.every((fn) => fn(c)));
      cards.forEach((c) => { c.hidden = true; });
      match.forEach((c, i) => { c.hidden = i >= shown && !c.classList.contains('is-hit'); });
      countEl.textContent = match.length;
      empty.hidden = match.length > 0;
      const left = match.filter((c) => c.hidden).length;
      more.hidden = left <= 0;
      more.textContent = 'Daha fazla ürün göster (' + left + ')';
    };
    window.INC.refresh = apply;
    more.addEventListener('click', () => {
      const first = cards.find((c) => c.hidden && c.parentNode);
      shown += size; apply();
      const a = first && !first.hidden && first.querySelector('.pc-name a'); if (a) a.focus({ preventScroll: true });
    });
    if (qIn) qIn.addEventListener('input', () => { q = qIn.value; shown = size; apply(); });
    if (sortSel) sortSel.addEventListener('change', () => {
      const v = sortSel.value;
      const cmp = v === 'order' ? (a, b) => a.dataset.order - b.dataset.order : (a, b) => a.dataset.name.localeCompare(b.dataset.name, 'tr') * (v === 'za' ? -1 : 1);
      cards.sort(cmp).forEach((c) => prods.appendChild(c)); apply();
    });
    document.querySelectorAll('[data-view]').forEach((b) => b.addEventListener('click', () => {
      document.querySelectorAll('[data-view]').forEach((x) => x.setAttribute('aria-pressed', x === b ? 'true' : 'false'));
      prods.classList.toggle('is-list', b.dataset.view === 'list');
      try { localStorage.setItem('inc-view', b.dataset.view); } catch (e) {}
    }));
    try { if (localStorage.getItem('inc-view') === 'list') document.querySelector('[data-view="list"]').click(); } catch (e) {}
    // Renk varyantları: kart içinde seçim
    cards.forEach((c) => {
      const vs = JSON.parse(c.dataset.variants);
      const img = c.querySelector('.pc-img img'), code = c.querySelector('[data-code]');
      const sel = (i) => {
        const v = vs[i]; if (!v) return;
        img.src = v.i; img.alt = v.n;
        code.textContent = v.c || '';
        c.querySelectorAll('[data-link], .pc-img').forEach((a) => { a.href = v.u; });
        c.querySelector('[data-ask]').href = v.w;
        c.querySelectorAll('.sw').forEach((s) => s.setAttribute('aria-pressed', +s.dataset.v === i ? 'true' : 'false'));
        const n = c.querySelector('.sw-n'); if (n && vs.length > 1) n.textContent = v.col;
      };
      c.querySelectorAll('.sw').forEach((s) => s.addEventListener('click', () => sel(+s.dataset.v)));
      c.addEventListener('pc:select', (e) => { sel(e.detail); });
    });
    hit(); apply();
    const nav = document.querySelector('[data-catnav]');
    const mq = matchMedia('(min-width: 900px)');
    const syncNav = () => { if (nav) nav.open = mq.matches; };
    syncNav(); mq.addEventListener('change', syncNav);
  }

  /* ================= Ürün detay ================= */
  const gal = document.querySelector('[data-gallery]');
  if (gal) {
    const srcs = JSON.parse(gal.dataset.gallery);
    const main = gal.querySelector('[data-main]');
    const zoomBtn = gal.querySelector('[data-lightbox]');
    let cur = 0;
    const show = (i) => {
      cur = (i + srcs.length) % srcs.length; main.src = srcs[cur];
      gal.querySelectorAll('[data-thumb]').forEach((t) => t.setAttribute('aria-pressed', +t.dataset.thumb === cur ? 'true' : 'false'));
    };
    gal.querySelectorAll('[data-thumb]').forEach((t) => t.addEventListener('click', () => show(+t.dataset.thumb)));
    if (matchMedia('(hover: hover) and (pointer: fine)').matches) {
      zoomBtn.addEventListener('mousemove', (e) => {
        const r = zoomBtn.getBoundingClientRect();
        main.style.transformOrigin = ((e.clientX - r.left) / r.width * 100) + '% ' + ((e.clientY - r.top) / r.height * 100) + '%';
        zoomBtn.classList.add('is-zoom');
      });
      zoomBtn.addEventListener('mouseleave', () => zoomBtn.classList.remove('is-zoom'));
    }
    const lb = document.querySelector('[data-lb]');
    const lbImg = lb && lb.querySelector('[data-lb-img]');
    if (lb && lb.showModal) {
      const step = (d) => { show(cur + d); lbImg.src = srcs[cur]; };
      zoomBtn.addEventListener('click', () => { zoomBtn.classList.remove('is-zoom'); lbImg.src = srcs[cur]; lb.showModal(); document.body.classList.add('is-locked'); });
      lb.addEventListener('close', () => { document.body.classList.remove('is-locked'); zoomBtn.focus(); });
      lb.querySelector('[data-lb-close]').addEventListener('click', () => lb.close());
      lb.addEventListener('click', (e) => { if (e.target === lb) lb.close(); });
      lb.querySelectorAll('[data-lb-step]').forEach((b) => b.addEventListener('click', () => step(+b.dataset.lbStep)));
      lb.addEventListener('keydown', (e) => {
        if (srcs.length < 2) return;
        if (e.key === 'ArrowRight') step(1);
        if (e.key === 'ArrowLeft') step(-1);
      });
    }
  }
  const qtyIn = document.querySelector('[data-qty-input]');
  if (qtyIn) {
    const prices = document.querySelectorAll('[data-price]');
    const upd = () => {
      let n = parseInt(qtyIn.value, 10); if (!(n > 0)) n = 1; if (n > 9999) n = 9999;
      prices.forEach((a) => { a.href = waLink(a.dataset.template.replace('{ADET}', n)); });
      return n;
    };
    document.querySelectorAll('[data-qty]').forEach((b) => b.addEventListener('click', () => { qtyIn.value = Math.max(1, upd() + +b.dataset.qty); upd(); }));
    qtyIn.addEventListener('input', upd);
    qtyIn.addEventListener('blur', () => { qtyIn.value = upd(); });
    const bar = document.querySelector('.pd-sticky'), mainBtn = document.querySelector('.pd-buy');
    if (bar && mainBtn && 'IntersectionObserver' in window) {
      new IntersectionObserver(([en]) => { bar.classList.toggle('is-on', !en.isIntersecting && en.boundingClientRect.top < 0); }).observe(mainBtn);
    }
  }
}
