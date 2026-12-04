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

  // pull (swipe down) to refresh, drawn as a pressure gauge with a relief valve:
  // pulling raises the pressure, past the red set point the valve lifts and the page reloads.
  (function () {
    var standalone = window.navigator.standalone === true || matchMedia('(display-mode: standalone)').matches;
    var force = /[?&]ptr=1/.test(location.search);
    if (!standalone && !force) return;
    var A0 = -125, A1 = 125, SET = 0.78;           // needle sweep (deg) and set point as fraction of span
    function pt(a, r) { a = a * Math.PI / 180; return (32 + r * Math.sin(a)).toFixed(2) + ' ' + (32 - r * Math.cos(a)).toFixed(2); }
    function arc(a, b, r) { return 'M' + pt(a, r) + ' A' + r + ' ' + r + ' 0 ' + (b - a > 180 ? 1 : 0) + ' 1 ' + pt(b, r); }
    var aSet = A0 + SET * (A1 - A0), ticks = '';
    for (var i = 0; i <= 10; i++) {
      var a = A0 + i * (A1 - A0) / 10, major = i % 5 === 0;
      ticks += '<path d="M' + pt(a, 24) + ' L' + pt(a, major ? 18.5 : 21) + '" class="g-tick' + (major ? ' major' : '') + '"/>';
    }
    var ind = document.createElement('div');
    ind.id = 'ptr';
    ind.setAttribute('aria-hidden', 'true');
    ind.innerHTML =
      '<svg viewBox="0 0 64 64" width="58" height="58">' +
      '<circle cx="32" cy="32" r="29" class="g-face"/>' +
      '<path d="' + arc(A0, aSet, 24) + '" class="g-track"/>' +
      '<path d="' + arc(aSet, A1, 24) + '" class="g-red"/>' + ticks +
      '<text x="32" y="47" class="g-unit">barg</text>' +
      '<g class="g-needle"><path d="M32 34.5 L30.6 32 L32 11 L33.4 32 Z"/></g>' +
      '<circle cx="32" cy="32" r="3.2" class="g-hub"/>' +
      '</svg><span class="g-cap">Pull to pressurise</span>';
    document.body.appendChild(ind);
    var needle = ind.querySelector('.g-needle'), cap = ind.querySelector('.g-cap');
    var y0 = null, dy = 0, busy = false, TH = 80, MAX = 115;
    function set(d, anim) {
      var f = Math.min(1, (d / TH) * SET);
      if (d > TH) f = Math.min(1, SET + (d - TH) / (MAX - TH) * (1 - SET));
      ind.style.transition = anim ? 'transform .3s ease, opacity .3s ease' : 'none';
      needle.style.transition = anim ? 'transform .3s ease' : 'none';
      ind.style.transform = 'translate(-50%,' + (Math.min(d, TH) - 78) + 'px)';
      ind.style.opacity = Math.min(1, d / (TH * 0.6));
      needle.style.transform = 'rotate(' + (A0 + f * (A1 - A0)) + 'deg)';
      var ready = d >= TH;
      ind.classList.toggle('ready', ready);
      cap.textContent = ready ? 'Release to relieve' : 'Pull to pressurise';
    }
    set(0, false);
    window.addEventListener('touchstart', function (e) {
      if (busy || scrollY > 0 || e.touches.length !== 1) { y0 = null; return; }
      y0 = e.touches[0].clientY; dy = 0;
    }, { passive: true });
    window.addEventListener('touchmove', function (e) {
      if (y0 === null) return;
      var d = e.touches[0].clientY - y0;
      if (d <= 0 || scrollY > 0) { if (dy) set(0, true); if (d > 0) y0 = null; dy = 0; return; }
      dy = Math.min(MAX, d * 0.55);
      set(dy, false);
    }, { passive: true });
    window.addEventListener('touchend', function () {
      if (y0 === null) return;
      y0 = null;
      if (dy >= TH) {
        busy = true;
        set(TH, true);
        ind.classList.add('lift');
        cap.textContent = 'Relieving… refreshing';
        if (navigator.vibrate) { try { navigator.vibrate(12); } catch (e) {} }
        var done = false, go = function () { if (!done) { done = true; location.reload(); } };
        setTimeout(function () {
          if (navigator.serviceWorker && navigator.serviceWorker.getRegistration) {
            navigator.serviceWorker.getRegistration().then(function (r) { return r && r.update(); })
              .catch(function () {}).then(go);
            setTimeout(go, 1500);
          } else go();
        }, 450);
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
