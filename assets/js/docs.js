/* NAQRA documentation — progressive enhancement only; every page reads fine without it. */
(function () {
  'use strict';

  var doc = document.documentElement;
  var lang = doc.lang === 'ar' ? 'ar' : 'en';
  var STORE_THEME = 'naqra-docs-theme';
  var STORE_LANG = 'naqra-docs-lang';
  var T = {
    ar: {
      dark: 'تفعيل الوضع الداكن', light: 'تفعيل الوضع الفاتح',
      results: function (n) { return n === 0 ? 'لا توجد نتائج' : (n === 1 ? 'نتيجة واحدة' : n + ' نتائج'); },
      hint: 'اكتب كلمتين على الأقل للبحث، مثل: شعار، سلة، توافق',
      none: 'لا توجد نتائج مطابقة. جرّب كلمة أخرى أو ابحث بالإنجليزية عن اسم الإعداد.'
    },
    en: {
      dark: 'Switch to dark mode', light: 'Switch to light mode',
      results: function (n) { return n === 0 ? 'No results' : (n === 1 ? '1 result' : n + ' results'); },
      hint: 'Type to search, for example: logo, cart, compatibility',
      none: 'No matching results. Try another word or a setting ID such as header_layout.'
    }
  }[lang];

  function save(key, value) { try { localStorage.setItem(key, value); } catch (e) { /* private mode */ } }

  save(STORE_LANG, lang);

  /* ---------------------------------------------------------------- theme */
  var themeBtn = document.querySelector('[data-theme-toggle]');
  function syncThemeBtn() {
    if (!themeBtn) return;
    var dark = doc.getAttribute('data-theme') === 'dark';
    themeBtn.setAttribute('aria-pressed', dark ? 'true' : 'false');
    themeBtn.setAttribute('aria-label', dark ? T.light : T.dark);
    themeBtn.title = dark ? T.light : T.dark;
  }
  if (themeBtn) {
    themeBtn.addEventListener('click', function () {
      var next = doc.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      doc.setAttribute('data-theme', next);
      save(STORE_THEME, next);
      syncThemeBtn();
    });
    syncThemeBtn();
  }

  /* ---------------------------------------------------------------- language switch keeps the section */
  var langLink = document.querySelector('[data-lang-switch]');
  function syncLangHash(hash) {
    if (!langLink) return;
    var base = langLink.getAttribute('href').split('#')[0];
    langLink.setAttribute('href', base + (hash || ''));
  }
  if (langLink) {
    langLink.addEventListener('click', function () { save(STORE_LANG, langLink.getAttribute('hreflang')); });
    syncLangHash(location.hash);
    window.addEventListener('hashchange', function () { syncLangHash(location.hash); });
  }

  /* ---------------------------------------------------------------- drawer */
  var sidebar = document.getElementById('sidebar');
  var menuBtn = document.querySelector('[data-menu-open]');
  var closeBtn = document.querySelector('[data-menu-close]');
  var scrim = document.querySelector('.scrim');
  var outside = [document.querySelector('.main'), document.querySelector('.toc'), document.querySelector('.topbar')];
  var narrow = window.matchMedia('(max-width: 1020px)');

  function setInert(on) {
    outside.forEach(function (el) {
      if (!el) return;
      if (on) el.setAttribute('inert', ''); else el.removeAttribute('inert');
    });
  }
  function openMenu() {
    if (!sidebar) return;
    sidebar.classList.add('open');
    sidebar.setAttribute('aria-modal', 'true');
    sidebar.setAttribute('role', 'dialog');
    if (scrim) scrim.hidden = false;
    menuBtn.setAttribute('aria-expanded', 'true');
    setInert(true);
    doc.style.overflow = 'hidden';
    var current = sidebar.querySelector('[aria-current="page"]') || sidebar.querySelector('a');
    window.setTimeout(function () { (closeBtn || current).focus(); }, 30);
  }
  function closeMenu(returnFocus) {
    if (!sidebar || !sidebar.classList.contains('open')) return;
    sidebar.classList.remove('open');
    sidebar.removeAttribute('aria-modal');
    sidebar.removeAttribute('role');
    if (scrim) scrim.hidden = true;
    menuBtn.setAttribute('aria-expanded', 'false');
    setInert(false);
    doc.style.overflow = '';
    if (returnFocus !== false) menuBtn.focus();
  }
  if (menuBtn && sidebar) {
    menuBtn.addEventListener('click', openMenu);
    if (closeBtn) closeBtn.addEventListener('click', function () { closeMenu(); });
    if (scrim) scrim.addEventListener('click', function () { closeMenu(); });
    sidebar.addEventListener('click', function (e) {
      if (e.target.closest('a') && narrow.matches) closeMenu(false);
    });
    sidebar.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { closeMenu(); return; }
      if (e.key !== 'Tab' || !sidebar.classList.contains('open')) return;
      var items = sidebar.querySelectorAll('a[href], button');
      var first = items[0], last = items[items.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    });
    var onChange = function () { if (!narrow.matches) closeMenu(false); };
    if (narrow.addEventListener) narrow.addEventListener('change', onChange); else narrow.addListener(onChange);
  }

  /* ---------------------------------------------------------------- open <details> that hold a linked target */
  function revealTarget() {
    if (!location.hash) return;
    var target;
    try { target = document.getElementById(decodeURIComponent(location.hash.slice(1))); } catch (e) { return; }
    if (!target) return;
    var d = target.closest('details');
    if (d && !d.open) { d.open = true; target.scrollIntoView(); }
  }
  revealTarget();
  window.addEventListener('hashchange', revealTarget);

  /* ---------------------------------------------------------------- table of contents scroll spy */
  var tocLinks = Array.prototype.slice.call(document.querySelectorAll('.toc a[href^="#"]'));
  if (tocLinks.length && 'IntersectionObserver' in window) {
    var map = {};
    tocLinks.forEach(function (a) { map[a.getAttribute('href').slice(1)] = a; });
    var heads = Object.keys(map).map(function (id) { return document.getElementById(id); }).filter(Boolean);
    var visible = {};
    var activeId = null;
    var setActive = function (id) {
      if (id === activeId) return;
      activeId = id;
      tocLinks.forEach(function (a) { a.classList.toggle('active', a === map[id]); });
    };
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { visible[en.target.id] = en.isIntersecting; });
      for (var i = 0; i < heads.length; i++) { if (visible[heads[i].id]) { setActive(heads[i].id); return; } }
    }, { rootMargin: '-70px 0px -65% 0px' });
    heads.forEach(function (h) { io.observe(h); });
  }

  /* ---------------------------------------------------------------- search */
  var dialog = document.getElementById('site-search');
  var input = dialog && dialog.querySelector('input');
  var list = dialog && dialog.querySelector('.search-results');
  var status = dialog && dialog.querySelector('.search-status');
  var index = window.NAQRA_SEARCH || [];
  var selected = -1;

  function norm(s) {
    return (s || '')
      .toLowerCase()
      .normalize('NFKD')
      .replace(/[̀-ًͯ-ٰٟـ]/g, '')
      .replace(/[آأإٱ]/g, 'ا')
      .replace(/ى/g, 'ي')
      .replace(/ة/g, 'ه')
      .replace(/[_\-.]+/g, ' ');
  }
  index.forEach(function (e) { e._t = norm(e.t); e._p = norm(e.p); e._x = norm(e.x); });

  function esc(s) { return s.replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }

  function highlight(text, terms) {
    var out = esc(text);
    terms.forEach(function (t) {
      if (t.length < 2) return;
      var re = new RegExp('(' + t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'ig');
      out = out.replace(re, '<mark>$1</mark>');
    });
    return out;
  }

  function snippet(e, terms) {
    var n = e._x;
    var pos = -1;
    for (var i = 0; i < terms.length && pos < 0; i++) pos = n.indexOf(terms[i]);
    var text = e.x;
    if (pos < 0 || text.length <= 160) return text.slice(0, 160) + (text.length > 160 ? '…' : '');
    var start = Math.max(0, pos - 60);
    return (start > 0 ? '…' : '') + text.slice(start, start + 170) + '…';
  }

  function run(q) {
    var terms = norm(q).split(/\s+/).filter(Boolean);
    list.innerHTML = '';
    selected = -1;
    if (!terms.length) { status.textContent = T.hint; return; }
    var scored = [];
    index.forEach(function (e) {
      var score = 0;
      for (var i = 0; i < terms.length; i++) {
        var t = terms[i];
        var inT = e._t.indexOf(t) > -1, inP = e._p.indexOf(t) > -1, inX = e._x.indexOf(t) > -1;
        if (!inT && !inP && !inX) return;
        score += (inT ? 12 : 0) + (inP ? 3 : 0) + (inX ? 2 : 0);
        if (e._t.indexOf(t) === 0) score += 4;
      }
      if (e.l === 1) score += 1;
      scored.push({ e: e, s: score });
    });
    scored.sort(function (a, b) { return b.s - a.s; });
    var top = scored.slice(0, 14);
    status.textContent = top.length ? T.results(scored.length) : T.none;
    var rawTerms = q.trim().split(/\s+/);
    top.forEach(function (r, i) {
      var li = document.createElement('li');
      li.setAttribute('role', 'presentation');
      var a = document.createElement('a');
      a.href = r.e.u;
      a.id = 'sr-' + i;
      a.setAttribute('role', 'option');
      a.innerHTML = '<span class="r-page">' + esc(r.e.p) + '</span>' +
        '<span class="r-title">' + highlight(r.e.t, rawTerms) + '</span>' +
        '<span class="r-text">' + highlight(snippet(r.e, terms), rawTerms) + '</span>';
      a.addEventListener('click', function () { closeSearch(false); });
      li.appendChild(a);
      list.appendChild(li);
    });
  }

  function move(step) {
    var items = list.querySelectorAll('a');
    if (!items.length) return;
    if (selected > -1) items[selected].setAttribute('aria-selected', 'false');
    selected = (selected + step + items.length) % items.length;
    items[selected].setAttribute('aria-selected', 'true');
    items[selected].scrollIntoView({ block: 'nearest' });
    input.setAttribute('aria-activedescendant', items[selected].id);
  }

  var lastFocus = null;
  function openSearch() {
    if (!dialog) return;
    lastFocus = document.activeElement;
    if (typeof dialog.showModal === 'function') dialog.showModal(); else dialog.setAttribute('open', '');
    input.focus();
    input.select();
    run(input.value);
  }
  function closeSearch(restore) {
    if (!dialog || !dialog.open) return;
    if (typeof dialog.close === 'function') dialog.close(); else dialog.removeAttribute('open');
    if (restore !== false && lastFocus) lastFocus.focus();
  }

  if (dialog) {
    Array.prototype.forEach.call(document.querySelectorAll('[data-search-open]'), function (b) {
      b.addEventListener('click', openSearch);
    });
    dialog.querySelector('[data-search-close]').addEventListener('click', function () { closeSearch(); });
    dialog.addEventListener('click', function (e) { if (e.target === dialog) closeSearch(); });
    dialog.addEventListener('cancel', function (e) { e.preventDefault(); closeSearch(); });
    input.addEventListener('input', function () { run(input.value); });
    input.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown') { e.preventDefault(); move(1); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); move(-1); }
      else if (e.key === 'Enter') {
        var items = list.querySelectorAll('a');
        var pick = items[selected > -1 ? selected : 0];
        if (pick) { e.preventDefault(); closeSearch(false); location.href = pick.href; }
      }
    });
    document.addEventListener('keydown', function (e) {
      var tag = (e.target.tagName || '').toLowerCase();
      var typing = tag === 'input' || tag === 'textarea' || e.target.isContentEditable;
      if ((e.key === 'k' || e.key === 'K') && (e.ctrlKey || e.metaKey)) { e.preventDefault(); openSearch(); }
      else if (e.key === '/' && !typing && !dialog.open) { e.preventDefault(); openSearch(); }
    });
  }
})();
