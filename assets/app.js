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

  // offline support
  if ('serviceWorker' in navigator) {
    var swPath = document.body.classList.contains('lesson') ? '../sw.js' : 'sw.js';
    navigator.serviceWorker.register(swPath).catch(function () {});
  }
})();
