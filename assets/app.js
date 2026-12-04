// Engineering Judgment — small client behaviours. Storage is per-device and optional.
(function () {
  var store = {
    get: function (k) { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  };
  var root = document.documentElement;

  // theme toggle: auto -> dark -> light -> auto
  var theme = store.get('ej-theme');
  if (theme) root.setAttribute('data-theme', theme);
  var tb = document.getElementById('theme');
  if (tb) tb.addEventListener('click', function () {
    var cur = root.getAttribute('data-theme');
    var dark = matchMedia('(prefers-color-scheme: dark)').matches;
    var next = cur ? null : (dark ? 'light' : 'dark');
    if (next) root.setAttribute('data-theme', next); else root.removeAttribute('data-theme');
    store.set('ej-theme', next);
  });

  var read = store.get('ej-read') || {};

  // lesson page: reading progress, mark as read near the end, remember position
  if (document.body.classList.contains('lesson')) {
    var n = document.body.getAttribute('data-lesson');
    var bar = document.getElementById('progress');
    var pos = store.get('ej-pos') || {};
    if (pos[n] && !location.hash) window.scrollTo(0, pos[n]);
    var ticking = false;
    window.addEventListener('scroll', function () {
      if (ticking) return; ticking = true;
      requestAnimationFrame(function () {
        var h = document.documentElement.scrollHeight - innerHeight;
        var f = h > 0 ? Math.min(1, scrollY / h) : 1;
        if (bar) bar.style.width = (f * 100) + '%';
        pos[n] = scrollY; store.set('ej-pos', pos);
        store.set('ej-last', { n: +n, title: document.querySelector('h1').textContent, f: f });
        if (f > 0.85 && !read[n]) { read[n] = Date.now(); store.set('ej-read', read); }
        ticking = false;
      });
    }, { passive: true });
  }

  // home page: search, tag filter, read marks, resume link
  if (document.body.classList.contains('home')) {
    var cards = [].slice.call(document.querySelectorAll('.card'));
    var nRead = 0;
    cards.forEach(function (c) { if (read[c.dataset.n]) { c.classList.add('read'); nRead++; } });
    var pc = document.getElementById('progress-count');
    if (pc && nRead) pc.textContent = nRead + ' read';
    var last = store.get('ej-last');
    var resume = document.getElementById('resume');
    if (last && last.f < 0.85 && resume) {
      resume.href = 'lessons/L' + String(last.n).padStart(2, '0') + '.html';
      resume.innerHTML = 'Continue Lesson ' + String(last.n).padStart(2, '0') + '<small></small>';
      resume.querySelector('small').textContent = last.title;
      resume.hidden = false;
    }
    var q = document.getElementById('q'), tag = '';
    function apply() {
      var s = (q.value || '').trim().toLowerCase(), shown = 0;
      cards.forEach(function (c) {
        var ok = (!s || c.dataset.text.indexOf(s) >= 0) && (!tag || c.dataset.tags.split('|').indexOf(tag) >= 0);
        c.hidden = !ok; if (ok) shown++;
      });
      document.getElementById('empty').hidden = shown > 0;
    }
    q.addEventListener('input', apply);
    [].forEach.call(document.querySelectorAll('.chip'), function (b) {
      b.addEventListener('click', function () {
        [].forEach.call(document.querySelectorAll('.chip'), function (x) { x.classList.remove('on'); });
        b.classList.add('on'); tag = b.dataset.tag; apply();
      });
    });
  }

  // pull (swipe down) to refresh — added for the home-screen app, where the browser's own gesture is missing
  (function () {
    var standalone = window.navigator.standalone === true || matchMedia('(display-mode: standalone)').matches;
    var force = /[?&]ptr=1/.test(location.search);
    if (!standalone && !force) return;
    var ind = document.createElement('div');
    ind.id = 'ptr';
    ind.innerHTML = '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M12 4v11m0 0l-5-5m5 5l5-5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    document.body.appendChild(ind);
    var y0 = null, dy = 0, busy = false, TH = 72, MAX = 110;
    function set(d, anim) {
      ind.style.transition = anim ? 'transform .25s ease, opacity .25s ease' : 'none';
      ind.style.transform = 'translate(-50%,' + (d - 50) + 'px) rotate(' + (d >= TH ? 180 : d * 2) + 'deg)';
      ind.style.opacity = Math.min(1, d / TH);
      ind.classList.toggle('ready', d >= TH);
    }
    window.addEventListener('touchstart', function (e) {
      if (busy || scrollY > 0 || e.touches.length !== 1) { y0 = null; return; }
      y0 = e.touches[0].clientY; dy = 0;
    }, { passive: true });
    window.addEventListener('touchmove', function (e) {
      if (y0 === null) return;
      var d = e.touches[0].clientY - y0;
      if (d <= 0 || scrollY > 0) { if (dy) set(0, true); y0 = d <= 0 ? y0 : null; dy = 0; return; }
      dy = Math.min(MAX, d * 0.55);
      set(dy, false);
    }, { passive: true });
    window.addEventListener('touchend', function () {
      if (y0 === null) return;
      y0 = null;
      if (dy >= TH) {
        busy = true;
        ind.classList.add('spin');
        set(TH, true);
        var go = function () { location.reload(); };
        if (navigator.serviceWorker && navigator.serviceWorker.getRegistration) {
          navigator.serviceWorker.getRegistration().then(function (r) { return r && r.update(); })
            .catch(function () {}).then(go);
          setTimeout(go, 1500);
        } else go();
      } else set(0, true);
      dy = 0;
    });
  })();

  // offline support
  if ('serviceWorker' in navigator) {
    var swPath = document.body.classList.contains('lesson') ? '../sw.js' : 'sw.js';
    navigator.serviceWorker.register(swPath).catch(function () {});
  }
})();
