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

  /* ================= Ortak: yerel depolama, teklif ve karşılaştırma listeleri ================= */
  const ROOTP = document.documentElement.dataset.root || '';
  const foldT = (t) => String(t || '').toLocaleLowerCase('tr').replace(/ı/g, 'i').replace(/ğ/g, 'g').replace(/ü/g, 'u').replace(/ş/g, 's').replace(/ö/g, 'o').replace(/ç/g, 'c').replace(/[^\p{L}\p{N}]+/gu, ' ');
  const escH = (t) => String(t == null ? '' : t).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const store = {
    get(k) { try { const v = JSON.parse(localStorage.getItem(k) || '[]'); return Array.isArray(v) ? v : []; } catch (e) { return []; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { return false; } },
  };
  const QK = 'inc-teklif-v1', CK = 'inc-karsilastir-v1', QMAX = 9999, CMAX = 4;
  const validQty = (v) => { const s = String(v).trim(); if (!/^\d+$/.test(s)) return 0; const n = parseInt(s, 10); return n >= 1 && n <= QMAX ? n : 0; };
  const quote = {
    all() {
      const seen = new Set();
      return store.get(QK).filter((x) => x && typeof x.id === 'string' && validQty(x.q) && !seen.has(x.id) && seen.add(x.id));
    },
    save(l) { store.set(QK, l); syncBadges(); },
    add(id, q) {
      const l = quote.all(); const f = l.find((x) => x.id === id);
      if (f) f.q = Math.min(QMAX, f.q + q); else l.push({ id, q: Math.min(QMAX, q) });
      quote.save(l); return f ? f.q : Math.min(QMAX, q);
    },
    set(id, q) { const l = quote.all(); const f = l.find((x) => x.id === id); if (f) { f.q = q; quote.save(l); } },
    remove(id) { quote.save(quote.all().filter((x) => x.id !== id)); },
  };
  const cmp = {
    all() { return [...new Set(store.get(CK).filter((x) => typeof x === 'string'))].slice(0, CMAX); },
    save(l) { store.set(CK, l.slice(0, CMAX)); syncCmp(); },
    has(id) { return cmp.all().includes(id); },
  };
  let pdata = null;
  const getData = () => pdata || (pdata = fetch(ROOTP + 'assets/data/products.json').then((r) => { if (!r.ok) throw new Error('veri'); return r.json(); }).then((d) => {
    d.byId = {}; d.items.forEach((it) => { d.byId[it.id] = it; }); return d;
  }));

  function syncBadges() {
    const n = quote.all().length;
    document.querySelectorAll('[data-quote-count]').forEach((b) => { b.textContent = n; b.hidden = n === 0; });
    document.querySelectorAll('.hdr-quote').forEach((a) => a.setAttribute('aria-label', n ? 'Teklif listem, ' + n + ' ürün' : 'Teklif listem'));
  }
  syncBadges();

  /* Alt kenardaki sabit alanlar: WhatsApp, karşılaştırma çubuğu ve ürün çubuğu çakışmasın */
  function layoutBottom() {
    let h = 0;
    document.querySelectorAll('.cbar.is-on, .pd-sticky.is-on').forEach((el) => { if (getComputedStyle(el).display !== 'none') h = Math.max(h, el.offsetHeight); });
    document.documentElement.style.setProperty('--ui-bottom', h + 'px');
  }
  window.addEventListener('resize', layoutBottom);

  /* Bildirimler */
  const toastWrap = document.createElement('div');
  toastWrap.className = 'toasts'; toastWrap.setAttribute('role', 'status'); toastWrap.setAttribute('aria-live', 'polite');
  document.body.appendChild(toastWrap);
  function toast(html, opts = {}) {
    const t = document.createElement('div');
    t.className = 'toast' + (opts.tone ? ' toast-' + opts.tone : '');
    t.innerHTML = html + '<button class="toast-x" type="button" aria-label="Bildirimi kapat">×</button>';
    const close = () => { t.classList.remove('is-in'); setTimeout(() => t.remove(), 220); };
    t.querySelector('.toast-x').addEventListener('click', close);
    t.querySelectorAll('[data-toast-close]').forEach((b) => b.addEventListener('click', close));
    if (opts.onAction) t.querySelectorAll('[data-toast-act]').forEach((b) => b.addEventListener('click', () => { opts.onAction(); close(); }));
    toastWrap.replaceChildren();
    toastWrap.appendChild(t); requestAnimationFrame(() => t.classList.add('is-in'));
    let timer = setTimeout(close, opts.ms || 6000);
    t.addEventListener('mouseenter', () => clearTimeout(timer));
    t.addEventListener('focusin', () => clearTimeout(timer));
    t.addEventListener('mouseleave', () => { timer = setTimeout(close, 3000); });
    return t;
  }
  const onQuotePage = !!document.querySelector('[data-q-list]');
  const onCmpPage = !!document.querySelector('[data-c-root]');

  /* Teklife ekle (kart, detay, karşılaştırma) */
  document.addEventListener('click', (e) => {
    const b = e.target.closest('[data-quote-add]'); if (!b) return;
    const id = b.dataset.quoteAdd; let q = 1;
    if (b.dataset.qtyFrom) {
      const inp = document.querySelector(b.dataset.qtyFrom); const err = document.querySelector('[data-qty-err]');
      q = validQty(inp ? inp.value : 1);
      if (!q) { if (err) err.hidden = false; if (inp) { inp.setAttribute('aria-invalid', 'true'); inp.focus(); } return; }
      if (err) err.hidden = true; if (inp) inp.removeAttribute('aria-invalid');
    }
    const total = quote.add(id, q);
    b.classList.add('is-added'); setTimeout(() => b.classList.remove('is-added'), 1400);
    getData().then((d) => d.byId[id]).catch(() => null).then((it) => {
      if (onQuotePage) return;
      const img = it ? '<img src="' + escH(ROOTP + it.img) + '" alt="" width="52" height="52">' : '';
      const meta = [it && it.code, it && it.col].filter(Boolean).map(escH).join(' · ');
      toast('<div class="toast-body">' + img + '<div><p class="toast-title">Teklif listesine eklendi</p><p class="toast-name">' + escH(it ? it.n : 'Ürün') + '</p>' +
        '<p class="toast-meta">' + (meta ? meta + ' · ' : '') + q + ' adet' + (total !== q ? ' (listede toplam ' + total + ')' : '') + '</p></div></div>' +
        '<div class="toast-acts"><button class="btn btn-white btn-sm" type="button" data-toast-close>Ürünleri incelemeye devam et</button><a class="btn btn-red btn-sm" href="' + ROOTP + 'teklif-listesi.html">Teklif listemi görüntüle</a></div>', { tone: 'ok', ms: 7000 });
    });
  });

  /* Karşılaştırma seçimleri */
  function syncCmp() {
    const l = cmp.all();
    document.querySelectorAll('[data-cmp]').forEach((b) => {
      const on = l.includes(b.dataset.cmp);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      const s = b.querySelector('span'); if (s) s.textContent = on ? 'Karşılaştırmada' : 'Karşılaştır';
    });
    renderCbar();
  }
  document.addEventListener('click', (e) => {
    const b = e.target.closest('[data-cmp]'); if (!b) return;
    e.preventDefault();
    const id = b.dataset.cmp; const l = cmp.all();
    if (l.includes(id)) { cmp.save(l.filter((x) => x !== id)); return; }
    if (l.length >= CMAX) { toast('<p class="toast-title">En fazla ' + CMAX + ' ürün karşılaştırılabilir</p><p class="toast-meta">Yeni ürün eklemek için karşılaştırma çubuğundan bir ürünü çıkarın.</p>', { tone: 'warn' }); return; }
    l.push(id); cmp.save(l);
    getData().then((d) => {
      const cats = new Set(l.map((x) => d.byId[x] && d.byId[x].c));
      if (cats.size > 1) toast('<p class="toast-title">Farklı kategoriden ürün eklendi</p><p class="toast-meta">Farklı kategorilerdeki ürünlerin teknik özellikleri doğrudan karşılaştırılabilir olmayabilir.</p>', { tone: 'warn' });
    }).catch(() => {});
  });

  let cbar = null;
  const noCbar = onCmpPage || onQuotePage || !!document.querySelector('[data-req-form]');
  function renderCbar() {
    if (noCbar) return;
    const l = cmp.all();
    if (!l.length) { if (cbar) { cbar.classList.remove('is-on'); document.body.classList.remove('has-cbar'); layoutBottom(); } return; }
    if (!cbar) {
      cbar = document.createElement('aside'); cbar.className = 'cbar'; cbar.setAttribute('aria-label', 'Karşılaştırma listesi');
      document.body.appendChild(cbar);
      cbar.addEventListener('click', (e) => {
        const r = e.target.closest('[data-cbar-rm]'); if (r) cmp.save(cmp.all().filter((x) => x !== r.dataset.cbarRm));
        if (e.target.closest('[data-cbar-clear]')) cmp.save([]);
      });
    }
    getData().then((d) => {
      const items = l.map((id) => d.byId[id]).filter(Boolean);
      const slots = items.map((it) => '<li><img src="' + escH(ROOTP + it.img) + '" alt="" width="44" height="44"><span class="sr">' + escH(it.n) + '</span><button type="button" data-cbar-rm="' + escH(it.id) + '" aria-label="' + escH(it.n) + ' ürününü karşılaştırmadan çıkar">×</button></li>').join('') +
        Array.from({ length: CMAX - items.length }, () => '<li class="cbar-empty" aria-hidden="true"></li>').join('');
      const ready = items.length >= 2;
      cbar.innerHTML = '<div class="wrap cbar-in"><p class="cbar-t"><b>Karşılaştırma</b><span>' + items.length + ' / ' + CMAX + ' ürün</span></p><ul class="cbar-slots">' + slots + '</ul>' +
        '<button class="cbar-clear" type="button" data-cbar-clear>Temizle</button>' +
        (ready ? '<a class="btn btn-red cbar-go" href="' + ROOTP + 'karsilastir.html">Karşılaştır</a>' : '<span class="cbar-hint">En az 2 ürün seçin</span>') + '</div>';
      cbar.classList.add('is-on'); document.body.classList.add('has-cbar'); layoutBottom();
    }).catch(() => {});
  }
  syncCmp();
  window.addEventListener('storage', (e) => { if (e.key === QK) { syncBadges(); if (onQuotePage) renderQuote(); } if (e.key === CK) { syncCmp(); if (onCmpPage) renderCompare(); } });

  /* ================= Katalog listesi: filtre, arama, sıralama, varyant ================= */
  const prods = document.querySelector('[data-prods]');
  if (prods) {
    const cards = Array.from(prods.querySelectorAll('.pc'));
    const size = +prods.dataset.pageSize || 12;
    const more = document.querySelector('[data-more]');
    const countEl = document.querySelector('[data-count]');
    const countV = document.querySelector('[data-count-v]');
    const empty = document.querySelector('[data-empty]');
    const qIn = document.querySelector('[data-cat-search]');
    const sortSel = document.querySelector('[data-sort]');
    const form = document.querySelector('[data-filters]');
    const panel = document.querySelector('[data-fpanel]');
    const chipsEl = document.querySelector('[data-chips]');
    const emptyChips = document.querySelector('[data-empty-chips]');
    const boxes = form ? Array.from(form.querySelectorAll('input[type=checkbox]')) : [];
    const keys = [...new Set(boxes.map((b) => b.name))];
    let shown = size;
    cards.forEach((c) => {
      c._v = JSON.parse(c.dataset.variants);
      c._v.forEach((v) => { v._q = foldT(c.dataset.name + ' ' + v.n + ' ' + v.c + ' ' + v.col); });
      c._cur = 0;
    });
    window.INC = window.INC || {}; window.INC.filters = window.INC.filters || {};
    const sel = () => { const s = {}; keys.forEach((k) => { s[k] = boxes.filter((b) => b.name === k && b.checked).map((b) => b.value); }); return s; };
    const qTokens = () => foldT(qIn ? qIn.value : '').trim().split(/\s+/).filter(Boolean);
    const vSearch = (v, toks) => !toks.length || toks.every((t) => v._q.includes(t)) || (toks.join('').length > 2 && v._q.replace(/ /g, '').includes(toks.join('')));
    const vFilter = (v, s, skip) => keys.every((k) => k === skip || !s[k].length || (v.a[k] || []).some((x) => s[k].includes(x)));

    const selectVariant = (c, i, manual) => {
      const v = c._v[i]; if (!v) return;
      c._cur = i; if (manual) c._manual = true;
      const img = c.querySelector('.pc-img img'); img.src = v.i; img.alt = v.n;
      c.querySelector('[data-code]').textContent = v.c || '';
      c.querySelectorAll('[data-link], .pc-img').forEach((a) => { a.href = v.u; });
      const qa = c.querySelector('[data-quote-add]'); qa.dataset.quoteAdd = v.id; qa.setAttribute('aria-label', v.n + ' ürününü teklif listesine ekle');
      c.querySelector('[data-cmp]').dataset.cmp = v.id;
      c.querySelectorAll('.sw').forEach((s) => s.setAttribute('aria-pressed', +s.dataset.v === i ? 'true' : 'false'));
      const n = c.querySelector('.sw-n'); if (n && c._v.length > 1) n.textContent = v.col;
      syncCmp();
    };
    cards.forEach((c) => {
      c.querySelectorAll('.sw').forEach((s) => s.addEventListener('click', () => { if (s.getAttribute('aria-disabled') !== 'true') selectVariant(c, +s.dataset.v, true); }));
      c.addEventListener('pc:select', (e) => selectVariant(c, e.detail, true));
    });

    const writeURL = (push) => {
      const p = new URLSearchParams();
      const s = sel(); keys.forEach((k) => { if (s[k].length) p.set(k, s[k].join(',')); });
      if (qIn && qIn.value.trim()) p.set('q', qIn.value.trim());
      if (sortSel && sortSel.value !== 'order') p.set('sirala', sortSel.value);
      const url = location.pathname + (p.toString() ? '?' + p.toString().replace(/%2C/g, ',') : '') + location.hash;
      if (url !== location.pathname + location.search + location.hash) history[push ? 'pushState' : 'replaceState']({ f: 1 }, '', url);
    };
    const readURL = () => {
      const p = new URLSearchParams(location.search);
      boxes.forEach((b) => { b.checked = (p.get(b.name) || '').split(',').includes(b.value); });
      if (qIn) qIn.value = p.get('q') || '';
      if (sortSel) sortSel.value = ['az', 'za'].includes(p.get('sirala')) ? p.get('sirala') : 'order';
    };
    const doSort = () => {
      const v = sortSel ? sortSel.value : 'order';
      const cmpf = v === 'order' ? (a, b) => a.dataset.order - b.dataset.order : (a, b) => a.dataset.name.localeCompare(b.dataset.name, 'tr') * (v === 'za' ? -1 : 1);
      cards.slice().sort(cmpf).forEach((c) => prods.appendChild(c));
    };
    const chip = (k, v, label) => '<button type="button" class="chip" data-chip-k="' + escH(k) + '" data-chip-v="' + escH(v) + '">' + label + '<span aria-hidden="true">×</span><span class="sr"> filtresini kaldır</span></button>';

    const apply = () => {
      const s = sel(); const toks = qTokens();
      const extra = Object.values(window.INC.filters);
      let models = 0, variants = 0;
      const ordered = Array.from(prods.children).filter((c) => c.classList.contains('pc'));
      const active = keys.some((k) => s[k].length) || toks.length;
      const matchList = [];
      ordered.forEach((c) => {
        const ok = c._v.map((v) => vSearch(v, toks) && vFilter(v, s) && extra.every((fn) => fn(v, c)));
        const n = ok.filter(Boolean).length;
        c._match = n > 0;
        if (n) { models++; variants += n; matchList.push(c); }
        c.querySelectorAll('.sw').forEach((sw) => { const off = active && !ok[+sw.dataset.v]; sw.setAttribute('aria-disabled', off ? 'true' : 'false'); sw.classList.toggle('is-off', off); sw.tabIndex = off ? -1 : 0; });
        if (n && !ok[c._cur]) selectVariant(c, ok.indexOf(true));
        else if (n && !active && !c._manual && c._cur !== 0) selectVariant(c, 0);
      });
      cards.forEach((c) => { c.hidden = true; });
      matchList.forEach((c, i) => { c.hidden = i >= shown && !c.classList.contains('is-hit'); });
      countEl.textContent = models; if (countV) countV.textContent = variants;
      empty.hidden = models > 0;
      const left = matchList.filter((c) => c.hidden).length;
      more.hidden = left <= 0; more.textContent = 'Daha fazla ürün göster (' + left + ')';
      // Seçenek sayıları (diğer seçimler sabitken)
      boxes.forEach((b) => {
        let n = 0;
        cards.forEach((c) => c._v.forEach((v) => { if (vSearch(v, toks) && vFilter(v, s, b.name) && (v.a[b.name] || []).includes(b.value)) n++; }));
        const lab = b.closest('.fo'); lab.querySelector('[data-n]').textContent = n;
        lab.classList.toggle('is-zero', n === 0 && !b.checked); b.disabled = n === 0 && !b.checked;
      });
      form && form.querySelectorAll('[data-fg]').forEach((g) => { const c = s[g.dataset.fg].length; const el = g.querySelector('[data-fg-sel]'); el.hidden = !c; el.textContent = c; });
      // Etiketler
      let chips = '';
      boxes.filter((b) => b.checked).forEach((b) => { chips += chip(b.name, b.value, escH(b.closest('[data-fg]').querySelector('summary span').textContent) + ': <b>' + escH(b.dataset.label) + '</b>'); });
      if (qIn && qIn.value.trim()) chips += chip('q', '', 'Arama: <b>' + escH(qIn.value.trim()) + '</b>');
      const nSel = boxes.filter((b) => b.checked).length;
      if (chipsEl) { chipsEl.innerHTML = chips + (chips ? '<button type="button" class="chip-clear" data-fclear-all>Tümünü temizle</button>' : ''); chipsEl.hidden = !chips; }
      if (emptyChips) emptyChips.innerHTML = chips;
      document.querySelectorAll('[data-fclear]').forEach((b) => { if (b.closest('.fp-head')) b.hidden = !nSel; });
      const badge = document.querySelector('[data-fp-badge]'); if (badge) { badge.hidden = !nSel; badge.textContent = nSel; }
      document.querySelectorAll('[data-fp-count]').forEach((x) => { x.textContent = models; });
    };
    window.INC.refresh = apply;
    const changed = (push) => { shown = size; writeURL(push); apply(); };
    if (form) form.addEventListener('change', () => changed(true));
    if (qIn) qIn.addEventListener('input', () => changed(false));
    if (sortSel) sortSel.addEventListener('change', () => { doSort(); changed(true); });
    const clearAll = (withQ) => { boxes.forEach((b) => { b.checked = false; }); if (withQ && qIn) qIn.value = ''; changed(true); };
    document.addEventListener('click', (e) => {
      const ch = e.target.closest('[data-chip-k]');
      if (ch) {
        if (ch.dataset.chipK === 'q') { qIn.value = ''; } else { const b = boxes.find((x) => x.name === ch.dataset.chipK && x.value === ch.dataset.chipV); if (b) b.checked = false; }
        changed(true); const first = chipsEl && chipsEl.querySelector('.chip'); if (first) first.focus(); else if (qIn) qIn.focus();
        return;
      }
      if (e.target.closest('[data-fclear-all]')) { clearAll(true); return; }
      if (e.target.closest('[data-fclear]')) clearAll(false);
    });
    more.addEventListener('click', () => {
      const first = cards.find((c) => c.hidden && c._match);
      shown += size; apply();
      const a = first && !first.hidden && first.querySelector('.pc-name a'); if (a) a.focus({ preventScroll: true });
    });
    window.addEventListener('popstate', () => { readURL(); doSort(); shown = size; apply(); });
    document.querySelectorAll('[data-view]').forEach((b) => b.addEventListener('click', () => {
      document.querySelectorAll('[data-view]').forEach((x) => x.setAttribute('aria-pressed', x === b ? 'true' : 'false'));
      prods.classList.toggle('is-list', b.dataset.view === 'list');
      try { localStorage.setItem('inc-view', b.dataset.view); } catch (e) {}
    }));
    try { if (localStorage.getItem('inc-view') === 'list') document.querySelector('[data-view="list"]').click(); } catch (e) {}

    // Mobil filtre paneli
    const openBtn = document.querySelector('[data-fp-open]');
    const mqD = matchMedia('(min-width: 900px)');
    let back = null, lastF = null;
    const closeP = () => {
      if (!panel || !panel.classList.contains('is-open')) return;
      panel.classList.remove('is-open'); document.body.classList.remove('is-locked');
      panel.removeAttribute('role'); panel.removeAttribute('aria-modal');
      if (back) back.classList.remove('is-on');
      if (openBtn) openBtn.setAttribute('aria-expanded', 'false');
      if (lastF) lastF.focus();
    };
    if (panel && openBtn) {
      back = document.createElement('div'); back.className = 'fp-back'; document.body.appendChild(back);
      back.addEventListener('click', closeP);
      openBtn.addEventListener('click', () => {
        lastF = openBtn; panel.classList.add('is-open'); back.classList.add('is-on'); document.body.classList.add('is-locked');
        panel.setAttribute('role', 'dialog'); panel.setAttribute('aria-modal', 'true'); openBtn.setAttribute('aria-expanded', 'true');
        const f = panel.querySelector('.fp-x'); if (f) f.focus();
      });
      panel.querySelectorAll('[data-fp-close]').forEach((b) => b.addEventListener('click', () => { closeP(); if (!mqD.matches) prods.scrollIntoView({ block: 'start' }); }));
      panel.addEventListener('keydown', (e) => { if (e.key === 'Escape') { e.preventDefault(); closeP(); } else if (panel.classList.contains('is-open')) trap(panel, e); });
      mqD.addEventListener('change', () => { if (mqD.matches) closeP(); });
    }
    readURL(); doSort(); hit(); apply();
    const nav = document.querySelector('[data-catnav]');
    const syncNav = () => { if (nav) nav.open = mqD.matches; };
    syncNav(); mqD.addEventListener('change', syncNav);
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
    const err = document.querySelector('[data-qty-err]');
    let last = 1;
    const upd = () => {
      const n = validQty(qtyIn.value);
      if (err) err.hidden = !!n || qtyIn.value === '';
      qtyIn.toggleAttribute('aria-invalid', !n);
      if (n) { last = n; prices.forEach((a) => { a.href = waLink(a.dataset.template.replace('{ADET}', n)); }); }
      return n;
    };
    document.querySelectorAll('[data-qty]').forEach((b) => b.addEventListener('click', () => { qtyIn.value = Math.min(QMAX, Math.max(1, (validQty(qtyIn.value) || last) + +b.dataset.qty)); upd(); }));
    qtyIn.addEventListener('input', () => { qtyIn.value = qtyIn.value.replace(/[^\d]/g, '').slice(0, 4); upd(); });
    qtyIn.addEventListener('blur', () => { if (qtyIn.value === '') { qtyIn.value = last; upd(); } });
    const bar = document.querySelector('.pd-sticky'), mainBtn = document.querySelector('.pd-buy');
    if (bar && mainBtn && 'IntersectionObserver' in window) {
      new IntersectionObserver(([en]) => { bar.classList.toggle('is-on', !en.isIntersecting && en.boundingClientRect.top < 0); layoutBottom(); }).observe(mainBtn);
    }
  }

  /* ================= Teklif listesi sayfası ================= */
  const qList = document.querySelector('[data-q-list]');
  let renderQuote = () => {};
  if (qList) {
    const qEmpty = document.querySelector('[data-q-empty]');
    const qSum = document.querySelector('[data-q-sum]');
    const formWrap = document.querySelector('[data-q-form-wrap]');
    const out = document.querySelector('[data-q-out]');
    const qForm = document.querySelector('[data-q-form]');
    let data = null;
    const catName = (it) => data.cats[it.c].n;
    const absUrl = (u) => new URL(ROOTP + u, location.href).href;
    const rows = () => quote.all().filter((x) => data.byId[x.id]).map((x) => ({ ...x, it: data.byId[x.id] }));
    const summary = () => {
      const r = rows();
      document.querySelector('[data-q-n]').textContent = r.length;
      document.querySelector('[data-q-total]').textContent = r.reduce((a, x) => a + x.q, 0);
    };
    renderQuote = () => {
      if (!data) return;
      const r = rows();
      qEmpty.hidden = r.length > 0; qSum.hidden = !r.length;
      if (!r.length) { qList.innerHTML = ''; formWrap.hidden = true; out.hidden = true; return; }
      qList.innerHTML = '<h2 class="sr">Listedeki ürünler</h2><ol class="q-items">' + r.map((x, i) => {
        const it = x.it;
        return '<li class="q-item" data-qid="' + escH(it.id) + '">' +
          '<a class="q-img" href="' + escH(it.u) + '" tabindex="-1" aria-hidden="true"><img src="' + escH(it.img) + '" alt="" width="96" height="96" loading="lazy"></a>' +
          '<div class="q-info"><p class="q-cat">' + escH(catName(it)) + '</p><h3><a href="' + escH(it.u) + '">' + escH(it.n) + '</a></h3>' +
          '<p class="q-meta">' + (it.code ? '<span>Kod: <b>' + escH(it.code) + '</b></span>' : '') + (it.col ? '<span>Renk: <b>' + escH(it.col) + '</b></span>' : '') + '</p></div>' +
          '<div class="q-qty"><label class="sr" for="qq-' + i + '">' + escH(it.n) + ' adedi</label><div class="qty"><button type="button" data-qd="-1" aria-label="Adedi azalt"' + (x.q <= 1 ? ' disabled' : '') + '>−</button>' +
          '<input id="qq-' + i + '" type="text" inputmode="numeric" pattern="[0-9]*" value="' + x.q + '" data-qin><button type="button" data-qd="1" aria-label="Adedi artır"' + (x.q >= QMAX ? ' disabled' : '') + '>+</button></div>' +
          '<p class="q-err" data-qerr hidden>1–9999 arası bir tam sayı girin.</p></div>' +
          '<button class="q-rm" type="button" data-qrm aria-label="' + escH(it.n) + ' ürününü listeden çıkar"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M3 6h18M8 6V4h8v2M6 6l1 14h10l1-14"/></svg><span>Kaldır</span></button></li>';
      }).join('') + '</ol>';
      summary();
    };
    qList.addEventListener('click', (e) => {
      const li = e.target.closest('[data-qid]'); if (!li) return;
      const id = li.dataset.qid;
      const d = e.target.closest('[data-qd]');
      if (d) { const cur = quote.all().find((x) => x.id === id); if (!cur) return; const n = Math.min(QMAX, Math.max(1, cur.q + +d.dataset.qd)); quote.set(id, n); renderQuote(); const nb = qList.querySelector('[data-qid="' + CSS.escape(id) + '"] [data-qd="' + d.dataset.qd + '"]'); if (nb && !nb.disabled) nb.focus(); else { const inp = qList.querySelector('[data-qid="' + CSS.escape(id) + '"] [data-qin]'); if (inp) inp.focus(); } return; }
      if (e.target.closest('[data-qrm]')) {
        const before = quote.all(); const it = data.byId[id];
        quote.remove(id); renderQuote();
        toast('<p class="toast-title">Listeden çıkarıldı</p><p class="toast-name">' + escH(it ? it.n : '') + '</p><div class="toast-acts"><button class="btn btn-white btn-sm" type="button" data-toast-act>Geri al</button></div>', { onAction: () => { quote.save(before); renderQuote(); } });
        const f = qList.querySelector('[data-qin]'); if (f) f.focus(); else document.querySelector('[data-q-empty] a').focus();
      }
    });
    qList.addEventListener('input', (e) => {
      const inp = e.target.closest('[data-qin]'); if (!inp) return;
      inp.value = inp.value.replace(/[^\d]/g, '').slice(0, 4);
      const li = inp.closest('[data-qid]'); const n = validQty(inp.value);
      li.querySelector('[data-qerr]').hidden = !!n; inp.toggleAttribute('aria-invalid', !n);
      if (n) { quote.set(li.dataset.qid, n); summary(); li.querySelector('[data-qd="-1"]').disabled = n <= 1; li.querySelector('[data-qd="1"]').disabled = n >= QMAX; }
    });
    qList.addEventListener('focusout', (e) => {
      const inp = e.target.closest('[data-qin]'); if (!inp) return;
      const li = inp.closest('[data-qid]'); const cur = quote.all().find((x) => x.id === li.dataset.qid);
      if (!validQty(inp.value) && cur) { inp.value = cur.q; inp.removeAttribute('aria-invalid'); li.querySelector('[data-qerr]').hidden = true; }
    });
    document.querySelector('[data-q-clear]').addEventListener('click', () => {
      const before = quote.all(); quote.save([]); renderQuote();
      toast('<p class="toast-title">Teklif listesi temizlendi</p><div class="toast-acts"><button class="btn btn-white btn-sm" type="button" data-toast-act>Geri al</button></div>', { onAction: () => { quote.save(before); renderQuote(); }, ms: 9000 });
    });
    document.querySelector('[data-q-start]').addEventListener('click', (e) => {
      e.preventDefault(); formWrap.hidden = false; formWrap.scrollIntoView({ behavior: 'smooth', block: 'start' });
      setTimeout(() => qForm.querySelector('input').focus({ preventScroll: true }), 350);
    });

    // Talep metni
    const fields = () => Object.fromEntries(new FormData(qForm).entries());
    const buildText = (f) => {
      const r = rows(); const total = r.reduce((a, x) => a + x.q, 0);
      let t = 'İNC Loto Toplu Teklif Talebi\n\nFirma: ' + f.firma.trim() + '\nYetkili: ' + f.ad.trim() + '\nE-posta: ' + f.eposta.trim() + '\nTelefon: ' + f.telefon.trim() + '\n\nTalep edilen ürünler:\n';
      r.forEach((x, i) => {
        t += '\n' + (i + 1) + '. ' + x.it.n + '\n';
        if (x.it.code) t += '   Kod: ' + x.it.code + '\n';
        if (x.it.col) t += '   Renk: ' + x.it.col + '\n';
        t += '   Adet: ' + x.q + '\n   Bağlantı: ' + absUrl(x.it.u) + '\n';
      });
      t += '\nFarklı ürün: ' + r.length + '\nToplam adet: ' + total + '\n';
      if ((f.not || '').trim()) t += '\nProje notu: ' + f.not.trim() + '\n';
      return t;
    };
    const short = (f) => 'Merhaba, İNC Loto toplu teklif talebim var (' + f.firma.trim() + ', ' + rows().length + ' ürün, toplam ' + rows().reduce((a, x) => a + x.q, 0) + ' adet). Ürün listesini bu mesajın altına yapıştırıyorum.';
    const WA_MAX = 3800, MAIL_MAX = 1900;
    let lastText = '';
    const copyText = (t) => (navigator.clipboard && window.isSecureContext ? navigator.clipboard.writeText(t) : Promise.reject()).catch(() => {
      const ta = document.querySelector('[data-q-text]'); ta.focus(); ta.select(); return document.execCommand('copy') ? Promise.resolve() : Promise.reject();
    });
    const setErr = (el, msg) => { const w = el.closest('.field'); w.classList.toggle('is-invalid', !!msg); el.toggleAttribute('aria-invalid', !!msg); let m = w.querySelector('.f-err'); if (!m) { m = document.createElement('small'); m.className = 'f-err'; w.appendChild(m); } m.textContent = msg || ''; m.hidden = !msg; };
    qForm.addEventListener('submit', (e) => {
      e.preventDefault();
      const f = fields(); const els = qForm.elements; const errs = [];
      const chk = (name, ok, msg) => { setErr(els[name], ok ? '' : msg); if (!ok) errs.push(els[name]); };
      chk('firma', f.firma.trim().length >= 2, 'Firma adını yazın.');
      chk('ad', f.ad.trim().length >= 3, 'Ad soyad yazın.');
      chk('eposta', /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(f.eposta.trim()), 'Geçerli bir e-posta adresi yazın.');
      chk('telefon', f.telefon.replace(/\D/g, '').length >= 10, 'Telefon numarasını alan koduyla yazın.');
      const box = document.querySelector('[data-q-form-err]');
      if (!rows().length) { box.hidden = false; box.textContent = 'Teklif listeniz boş.'; return; }
      if (errs.length) { box.hidden = false; box.textContent = 'Lütfen işaretli alanları kontrol edin.'; errs[0].focus(); return; }
      box.hidden = true;
      lastText = buildText(f);
      document.querySelector('[data-q-text]').value = lastText;
      const subj = 'İNC Loto toplu teklif talebi – ' + f.firma.trim();
      const waFull = waLink(lastText);
      const mailFull = 'mailto:info@incloto.com?subject=' + encodeURIComponent(subj) + '&body=' + encodeURIComponent(lastText);
      const waA = document.querySelector('[data-q-wa]'), mailA = document.querySelector('[data-q-mail]'), lim = document.querySelector('[data-q-limit]');
      const waLong = waFull.length > WA_MAX, mailLong = mailFull.length > MAIL_MAX;
      waA.href = waLong ? waLink(short(f)) : waFull; waA.dataset.long = waLong ? '1' : '';
      mailA.href = mailLong ? 'mailto:info@incloto.com?subject=' + encodeURIComponent(subj) + '&body=' + encodeURIComponent(short(f) + '\n\n') : mailFull; mailA.dataset.long = mailLong ? '1' : '';
      lim.hidden = !(waLong || mailLong);
      lim.textContent = 'Listeniz uzun olduğu için ' + (waLong && mailLong ? 'WhatsApp ve e-posta' : waLong ? 'WhatsApp' : 'e-posta') + ' bağlantısına tamamı sığmıyor. Düğmeye bastığınızda talep metni panoya kopyalanır; açılan mesaja yapıştırın veya CSV dosyasını ekleyin.';
      out.hidden = false; out.scrollIntoView({ behavior: 'smooth', block: 'start' });
      setTimeout(() => waA.focus({ preventScroll: true }), 400);
    });
    ['[data-q-wa]', '[data-q-mail]'].forEach((s) => document.querySelector(s).addEventListener('click', (e) => {
      if (e.currentTarget.dataset.long) copyText(lastText).then(() => toast('<p class="toast-title">Talep metni kopyalandı</p><p class="toast-meta">Açılan mesaja yapıştırıp gönderin.</p>', { tone: 'ok' })).catch(() => {});
    }));
    document.querySelector('[data-q-copy]').addEventListener('click', () => {
      copyText(lastText).then(() => toast('<p class="toast-title">Talep metni kopyalandı</p>', { tone: 'ok', ms: 3500 }))
        .catch(() => toast('<p class="toast-title">Kopyalanamadı</p><p class="toast-meta">Metni seçip elle kopyalayın.</p>', { tone: 'warn' }));
    });
    // CSV: hücreler tırnaklanır; =, +, -, @, sekme veya satır başıyla başlayan metinler formül olarak çalışmasın diye ' ile başlatılır
    const csvCell = (v) => { let s = String(v); if (typeof v === 'string' && /^[=+\-@\t\r]/.test(s)) s = "'" + s; return '"' + s.replace(/"/g, '""') + '"'; };
    document.querySelector('[data-q-csv]').addEventListener('click', () => {
      const r = rows();
      const lines = [['Sıra', 'Ürün adı', 'Ürün kodu', 'Renk', 'Kategori', 'Adet', 'Ürün bağlantısı']].concat(r.map((x, i) => [i + 1, x.it.n, x.it.code || '', x.it.col || '', catName(x.it), x.q, absUrl(x.it.u)]));
      lines.push([]); lines.push(['', 'Toplam adet', '', '', '', r.reduce((a, x) => a + x.q, 0), '']);
      const blob = new Blob(['\ufeff' + lines.map((l) => l.map(csvCell).join(';')).join('\r\n')], { type: 'text/csv;charset=utf-8' });
      const a = document.createElement('a'); a.href = URL.createObjectURL(blob);
      a.download = 'inc-loto-teklif-listesi-' + new Date().toISOString().slice(0, 10) + '.csv';
      document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500);
    });
    document.querySelector('[data-q-print]').addEventListener('click', () => {
      const f = fields(); const r = rows();
      document.querySelector('[data-q-print-sheet]').innerHTML = '<h1>İNC Loto Toplu Teklif Talebi</h1><p>' + escH(new Date().toLocaleDateString('tr-TR')) + '</p>' +
        '<dl><dt>Firma</dt><dd>' + escH(f.firma) + '</dd><dt>Yetkili</dt><dd>' + escH(f.ad) + '</dd><dt>E-posta</dt><dd>' + escH(f.eposta) + '</dd><dt>Telefon</dt><dd>' + escH(f.telefon) + '</dd></dl>' +
        '<table><thead><tr><th>#</th><th>Ürün</th><th>Kod</th><th>Renk</th><th>Adet</th></tr></thead><tbody>' +
        r.map((x, i) => '<tr><td>' + (i + 1) + '</td><td>' + escH(x.it.n) + '<br><small>' + escH(absUrl(x.it.u)) + '</small></td><td>' + escH(x.it.code || '–') + '</td><td>' + escH(x.it.col || '–') + '</td><td>' + x.q + '</td></tr>').join('') +
        '</tbody><tfoot><tr><td></td><td>Toplam (' + r.length + ' farklı ürün)</td><td></td><td></td><td>' + r.reduce((a, x) => a + x.q, 0) + '</td></tr></tfoot></table>' +
        ((f.not || '').trim() ? '<p><b>Proje notu:</b> ' + escH(f.not) + '</p>' : '') + '<p class="ps-foot">İNC Loto Ekipmanları · 0 (551) 942 62 12 · info@incloto.com</p>';
      window.print();
    });
    const skeleton = (n) => '<ol class="q-items q-skel" aria-hidden="true">' + Array.from({ length: Math.min(n, 4) }, () => '<li class="q-item"><span class="sk sk-img"></span><span class="sk-lines"><span class="sk"></span><span class="sk sk-s"></span></span></li>').join('') + '</ol><p class="sr" role="status">Teklif listeniz yükleniyor</p>';
    const pending = quote.all().length;
    if (!pending) { qList.innerHTML = ''; qEmpty.hidden = false; } else qList.innerHTML = skeleton(pending);
    const loadQ = () => getData().then((d) => {
      data = d;
      const raw = store.get(QK); const valid = quote.all().filter((x) => d.byId[x.id]);
      const dropped = raw.length - valid.length;
      if (dropped > 0) { quote.save(valid); toast('<p class="toast-title">' + dropped + ' kayıt listeden çıkarıldı</p><p class="toast-meta">Artık bulunmayan veya geçersiz ürün kayıtları temizlendi.</p>', { tone: 'warn' }); }
      renderQuote();
    }).catch(() => {
      pdata = null;
      if (!quote.all().length) return;
      qList.innerHTML = '<div class="q-error" role="alert"><b>Ürün bilgileri yüklenemedi.</b><span>Listeniz tarayıcınızda korunuyor; bağlantınızı kontrol edip tekrar deneyin.</span><button class="btn btn-dark btn-sm" type="button" data-retry>Tekrar dene</button></div>';
      qList.querySelector('[data-retry]').addEventListener('click', () => { qList.innerHTML = skeleton(quote.all().length); loadQ(); });
    });
    loadQ();
  }

  /* ================= Karşılaştırma sayfası ================= */
  const cRoot = document.querySelector('[data-c-root]');
  let renderCompare = () => {};
  if (cRoot) {
    const tools = document.querySelector('[data-c-tools]'), warn = document.querySelector('[data-c-warn]'), diff = document.querySelector('[data-c-diff]');
    let data = null;
    const NA = '<span class="na">Belirtilmemiş</span>';
    renderCompare = () => {
      if (!data) return;
      const ids = cmp.all().filter((id) => data.byId[id]);
      const items = ids.map((id) => data.byId[id]);
      tools.hidden = !items.length;
      if (!items.length) {
        warn.hidden = true;
        cRoot.innerHTML = '<div class="q-empty"><span class="q-empty-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 3 4 7l4 4M4 7h16M16 21l4-4-4-4M20 17H4"/></svg></span><h2>Karşılaştırma listeniz boş</h2><p>Ürün kartlarındaki veya ürün sayfalarındaki <b>Karşılaştır</b> düğmesiyle 2–4 ürün seçin.</p><a class="btn btn-red" href="urunler.html">Ürünleri incele</a></div>';
        return;
      }
      document.querySelector('[data-c-count]').innerHTML = '<b>' + items.length + '</b> ürün karşılaştırılıyor' + (items.length < 2 ? ' · karşılaştırma için en az 2 ürün seçin' : '');
      const cats = [...new Set(items.map((it) => it.c))];
      warn.hidden = cats.length < 2;
      warn.textContent = 'Seçilen ürünler farklı kategorilerden (' + cats.map((c) => data.cats[c].n).join(', ') + '). Teknik özellikler doğrudan karşılaştırılabilir olmayabilir.';
      const rowsDef = [
        ['Ürün kodu', (it) => it.code], ['Kategori', (it) => data.cats[it.c].n], ['Ürün ailesi', (it) => it.f], ['Renk', (it) => it.col],
        ['Malzeme', (it) => it.m], ['Ölçüler', (it) => (it.d || []).map((x) => x[0] + ': ' + x[1]).join(' · ')],
      ];
      const akeys = [];
      items.forEach((it) => Object.keys(it.a || {}).forEach((k) => { if (k !== 'renk' && !akeys.some((x) => x[0] === k && x[1] === it.c)) akeys.push([k, it.c]); }));
      const labels = {}; akeys.forEach(([k, c]) => { labels[k] = labels[k] || (data.fl[c] && data.fl[c][k]) || k; });
      [...new Set(akeys.map((x) => x[0]))].forEach((k) => rowsDef.push([labels[k], (it) => (it.a && it.a[k] ? it.a[k].join(', ') : '')]));
      rowsDef.push(['Öne çıkan özellikler', (it) => (it.k || []).length ? '<ul>' + it.k.map((x) => '<li>' + escH(x) + '</li>').join('') + '</ul>' : '', true]);
      const head = '<tr><th scope="col" class="c-lab">Ürün</th>' + items.map((it) => '<th scope="col"><div class="c-prod"><button class="c-rm" type="button" data-c-rm="' + escH(it.id) + '" aria-label="' + escH(it.n) + ' ürününü karşılaştırmadan çıkar">×</button><a href="' + escH(it.u) + '"><img src="' + escH(it.img) + '" alt="" width="160" height="160"><b>' + escH(it.n) + '</b></a></div></th>').join('') + '</tr>';
      const body = rowsDef.map(([lab, fn, rawHtml]) => {
        const vals = items.map((it) => fn(it) || '');
        const norm = vals.map((v) => foldT(v.replace(/<[^>]+>/g, '')).trim());
        const isDiff = items.length > 1 && new Set(norm).size > 1;
        if (vals.every((v) => !v) && lab !== 'Ürün kodu') return '';
        return '<tr class="' + (isDiff ? 'is-diff' : 'is-same') + '"><th scope="row" class="c-lab">' + escH(lab) + (isDiff ? '<span class="c-flag">Farklı</span>' : '') + '</th>' +
          vals.map((v) => '<td>' + (v ? (rawHtml ? v : escH(v)) : NA) + '</td>').join('') + '</tr>';
      }).join('');
      const acts = '<tr class="c-acts"><th scope="row" class="c-lab">İşlem</th>' + items.map((it) => '<td><a class="btn btn-white btn-sm" href="' + escH(it.u) + '">Ürünü incele</a><button class="btn btn-red btn-sm" type="button" data-quote-add="' + escH(it.id) + '">Teklife ekle</button></td>').join('') + '</tr>';
      cRoot.innerHTML = '<div class="c-wrap"><p class="c-hint" aria-hidden="true">Diğer ürünler için tabloyu yana kaydırın <span>→</span></p><div class="c-scroll" tabindex="0" role="region" aria-label="Karşılaştırma tablosu, yatay kaydırılabilir"><table class="ctable cols-' + items.length + (diff.checked ? ' only-diff' : '') + '"><thead>' + head + '</thead><tbody>' + body + acts + '</tbody></table></div></div>' +
        (items.length < CMAX ? '<p class="c-more"><a class="link-arrow" href="' + data.cats[items[0].c].p + '">' + escH(data.cats[items[0].c].n) + ' kategorisinden ürün ekle →</a></p>' : '');
      const sc = cRoot.querySelector('.c-scroll'); if (sc && window.INC.syncScrollHint) requestAnimationFrame(() => window.INC.syncScrollHint(sc));
    };
    cRoot.addEventListener('click', (e) => { const r = e.target.closest('[data-c-rm]'); if (r) { cmp.save(cmp.all().filter((x) => x !== r.dataset.cRm)); renderCompare(); } });
    diff.addEventListener('change', () => { const t = cRoot.querySelector('.ctable'); if (t) t.classList.toggle('only-diff', diff.checked); });
    document.querySelector('[data-c-clear]').addEventListener('click', () => { const before = cmp.all(); cmp.save([]); renderCompare(); toast('<p class="toast-title">Karşılaştırma temizlendi</p><div class="toast-acts"><button class="btn btn-white btn-sm" type="button" data-toast-act>Geri al</button></div>', { onAction: () => { cmp.save(before); renderCompare(); } }); });
    if (!cmp.all().length) { data = { byId: {}, cats: [] }; renderCompare(); data = null; }
    else cRoot.innerHTML = '<div class="c-skel" aria-hidden="true"><span class="sk"></span><span class="sk"></span><span class="sk"></span></div><p class="sr" role="status">Karşılaştırma yükleniyor</p>';
    const loadC = () => getData().then((d) => {
      data = d;
      const raw = cmp.all(); const ok = raw.filter((id) => d.byId[id]);
      if (ok.length !== raw.length) cmp.save(ok);
      renderCompare();
    }).catch(() => {
      pdata = null;
      if (!cmp.all().length) return;
      cRoot.innerHTML = '<div class="q-error" role="alert"><b>Ürün bilgileri yüklenemedi.</b><span>Seçimleriniz korunuyor; bağlantınızı kontrol edip tekrar deneyin.</span><button class="btn btn-dark btn-sm" type="button" data-retry>Tekrar dene</button></div>';
      cRoot.querySelector('[data-retry]').addEventListener('click', loadC);
    });
    loadC();
  }


  /* ================= Talep formları (İletişim + Eğitim) ================= */
  const REQ_TITLES = { urun: 'Ürün Teklifi Talebi', proje: 'Proje ve Teknik Destek Talebi', egitim: 'Eğitim ve Danışmanlık Talebi' };
  const REQ_SHORT = { urun: 'Ürün teklifi', proje: 'Proje ve teknik destek', egitim: 'Eğitim ve danışmanlık' };
  document.querySelectorAll('[data-req-form]').forEach((form) => {
    const scope = form.closest('[data-req]') ? document : form;
    const radios = Array.from(document.querySelectorAll('input[name="tur"]'));
    const out = form.querySelector('[data-req-out]');
    const errBox = form.querySelector('[data-req-err]');
    const prodBox = form.querySelector('[data-req-prod]');
    const quoteBox = form.querySelector('[data-req-quote]');
    const titleEl = document.querySelector('[data-req-title]');
    let lastText = '', prodLink = '';
    const type = () => (radios.find((r) => r.checked) || {}).value || form.dataset.reqType || 'urun';
    const setType = (t, user) => {
      const r = radios.find((x) => x.value === t); if (r) r.checked = true;
      form.querySelectorAll('[data-show]').forEach((g) => {
        const on = g.dataset.show.split(' ').includes(t);
        g.hidden = !on; g.querySelectorAll('input,select,textarea').forEach((i) => { i.disabled = !on; });
      });
      if (titleEl) titleEl.textContent = REQ_SHORT[t] || '';
      if (prodBox) prodBox.hidden = t !== 'urun' || !prodBox.innerHTML;
      if (quoteBox) quoteBox.hidden = t !== 'urun' || !quoteBox.innerHTML;
      out.hidden = true;
      if (user && radios.length) {
        const p = new URLSearchParams(location.search); p.set('tur', t); p.delete('konu');
        history.replaceState(null, '', location.pathname + '?' + p.toString() + location.hash);
      }
    };
    radios.forEach((r) => r.addEventListener('change', () => setType(r.value, true)));

    // Ön doldurma: ?tur=, ?urun=, ?kategori=, ?adet=, eski ?konu=
    const params = new URLSearchParams(location.search);
    let t0 = params.get('tur');
    const konu = params.get('konu');
    const catSel = form.querySelector('select[name="kategori"]');
    if (!t0 && konu) {
      const k = foldT(konu);
      if (k.includes('egitim')) t0 = 'egitim';
      else if (catSel && Array.from(catSel.options).some((o) => foldT(o.textContent) === k)) { t0 = 'urun'; catSel.value = Array.from(catSel.options).find((o) => foldT(o.textContent) === k).value; }
      else t0 = 'proje';
    }
    setType(REQ_TITLES[t0] ? t0 : type());
    if (catSel && params.get('kategori')) { const o = Array.from(catSel.options).find((x) => x.value === params.get('kategori')); if (o) catSel.value = o.value; }
    const adetIn = form.querySelector('[name="adet"]');
    if (adetIn && validQty(params.get('adet') || '')) adetIn.value = validQty(params.get('adet'));
    if (params.get('urun') && prodBox) {
      getData().then((d) => {
        const it = d.byId[params.get('urun')]; if (!it) return;
        const c = d.cats[it.c];
        form.querySelector('[name="urun"]').value = it.n;
        if (it.code) form.querySelector('[name="kod"]').value = it.code;
        if (catSel) { const o = Array.from(catSel.options).find((x) => foldT(x.textContent) === foldT(c.n)); if (o) catSel.value = o.value; }
        prodLink = new URL(ROOTP + it.u, location.href).href;
        prodBox.innerHTML = '<img src="' + escH(ROOTP + it.img) + '" alt="" width="64" height="64"><div><p class="rp-k">Seçili ürün</p><p class="rp-n"><a href="' + escH(ROOTP + it.u) + '">' + escH(it.n) + '</a></p><p class="rp-m">' + [it.code, it.col, c.n].filter(Boolean).map(escH).join(' · ') + '</p></div><button type="button" class="rp-x" data-rp-x aria-label="Seçili ürünü kaldır">×</button>';
        prodBox.hidden = type() !== 'urun';
        prodBox.querySelector('[data-rp-x]').addEventListener('click', () => {
          prodBox.innerHTML = ''; prodBox.hidden = true; prodLink = '';
          ['urun', 'kod'].forEach((n) => { form.querySelector('[name="' + n + '"]').value = ''; });
          const p = new URLSearchParams(location.search); p.delete('urun'); history.replaceState(null, '', location.pathname + '?' + p.toString() + location.hash);
          form.querySelector('[name="urun"]').focus();
        });
      }).catch(() => {});
    }
    if (quoteBox) {
      const n = quote.all().length;
      if (n) { quoteBox.innerHTML = '<p><b>Teklif listenizde ' + n + ' ürün var.</b> Birden çok ürün için ürün kodları ve adetleri içeren toplu talebi teklif listesinden hazırlayabilirsiniz.</p><a class="btn btn-dark btn-sm" href="' + ROOTP + 'teklif-listesi.html">Teklif listeme git</a>'; quoteBox.hidden = type() !== 'urun'; }
    }
    form.querySelectorAll('[data-int]').forEach((i) => i.addEventListener('input', () => { i.value = i.value.replace(/[^\d]/g, ''); }));

    const fieldErr = (el, msg) => {
      const w = el.closest('.field'); if (!w) return;
      w.classList.toggle('is-invalid', !!msg); el.toggleAttribute('aria-invalid', !!msg);
      let m = w.querySelector('.f-err');
      if (!m) { m = document.createElement('small'); m.className = 'f-err'; m.id = 'err-' + Math.random().toString(36).slice(2, 8); w.appendChild(m); }
      m.textContent = msg || ''; m.hidden = !msg;
      if (msg) el.setAttribute('aria-describedby', m.id); else el.removeAttribute('aria-describedby');
    };
    const buildText = () => {
      const t = type();
      const lines = ['İNC Loto – ' + REQ_TITLES[t], ''];
      const seen = new Set();
      form.querySelectorAll('input[name], select[name], textarea[name]').forEach((el) => {
        if (el.disabled || el.name === 'tur' || seen.has(el.name)) return;
        if (el.type === 'checkbox') {
          seen.add(el.name);
          const fs = el.closest('fieldset'); const vals = Array.from(form.querySelectorAll('input[name="' + el.name + '"]:checked')).map((x) => x.value);
          if (vals.length) lines.push(fs.dataset.label + ': ' + vals.join(', '));
          return;
        }
        let v = el.value.trim();
        if (el.tagName === 'SELECT') v = el.value ? el.options[el.selectedIndex].textContent : '';
        if (!v) return;
        if (el.tagName === 'TEXTAREA') { lines.push('', el.dataset.label + ':', v); return; }
        lines.push(el.dataset.label + ': ' + v);
        if (el.name === 'eposta') lines.push('');
      });
      if (prodLink && t === 'urun') lines.push('Ürün bağlantısı: ' + prodLink);
      return lines.join('\n').replace(/\n{3,}/g, '\n\n').trim() + '\n';
    };
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      const errs = [];
      const g = (n) => form.querySelector('[name="' + n + '"]');
      const chk = (el, ok, msg) => { if (!el || el.disabled) return; fieldErr(el, ok ? '' : msg); if (!ok) errs.push(el); };
      const tel = g('telefon').value.trim(), mail = g('eposta').value.trim();
      chk(g('yetkili'), g('yetkili').value.trim().length >= 3, 'Yetkili adını yazın (en az 3 karakter).');
      const telOk = !tel || tel.replace(/\D/g, '').length >= 10, mailOk = !mail || /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(mail);
      chk(g('telefon'), telOk && (tel || mail), !telOk ? 'Telefon numarasını alan koduyla yazın.' : 'Telefon veya e-postadan en az birini yazın.');
      chk(g('eposta'), mailOk, 'Geçerli bir e-posta adresi yazın (ör. ad@firma.com).');
      form.querySelectorAll('[data-int]').forEach((i) => { if (!i.disabled) chk(i, !i.value || (/^\d+$/.test(i.value) && +i.value >= 1), 'Pozitif bir tam sayı yazın.'); });
      if (errs.length) { errBox.hidden = false; errBox.textContent = errs.length === 1 ? 'Lütfen işaretli alanı kontrol edin.' : 'Lütfen işaretli ' + errs.length + ' alanı kontrol edin.'; errs[0].focus(); out.hidden = true; return; }
      errBox.hidden = true;
      lastText = buildText();
      out.querySelector('[data-req-text]').value = lastText;
      const firma = g('firma').value.trim();
      const subj = 'İNC Loto – ' + REQ_TITLES[type()] + (firma ? ' – ' + firma : '');
      const waFull = waLink(lastText), mailFull = 'mailto:info@incloto.com?subject=' + encodeURIComponent(subj) + '&body=' + encodeURIComponent(lastText);
      const shortT = 'Merhaba, İNC Loto için ' + REQ_TITLES[type()].toLocaleLowerCase('tr') + ' oluşturdum' + (firma ? ' (' + firma + ')' : '') + '. Ayrıntıları bu mesajın altına yapıştırıyorum.';
      const waA = out.querySelector('[data-req-wa]'), mailA = out.querySelector('[data-req-mail]'), lim = out.querySelector('[data-req-limit]');
      const waLong = waFull.length > 3800, mailLong = mailFull.length > 1900;
      waA.href = waLong ? waLink(shortT) : waFull; waA.dataset.long = waLong ? '1' : '';
      mailA.href = mailLong ? 'mailto:info@incloto.com?subject=' + encodeURIComponent(subj) + '&body=' + encodeURIComponent(shortT + '\n\n') : mailFull; mailA.dataset.long = mailLong ? '1' : '';
      lim.hidden = !(waLong || mailLong);
      lim.textContent = 'Metin uzun olduğu için bağlantıya tamamı sığmıyor. Düğmeye bastığınızda talep metni panoya kopyalanır; açılan mesaja yapıştırın.';
      out.hidden = false; out.focus({ preventScroll: true }); out.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
    form.addEventListener('input', (e) => { if (e.target.closest('.field.is-invalid')) fieldErr(e.target, ''); if (!out.hidden) out.hidden = true; });
    const copyT = (t) => (navigator.clipboard && window.isSecureContext ? navigator.clipboard.writeText(t) : Promise.reject()).catch(() => { const ta = out.querySelector('[data-req-text]'); ta.focus(); ta.select(); return document.execCommand('copy') ? Promise.resolve() : Promise.reject(); });
    out.querySelectorAll('[data-req-wa],[data-req-mail]').forEach((a) => a.addEventListener('click', () => { if (a.dataset.long) copyT(lastText).then(() => toast('<p class="toast-title">Talep metni kopyalandı</p><p class="toast-meta">Açılan mesaja yapıştırıp gönderin.</p>', { tone: 'ok' })).catch(() => {}); }));
    out.querySelector('[data-req-copy]').addEventListener('click', () => copyT(lastText).then(() => toast('<p class="toast-title">Talep metni kopyalandı</p>', { tone: 'ok', ms: 3500 })).catch(() => toast('<p class="toast-title">Kopyalanamadı</p><p class="toast-meta">Metni seçip elle kopyalayın.</p>', { tone: 'warn' })));
    void scope;
  });

  /* Harita: yalnızca istenince yüklenir */
  document.querySelectorAll('[data-map-load]').forEach((b) => b.addEventListener('click', () => {
    const box = b.closest('[data-map]');
    const f = document.createElement('iframe');
    f.src = box.dataset.map; f.title = 'İNC Loto konumu – Google Haritalar'; f.loading = 'lazy'; f.referrerPolicy = 'no-referrer-when-downgrade';
    f.setAttribute('allowfullscreen', '');
    box.innerHTML = ''; box.appendChild(f); box.classList.add('is-loaded');
  }));

  /* Karşılaştırma tablosu: kaydırma ipucu */
  const syncScrollHint = (sc) => {
    const max = sc.scrollWidth - sc.clientWidth;
    sc.parentElement.classList.toggle('can-scroll', max > 4);
    sc.parentElement.classList.toggle('at-end', sc.scrollLeft >= max - 4);
    sc.parentElement.classList.toggle('at-start', sc.scrollLeft <= 4);
  };
  document.addEventListener('scroll', (e) => { if (e.target.classList && e.target.classList.contains('c-scroll')) syncScrollHint(e.target); }, true);
  window.addEventListener('resize', () => document.querySelectorAll('.c-scroll').forEach(syncScrollHint));
  window.INC = window.INC || {}; window.INC.syncScrollHint = syncScrollHint;

  /* Sabit WhatsApp düğmesi: dokunmatik ekranda altında küçük bir kontrol kalırsa geçici olarak çekilir */
  const waF = document.querySelector('.wa-float');
  if (waF && document.elementsFromPoint) {
    const AVOID = '.mg-nav, .mt, .mg-card, .pc-actions, .pc-cmp, .sw, .qty, .q-rm, .sinfo-a, .lx-acts, .dx-tabs, .fp-actions, .c-rm, .c-acts, .pd-qty, .pd-cta, .form-actions, .req-out-acts, .qout-actions, .toast, .field, .q-sum, .pd-add, .pd-alt';
    let waT = 0;
    const waCheck = () => {
      waT = 0;
      if (innerWidth >= 900) { waF.classList.remove('is-tucked'); return; }
      const r = waF.getBoundingClientRect(); let hit = false;
      for (const [x, y] of [[r.left + r.width / 2, r.top + r.height / 2], [r.left + 4, r.top + 4], [r.right - 4, r.top + 4], [r.left + 4, r.bottom - 4], [r.right - 4, r.bottom - 4]]) {
        if (document.elementsFromPoint(x, y).some((el) => el !== waF && !waF.contains(el) && el.closest(AVOID))) { hit = true; break; }
      }
      waF.classList.toggle('is-tucked', hit);
    };
    const waQ = () => { if (!waT) waT = requestAnimationFrame(waCheck); };
    addEventListener('scroll', waQ, { passive: true }); addEventListener('resize', waQ); waQ();
  }

  /* Hero arama: geniş ekranda örnekli uzun yer tutucu, mobilde kısa */
  document.querySelectorAll('input[data-ph-wide]').forEach((inp) => {
    const shortPh = inp.placeholder, mq = matchMedia('(min-width: 600px)');
    const apply = () => { inp.placeholder = mq.matches ? inp.dataset.phWide : shortPh; };
    apply(); if (mq.addEventListener) mq.addEventListener('change', apply);
  });

  /* ================= Ana sayfa: lockout istasyonu ================= */
  const stx = document.querySelector('[data-station]');
  if (stx) {
    const S5 = JSON.parse(stx.dataset.station);
    const info = document.querySelector('[data-sinfo]');
    const def = info.querySelector('.sinfo-def'), cardEl = info.querySelector('[data-sinfo-card]');
    const fine = matchMedia('(hover: hover) and (pointer: fine)');
    let cur = null;
    const render = (d) => '<img src="' + escH('assets/img/cut/' + d.id + '-s.webp') + '" alt="" width="160" height="200">' +
      '<div><p class="sinfo-k"><a href="' + escH(d.cp) + '">' + escH(d.c) + '</a></p><h3>' + escH(d.n) + '</h3>' +
      '<p class="sinfo-m">' + (d.k ? 'Ürün kodu <b>' + escH(d.k) + '</b>' : 'Ürün kodu için ekibimize danışın') + (d.col ? ' · ' + escH(d.col) : '') + '</p>' +
      '<p class="sinfo-a"><a class="btn btn-dark btn-sm" href="' + escH(d.u) + '">Ürünü İncele</a><button class="btn btn-white btn-sm" type="button" data-quote-add="' + escH(d.id) + '">Teklife ekle</button></p></div>';
    const show = (id) => {
      const d = S5[id]; if (!d || cur === id) return;
      cur = id; def.hidden = true; cardEl.hidden = false; cardEl.innerHTML = render(d);
      stx.querySelectorAll('.si').forEach((a) => a.classList.toggle('is-on', a.dataset.sid === id));
    };
    stx.querySelectorAll('.si').forEach((a) => {
      a.addEventListener('mouseenter', () => { if (fine.matches) show(a.dataset.sid); });
      a.addEventListener('focus', () => show(a.dataset.sid));
      a.addEventListener('click', (ev) => { if (!fine.matches && cur !== a.dataset.sid) { ev.preventDefault(); show(a.dataset.sid); } });
    });
    // Mobil gruplar
    document.querySelectorAll('.mg').forEach((g) => {
      const track = g.querySelector('[data-mg-track]'), pos = g.querySelector('[data-mg-pos]'), box = g.querySelector('[data-mg-info]');
      const tiles = Array.from(track.querySelectorAll('.mt'));
      // Grup ekrana yaklaşınca yatayda gizli kalan görselleri de önceden yükle (kaydırınca boş kart görünmesin)
      const warm = () => track.querySelectorAll('img[loading="lazy"]').forEach((im) => { im.loading = 'eager'; });
      if ('IntersectionObserver' in window) {
        const wio = new IntersectionObserver((en) => { if (en.some((x) => x.isIntersecting)) { warm(); wio.disconnect(); } }, { rootMargin: '400px 0px' });
        wio.observe(g);
      } else warm();
      track.addEventListener('pointerdown', warm, { once: true, passive: true });
      const upd = () => {
        const w = track.clientWidth, sl = track.scrollLeft, kids = Array.from(track.children); let first = -1, last = -1;
        kids.forEach((li, i) => { if (first < 0 && li.offsetLeft + li.offsetWidth > sl + 8) first = i; if (li.offsetLeft + li.offsetWidth * 0.6 <= sl + w) last = i; });
        pos.textContent = (first + 1) + (last > first ? '–' + (last + 1) : '') + ' / ' + kids.length;
        g.classList.toggle('at-start', sl < 4); g.classList.toggle('at-end', sl + w >= track.scrollWidth - 4);
      };
      track.addEventListener('scroll', () => requestAnimationFrame(upd), { passive: true });
      window.addEventListener('resize', upd); upd();
      g.querySelectorAll('[data-mg-step]').forEach((b) => b.addEventListener('click', () => track.scrollBy({ left: +b.dataset.mgStep * track.clientWidth * 0.8, behavior: 'smooth' })));
      tiles.forEach((t) => t.addEventListener('click', () => {
        const on = t.getAttribute('aria-pressed') !== 'true';
        tiles.forEach((x) => x.setAttribute('aria-pressed', 'false'));
        if (!on) { box.innerHTML = '<p class="mg-hint">Bilgi için bir ürüne dokunun.</p>'; return; }
        t.setAttribute('aria-pressed', 'true');
        const d = S5[t.dataset.sid];
        box.innerHTML = '<div class="mg-card"><div><p class="sinfo-k">' + escH(d.c) + '</p><b>' + escH(d.n) + '</b><small>' + (d.k ? 'Ürün kodu ' + escH(d.k) : 'Ürün kodu için ekibimize danışın') + '</small></div><a class="btn btn-dark btn-sm" href="' + escH(d.u) + '">Ürünü İncele</a></div>';
      }));
    });
  }

  /* ================= Ana sayfa: ihtiyaca göre keşif (sekmeler) ================= */
  const dxTabs = document.querySelector('.dx-tabs');
  if (dxTabs) {
    const tabs = Array.from(dxTabs.querySelectorAll('[role=tab]'));
    const sel = (t, focus) => {
      tabs.forEach((x) => { const on = x === t; x.setAttribute('aria-selected', on); x.tabIndex = on ? 0 : -1; document.getElementById(x.getAttribute('aria-controls')).hidden = !on; });
      if (focus) t.focus();
    };
    tabs.forEach((t, i) => {
      t.addEventListener('click', () => sel(t));
      t.addEventListener('keydown', (ev) => {
        const vert = matchMedia('(min-width: 900px)').matches;
        const next = vert ? 'ArrowDown' : 'ArrowRight', prev = vert ? 'ArrowUp' : 'ArrowLeft';
        if (ev.key === next || ev.key === 'ArrowRight' || ev.key === 'ArrowDown') { ev.preventDefault(); sel(tabs[(i + 1) % tabs.length], true); }
        else if (ev.key === prev || ev.key === 'ArrowLeft' || ev.key === 'ArrowUp') { ev.preventDefault(); sel(tabs[(i - 1 + tabs.length) % tabs.length], true); }
        else if (ev.key === 'Home') { ev.preventDefault(); sel(tabs[0], true); } else if (ev.key === 'End') { ev.preventDefault(); sel(tabs[tabs.length - 1], true); }
      });
    });
  }

  /* ================= Ana sayfa: ürün seçkisi kartları (renk varyantı) ================= */
  document.querySelectorAll('[data-showcase] .pc').forEach((c) => {
    const vs = JSON.parse(c.dataset.variants);
    const sel = (i) => {
      const v = vs[i]; if (!v) return;
      const img = c.querySelector('.pc-img img'); img.src = v.i; img.alt = v.n;
      c.querySelector('[data-code]').textContent = v.c || '';
      c.querySelectorAll('[data-link], .pc-img').forEach((a) => { a.href = v.u; });
      const qa = c.querySelector('[data-quote-add]'); qa.dataset.quoteAdd = v.id; qa.setAttribute('aria-label', v.n + ' ürününü teklif listesine ekle');
      c.querySelector('[data-cmp]').dataset.cmp = v.id;
      c.querySelectorAll('.sw').forEach((s) => s.setAttribute('aria-pressed', +s.dataset.v === i ? 'true' : 'false'));
      const n = c.querySelector('.sw-n'); if (n && vs.length > 1) n.textContent = v.col;
      syncCmp();
    };
    c.querySelectorAll('.sw').forEach((s) => s.addEventListener('click', () => sel(+s.dataset.v)));
  });

  /* ================= Ana sayfa: EKED canlandırması ================= */
  const lx = document.querySelector('[data-lx]');
  if (lx) {
    const next = document.querySelector('[data-lx-next]'), reset = document.querySelector('[data-lx-reset]'), test = lx.querySelector('[data-lx-test]');
    const status = lx.querySelector('[data-lx-status] span');
    const items = document.querySelectorAll('[data-lx-steps] li');
    const labels = JSON.parse(next.dataset.labels);
    const msgs = ['Enerji var · makine çalışıyor', 'Şalter kapalı · kilitlenmedi, yeniden açılabilir', 'Aparat takılı · kişisel kilit bekleniyor', 'Kilitli ve etiketli · doğrulama yapın', 'Çalıştırma denendi · makine çalışmadı'];
    let step = 0;
    const set = (n) => {
      step = n; lx.dataset.step = n; status.textContent = msgs[n];
      items.forEach((li, i) => { li.classList.toggle('is-done', i < n); li.classList.toggle('is-cur', i === n); });
      next.hidden = n >= 4; if (n < 4) next.textContent = labels[n];
      reset.hidden = n === 0; test.disabled = n !== 3;
      if (n === 4) reset.focus();
    };
    next.addEventListener('click', () => { if (step === 3) test.click(); else set(step + 1); });
    test.addEventListener('click', () => { if (step !== 3) return; lx.classList.add('is-testing'); setTimeout(() => { lx.classList.remove('is-testing'); set(4); }, 700); });
    reset.addEventListener('click', () => { set(0); next.focus(); });
    set(0);
  }

  /* Bölümlerin yumuşak girişi (yalnız hareket tercih edilmiyorsa) */
  if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const els = document.querySelectorAll('.reveal');
    const io = new IntersectionObserver((ents) => ents.forEach((en) => { if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); } }), { rootMargin: '0px 0px -8% 0px' });
    els.forEach((el) => { el.classList.add('reveal-on'); io.observe(el); });
  }
}
