// ChE Mētis — small client behaviours. Storage is per-device and optional.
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

  // fetch a page (and its style sheets) as soon as a finger or pointer is on its link, so it opens without a wait
  var warmed = {};
  function warm(e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a || a.origin !== location.origin || a.pathname === location.pathname || !/(\.html|\/)$/.test(a.pathname)) return;
    var u = a.origin + a.pathname; if (warmed[u]) return; warmed[u] = 1;
    if (navigator.connection && navigator.connection.saveData) return;
    fetch(u).then(function (r) { return r.text(); }).then(function (t) {
      (t.match(/<link rel="stylesheet" href="[^"]+/g) || []).forEach(function (l) {
        var c = new URL(l.slice(l.lastIndexOf('"') + 1), u).href; if (!warmed[c]) { warmed[c] = 1; fetch(c).catch(function () {}); }
      });
    }).catch(function () { delete warmed[u]; });
  }
  ['pointerover', 'touchstart', 'focusin'].forEach(function (t) { document.addEventListener(t, warm, { passive: true }); });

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
        var pct = document.getElementById('tb-pct'); if (pct) pct.textContent = Math.round(f * 100) + '%';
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
      [].forEach.call(document.querySelectorAll('.cards .month'), function (mh) {   // textbook contents: hide empty month heads
        var n = mh.nextElementSibling, any = false;
        while (n && !n.classList.contains('month')) { if (!n.hidden) any = true; n = n.nextElementSibling; }
        mh.hidden = !any;
      });
      var after = true;   // no rule above the first lesson shown under each month
      [].forEach.call(document.querySelectorAll('.cards > li'), function (li) {
        if (li.classList.contains('month')) { after = true; return; }
        li.classList.toggle('first', after && !li.hidden); if (!li.hidden) after = false;
      });
    }
    q.addEventListener('input', apply);
    apply();
    // today block: say "Latest" once the newest lesson is no longer today's; quieten "New" once it is read
    var td = document.querySelector('.today');
    if (td) {
      var now = new Date(), iso = now.getFullYear() + '-' + String(now.getMonth() + 1).padStart(2, '0') + '-' + String(now.getDate()).padStart(2, '0');
      if (td.dataset.date !== iso) td.querySelector('.td-when').textContent = 'Latest';
    }
    var hn = document.getElementById('hb-new');
    if (hn && read[hn.dataset.n]) hn.classList.add('seen');
    // plates: point at (or tap) a part to name it; the part turns red and its note shows under the drawing
    [].forEach.call(document.querySelectorAll('.pl-fig'), function (fig) {
      var notes = JSON.parse(fig.dataset.notes), cap = fig.querySelector('.pl-note'), svg = fig.querySelector('svg'), cur = null;
      function show(p) {
        if (p === cur) return; cur = p;
        [].forEach.call(svg.querySelectorAll('.ln.hot'), function (x) { x.classList.remove('hot'); });
        cap.textContent = '';
        if (!p || !notes[p]) return;
        [].forEach.call(svg.querySelectorAll('.ln[data-p="' + p + '"]'), function (x) { x.classList.add('hot'); });
        var b = document.createElement('b'); b.textContent = notes[p][0] + '.—';
        cap.appendChild(b); cap.appendChild(document.createTextNode(' ' + notes[p][1]));
      }
      svg.addEventListener('pointerover', function (e) { var h = e.target.closest('.hit'); if (h) show(h.dataset.p); });
      svg.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') show(null); });
      svg.addEventListener('click', function (e) { var h = e.target.closest('.hit'); show(h ? h.dataset.p : null); });
    });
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
    var TBK = document.documentElement.classList.contains('tb');
    if (TBK) {                                       // textbook design: a P&ID pressure indicator, PI-101, on its impulse line
      ticks = '';
      for (var j = 0; j <= 10; j++) {
        var aj = A0 + j * (A1 - A0) / 10, mj = j % 5 === 0;
        ticks += '<path d="M' + pt(aj, 22.5) + ' L' + pt(aj, mj ? 18.5 : 20.5) + '" class="g-tick' + (mj ? ' major' : '') + '"/>';
      }
      var hatch = '';
      for (var k = 0; k <= 6; k++) { var ah = aSet + k * (A1 - aSet) / 6; hatch += '<path d="M' + pt(ah, 22.8) + ' L' + pt(ah + 3, 25.2) + '" class="g-hatch"/>'; }
    }
    var ind = document.createElement('div');
    ind.id = 'ptr';
    ind.setAttribute('aria-hidden', 'true');
    ind.innerHTML = TBK ?
      '<svg viewBox="0 0 64 84" width="52" height="68">' +
      '<line x1="32" y1="59" x2="32" y2="84" class="g-line"/>' +
      '<circle cx="32" cy="32" r="27" class="g-face"/>' + ticks +
      '<path d="' + arc(aSet, A1, 22.8) + '" class="g-red"/>' + hatch +
      '<text x="32" y="44" class="g-tag">PI</text><text x="32" y="51" class="g-no">101</text>' +
      '<g class="g-needle"><path d="M32 34 L31.3 32 L32 13.5 L32.7 32 Z"/></g>' +
      '<circle cx="32" cy="32" r="1.6" class="g-hub"/>' +
      '</svg><span class="g-cap">Pull to pressurise</span>'
      :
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

  // desktop: keep contents open in the sidebar and highlight the section being read
  var toc = document.querySelector('.toc');
  if (toc) {
    var wide = matchMedia('(min-width: 1100px)');
    var syncToc = function () { if (wide.matches) toc.open = true; };
    syncToc(); if (wide.addEventListener) wide.addEventListener('change', syncToc);
    var links = [].slice.call(toc.querySelectorAll('a'));
    var heads = links.map(function (a) { return document.getElementById(a.getAttribute('href').slice(1)); });
    var spy = false;
    var mark = function () {
      spy = false;
      var cur = 0;
      heads.forEach(function (h, i) { if (h && h.getBoundingClientRect().top < 160) cur = i; });
      links.forEach(function (a, i) { a.classList.toggle('on', i === cur); });
      var sec = document.getElementById('tb-sec');
      if (sec) {
        if (!sec.dataset.title) sec.dataset.title = sec.textContent;
        var past = heads[0] && heads[0].getBoundingClientRect().top < 160;
        var label = past ? (document.documentElement.classList.contains('tb') ? '§ ' : '') + (cur + 1) + ' · ' + links[cur].textContent.replace(/^\s*\d+\s*/, '') : sec.dataset.title;
        if (sec.textContent !== label) {
          // keep Greek letters lower-case-shaped in the upper-case running head
          sec.innerHTML = label.replace(/[&<>]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]; })
            .replace(/([\u0370-\u03FF]+)/g, '<span class="nt">$1</span>');
          sec.classList.remove('flip'); void sec.offsetWidth; sec.classList.add('flip'); }
      }
    };
    window.addEventListener('scroll', function () { if (!spy) { spy = true; requestAnimationFrame(mark); } }, { passive: true });
    mark();
    toc.addEventListener('click', function (e) { if (e.target.tagName === 'A' && !wide.matches) toc.open = false; });
  }

  // podcast player: playback speed (remembered), resume position, lock-screen info
  var ep = document.getElementById('ep');
  if (ep) {
    var rates = [1, 1.25, 1.5, 1.75], rb = document.querySelector('.listen .rate, .ep .rate');
    var r0 = store.get('ej-rate') || 1;
    function setRate(r) { ep.playbackRate = r; ep.defaultPlaybackRate = r; rb.textContent = r + '×'; store.set('ej-rate', r); }
    setRate(r0);
    rb.addEventListener('click', function () { setRate(rates[(rates.indexOf(ep.playbackRate) + 1) % rates.length] || 1); });
    var n2 = document.body.getAttribute('data-lesson'), apos = store.get('ej-apos') || {};
    ep.addEventListener('loadedmetadata', function () { if (apos[n2] && apos[n2] < ep.duration - 5) ep.currentTime = apos[n2]; });
    ep.addEventListener('timeupdate', function () { apos[n2] = Math.floor(ep.currentTime); store.set('ej-apos', apos); });
    // episode player (textbook design): play/pause, track with buffered range, elapsed / remaining, skips
    var box = document.querySelector('.ep');
    if (box) {
      var pb = box.querySelector('.ep-play'), bar = box.querySelector('.ep-bar'), fill = box.querySelector('.ep-fill'),
          buf = box.querySelector('.ep-buf'), cur = box.querySelector('.ep-cur'), left = box.querySelector('.ep-left');
      var fmt = function (s) { s = Math.max(0, Math.floor(s || 0)); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); };
      var dur = function () { return isFinite(ep.duration) && ep.duration > 0 ? ep.duration : +bar.getAttribute('aria-valuemax') || 1; };
      var show = function (c) {
        var d = dur(); c = Math.min(d, Math.max(0, c || 0));
        fill.style.width = (100 * c / d) + '%';
        cur.textContent = fmt(c); left.textContent = '−' + fmt(d - c);
        bar.setAttribute('aria-valuenow', Math.floor(c));
        bar.setAttribute('aria-valuetext', fmt(c) + ' of ' + fmt(d));
      };
      var paint = function () { show(ep.currentTime); };
      var paintBuf = function () {
        try { if (ep.buffered.length) buf.style.width = Math.min(100, 100 * ep.buffered.end(ep.buffered.length - 1) / dur()) + '%'; } catch (_) {}
      };
      var whenReady = function (fn) {
        if (isFinite(ep.duration)) fn(); else { ep.addEventListener('loadedmetadata', fn, { once: true }); if (ep.readyState === 0) ep.load(); }
      };
      var jump = function (t) { whenReady(function () { ep.currentTime = Math.min(dur() - 0.5, Math.max(0, t)); paint(); }); };
      pb.addEventListener('click', function () {
        if (ep.paused) { box.classList.add('loading'); var p = ep.play(); if (p && p.catch) p.catch(function () { box.classList.remove('loading'); }); }
        else ep.pause();
      });
      ep.addEventListener('play', function () { box.classList.add('playing'); pb.setAttribute('aria-label', 'Pause the episode'); });
      ep.addEventListener('playing', function () { box.classList.remove('loading'); });
      ep.addEventListener('waiting', function () { if (!ep.paused) box.classList.add('loading'); });
      ep.addEventListener('pause', function () { box.classList.remove('playing', 'loading'); pb.setAttribute('aria-label', 'Play the episode'); });
      ep.addEventListener('ended', function () { box.classList.remove('playing', 'loading'); });
      ep.addEventListener('timeupdate', function () { if (!box.classList.contains('dragging')) paint(); });
      ep.addEventListener('loadedmetadata', paint);
      ep.addEventListener('progress', paintBuf);
      [].forEach.call(box.querySelectorAll('.ep-skip'), function (b) {
        b.addEventListener('click', function () { jump((ep.currentTime || apos[n2] || 0) + (+b.getAttribute('data-skip'))); });
      });
      // drag the knob (mouse, pen or finger): the track follows the pointer, the audio jumps on release
      var dragging = false;
      var frac = function (x) { var r = bar.getBoundingClientRect(); return Math.min(1, Math.max(0, (x - r.left) / r.width)); };
      bar.addEventListener('pointerdown', function (e) {
        dragging = true; box.classList.add('dragging');
        try { bar.setPointerCapture(e.pointerId); } catch (_) {}
        show(frac(e.clientX) * dur()); e.preventDefault();
      });
      bar.addEventListener('pointermove', function (e) { if (dragging) show(frac(e.clientX) * dur()); });
      bar.addEventListener('pointerup', function (e) {
        if (!dragging) return; dragging = false; box.classList.remove('dragging'); jump(frac(e.clientX) * dur());
      });
      bar.addEventListener('pointercancel', function () { dragging = false; box.classList.remove('dragging'); paint(); });
      bar.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); jump((ep.currentTime || 0) + (e.key === 'ArrowRight' ? 15 : -15)); }
        if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); pb.click(); }
      });
      if (apos[n2]) show(apos[n2]);
      if ('mediaSession' in navigator) {
        try {
          navigator.mediaSession.setActionHandler('seekbackward', function () { jump((ep.currentTime || 0) - 15); });
          navigator.mediaSession.setActionHandler('seekforward', function () { jump((ep.currentTime || 0) + 15); });
        } catch (_) {}
      }
    }
    ep.addEventListener('play', function () {
      ep.playbackRate = store.get('ej-rate') || 1;
      if ('mediaSession' in navigator && window.MediaMetadata) {
        navigator.mediaSession.metadata = new MediaMetadata({
          title: document.querySelector('h1').textContent, artist: 'ChE Mētis', album: 'Lesson ' + String(n2).padStart(2, '0'),
          artwork: [{ src: new URL('assets/podcast-cover.jpg', document.querySelector('link[rel=manifest]').href).href, sizes: '1400x1400', type: 'image/jpeg' }]
        });
      }
    });
  }

  // working-margin panels: open on wide screens, collapsed on phones
  var sides = document.querySelectorAll('.rail .side');
  if (sides.length && !matchMedia('(min-width: 1400px)').matches) [].forEach.call(sides, function (d) { d.open = false; });

  // margin notes: align each with the paragraph where its term first appears, without overlaps
  var TB = document.documentElement.classList.contains('tb');   // textbook design: notes are laid out by CSS
  var notes = TB ? [] : [].slice.call(document.querySelectorAll('.prose > .gloss'));
  if (notes.length) {
    var wideM = matchMedia('(min-width: 1400px)');
    var place = function () {
      var prose = document.querySelector('.prose'), rail = document.querySelector('.prose > .rail');
      var floor = rail && wideM.matches ? 24 + rail.offsetHeight + 16 : 0;
      notes.forEach(function (n) {
        if (!wideM.matches) { n.style.top = ''; return; }
        var anchor = n.nextElementSibling;
        while (anchor && anchor.classList.contains('gloss')) anchor = anchor.nextElementSibling;
        var top = Math.max(anchor ? anchor.offsetTop : 0, floor);
        n.style.top = top + 'px';
        floor = top + n.offsetHeight + 12;
      });
    };
    place(); window.addEventListener('resize', place); window.addEventListener('load', place);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(place);
  }

  // textbook design, desktop: hang margin notes in the right margin. A glossary note sits level with the
  // first line of its paragraph; an equation name sits level with the equation number. Notes never overlap:
  // a note that would collide is pushed down below the one before it.
  if (TB) (function () {
    var prose = document.querySelector('body.lesson .prose'); if (!prose) return;
    var tbNotes = [].slice.call(prose.querySelectorAll(':scope > aside.gloss'));
    var leftNotes = [].slice.call(prose.querySelectorAll(':scope > aside.brush'));
    if (!tbNotes.length && !leftNotes.length) return;
    var wide = matchMedia('(min-width: 1101px)');
    function target(n) {
      var a = n.nextElementSibling;
      while (a && a.tagName === 'ASIDE' && (a.classList.contains('gloss') || a.classList.contains('brush'))) a = a.nextElementSibling;
      return a;
    }
    // On one-column screens a glossary note goes after the paragraph that uses the term, so it explains a word
    // the reader has just met; on wide screens it hangs beside the paragraph, so it goes back in front.
    var gl = tbNotes.filter(function (n) { return !n.classList.contains('eqnote'); }).map(function (n) { return { n: n, a: target(n) }; });
    var isAfter = false;
    function order(after) {
      if (after === isAfter) return; isAfter = after;
      gl.forEach(function (o) {
        if (!o.a) return;
        if (!after) { o.a.before(o.n); return; }
        var ref = o.a, nx;
        while ((nx = ref.nextElementSibling) && gl.some(function (g) { return g.n === nx && g.a === o.a; })) ref = nx;
        ref.after(o.n);
      });
    }
    function lay() {
      order(!wide.matches);
      if (!wide.matches) {
        prose.classList.remove('notes-js');
        tbNotes.concat(leftNotes).forEach(function (n) { n.classList.remove('placed'); n.style.top = ''; });
        return;
      }
      prose.classList.add('notes-js');
      tbNotes.concat(leftNotes).forEach(function (n) { n.classList.add('placed'); });
      var base = prose.getBoundingClientRect().top, floor = -1e9;
      // wide figures reach into the margin: no note may sit beside one
      var blocks = [].map.call(prose.querySelectorAll(':scope > figure, :scope > .table-wrap.wide'), function (f) {
        var r = f.getBoundingClientRect(); return [r.top - base - 8, r.bottom - base + 8]; });
      tbNotes.forEach(function (n) {
        var a = target(n), top = 0;
        var lh = parseFloat(getComputedStyle(n).lineHeight) || 20;
        if (a) {
          if (n.classList.contains('eqnote')) {
            var no = a.querySelector('.eqno') || a, r = no.getBoundingClientRect();
            top = r.top + r.height / 2 - base - lh / 2;
          } else {
            var ar = a.getBoundingClientRect(), alh = parseFloat(getComputedStyle(a).lineHeight) || lh;
            top = ar.top - base + (alh - lh) / 2;
          }
        }
        top = Math.max(top, floor);
        var h = n.offsetHeight;
        blocks.forEach(function (bk) { if (top < bk[1] && top + h > bk[0]) top = bk[1]; });
        n.style.top = Math.round(top) + 'px';
        floor = top + n.offsetHeight + 14;
      });
      // left margin: brush-up notes, level with the paragraph that raises the subject
      var lfloor = -1e9;
      leftNotes.forEach(function (n) {
        var a = target(n), top = a ? a.getBoundingClientRect().top - base : 0;
        top = Math.max(top, lfloor);
        var h = n.offsetHeight;
        blocks.forEach(function (bk) { if (top < bk[1] && top + h > bk[0]) top = bk[1]; });
        n.style.top = Math.round(top) + 'px';
        lfloor = top + h + 18;
      });
    }
    var raf = 0; function soon() { cancelAnimationFrame(raf); raf = requestAnimationFrame(lay); }
    lay(); window.addEventListener('resize', soon); window.addEventListener('load', soon);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(soon);
    if ('ResizeObserver' in window) new ResizeObserver(soon).observe(prose);
  })();

  // click a figure to view it full size
  var figs = document.querySelectorAll('.prose figure img');
  if (figs.length && !document.querySelector('.prose figure .plate')) {   // textbook plates have their own viewer below
    var z = document.createElement('div'); z.id = 'zoom'; z.innerHTML = '<img alt="">'; document.body.appendChild(z);
    z.addEventListener('click', function () { z.classList.remove('on'); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') z.classList.remove('on'); });
    [].forEach.call(figs, function (im) { im.addEventListener('click', function () { z.firstChild.src = im.src; z.firstChild.alt = im.alt; z.classList.add('on'); }); });
  }

  // textbook design: plates engraved or in colour (remembered); click a plate to see it large
  var pb = document.getElementById('plates');
  if (pb) {
    var setInk = function (on) { document.body.classList.toggle('ink', on); pb.setAttribute('aria-pressed', on); pb.textContent = on ? 'Plates: engraved' : 'Plates: colour'; };
    setInk(store.get('ej-ink') !== false);
    pb.addEventListener('click', function () { var on = !document.body.classList.contains('ink'); setInk(on); store.set('ej-ink', on); });
  }
  var plates = document.querySelectorAll('.prose figure .plate');
  if (plates.length && !document.getElementById('zoom')) {
    // figure viewer (all screens): opens full screen fitted, zoom with + / -, wheel, pinch or double-tap, drag to move, x or Esc to close
    var zz = document.createElement('div'); zz.id = 'zoom'; zz.setAttribute('role', 'dialog'); zz.setAttribute('aria-modal', 'true');
    zz.innerHTML = '<div class="zstage"></div>'
      + '<button class="zclose" type="button" aria-label="Close the figure"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 3.5l9 9M12.5 3.5l-9 9"/></svg></button>'
      + '<div class="zbar"><button class="zout" type="button" aria-label="Zoom out"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 8h9"/></svg></button>'
      + '<button class="zfit" type="button" aria-label="Fit to screen">100%</button>'
      + '<button class="zin" type="button" aria-label="Zoom in"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 8h9M8 3.5v9"/></svg></button></div>';
    document.body.appendChild(zz);
    var stage = zz.querySelector('.zstage'), zfit = zz.querySelector('.zfit');
    var el = null, nw = 1, fit = 1, sc = 1, last = null;
    var PAD = 16;
    var apply = function (ns, cx, cy) {
      ns = Math.min(Math.max(ns, fit), Math.max(fit * 8, 3));
      var r = stage.getBoundingClientRect();
      if (cx == null) { cx = r.width / 2; cy = r.height / 2; }
      var e0 = el.getBoundingClientRect();                       // the point under (cx, cy), in drawing units
      var px = (r.left + cx - e0.left) / sc, py = (r.top + cy - e0.top) / sc;
      sc = ns; el.style.width = Math.round(nw * sc) + 'px';
      var e1 = el.getBoundingClientRect();
      stage.scrollLeft += (e1.left + px * sc) - (r.left + cx);
      stage.scrollTop += (e1.top + py * sc) - (r.top + cy);
      zfit.textContent = Math.round(100 * sc / fit) + '%';
      zz.classList.toggle('zoomed-in', sc > fit * 1.01);
    };
    var open = function (pl) {
      var src = pl.querySelector('svg, img'); if (!src) return;
      el = src.cloneNode(true); el.removeAttribute('width'); el.removeAttribute('height'); el.classList.add('zimg');
      if (el.tagName === 'IMG') nw = src.naturalWidth || src.getBoundingClientRect().width * 2;
      else nw = (src.viewBox && src.viewBox.baseVal && src.viewBox.baseVal.width) || src.getBoundingClientRect().width * 2;
      var nh = el.tagName === 'IMG' ? (src.naturalHeight || nw * .7) : ((src.viewBox && src.viewBox.baseVal && src.viewBox.baseVal.height) || nw * .7);
      stage.innerHTML = ''; stage.appendChild(el);
      zz.classList.add('on'); document.documentElement.classList.add('zoomed'); last = pl;
      var r = stage.getBoundingClientRect();
      fit = Math.min((r.width - 2 * PAD) / nw, (r.height - PAD - 84) / nh);
      sc = fit; el.style.width = Math.round(nw * fit) + 'px';
      // a dense drawing that fits only below half its natural size (a PFD on a phone) opens at a readable size
      if (fit < 0.5 && nw * fit < 700) apply(Math.min(1, 1050 / nw));
      else apply(fit);
      zz.querySelector('.zclose').focus({ preventScroll: true });
    };
    var close = function () {
      zz.classList.remove('on', 'zoomed-in'); stage.innerHTML = ''; el = null; document.documentElement.classList.remove('zoomed');
      if (last) last.focus({ preventScroll: true });
    };
    zz.querySelector('.zclose').addEventListener('click', close);
    zz.querySelector('.zin').addEventListener('click', function () { apply(sc * 1.5); });
    zz.querySelector('.zout').addEventListener('click', function () { apply(sc / 1.5); });
    zfit.addEventListener('click', function () { apply(fit); });
    document.addEventListener('keydown', function (e) {
      if (!zz.classList.contains('on')) return;
      if (e.key === 'Escape') close();
      else if (e.key === '+' || e.key === '=') apply(sc * 1.5);
      else if (e.key === '-') apply(sc / 1.5);
      else if (e.key === '0') apply(fit);
    });
    stage.addEventListener('wheel', function (e) {
      e.preventDefault(); var r = stage.getBoundingClientRect();
      apply(sc * Math.exp(-e.deltaY * (e.ctrlKey ? 0.01 : 0.0015)), e.clientX - r.left, e.clientY - r.top);
    }, { passive: false });
    // drag to move, pinch to zoom, double-tap to zoom in or back to fit; a tap on the dark area outside closes
    var pts = {}, moved = false, pinch0 = 0, sc0 = 1, lastTap = 0;
    stage.addEventListener('pointerdown', function (e) {
      pts[e.pointerId] = { x: e.clientX, y: e.clientY }; moved = false;
      try { stage.setPointerCapture(e.pointerId); } catch (_) {}
      var ids = Object.keys(pts);
      if (ids.length === 2) { var a = pts[ids[0]], b = pts[ids[1]]; pinch0 = Math.hypot(a.x - b.x, a.y - b.y); sc0 = sc; }
    });
    stage.addEventListener('pointermove', function (e) {
      var p = pts[e.pointerId]; if (!p) return;
      var ids = Object.keys(pts), dx = e.clientX - p.x, dy = e.clientY - p.y;
      if (Math.abs(dx) + Math.abs(dy) > 3) moved = true;
      if (ids.length === 1) { stage.scrollLeft -= dx; stage.scrollTop -= dy; zz.classList.add('grabbing'); }
      p.x = e.clientX; p.y = e.clientY;
      if (ids.length === 2 && pinch0) {
        var a = pts[ids[0]], b = pts[ids[1]], r = stage.getBoundingClientRect();
        apply(sc0 * Math.hypot(a.x - b.x, a.y - b.y) / pinch0, (a.x + b.x) / 2 - r.left, (a.y + b.y) / 2 - r.top);
      }
    });
    var up = function (e) {
      var had = !!pts[e.pointerId]; delete pts[e.pointerId]; zz.classList.remove('grabbing');
      if (Object.keys(pts).length < 2) pinch0 = 0;
      if (!had || moved || e.type === 'pointercancel') return;
      if (!e.target.closest('.zimg')) { close(); return; }
      var now = Date.now(), r = stage.getBoundingClientRect();
      if (now - lastTap < 320) { apply(sc > fit * 1.05 ? fit : sc * 2.2, e.clientX - r.left, e.clientY - r.top); lastTap = 0; }
      else lastTap = now;
    };
    stage.addEventListener('pointerup', up); stage.addEventListener('pointercancel', up);
    window.addEventListener('resize', function () {
      if (!el) return; var r = stage.getBoundingClientRect(), old = fit;
      var nh = el.getBoundingClientRect().height / sc;
      fit = Math.min((r.width - 2 * PAD) / nw, (r.height - PAD - 84) / nh);
      apply(sc * fit / old);
    });
    [].forEach.call(plates, function (pl) {
      pl.setAttribute('role', 'button'); pl.setAttribute('aria-label', 'Open the figure full screen');
      pl.addEventListener('click', function () { open(pl); });
      pl.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(pl); } });
    });
  }

  // textbook design on phones: contents folded to one line until tapped
  var tc = document.querySelector('details.contents');
  if (tc && matchMedia('(max-width: 600px)').matches) tc.open = false;
  if (tc) tc.addEventListener('click', function (e) { if (e.target.tagName === 'A' && matchMedia('(max-width: 600px)').matches) tc.open = false; });

  // glossary: filter as you type, hiding empty letters
  var tq = document.getElementById('tq');
  if (tq) {
    var terms = [].slice.call(document.querySelectorAll('.index-terms .term'));
    tq.addEventListener('input', function () {
      var s = tq.value.trim().toLowerCase(), shown = 0;
      terms.forEach(function (t) { var ok = !s || t.dataset.text.indexOf(s) >= 0; t.hidden = !ok; if (ok) shown++; });
      [].forEach.call(document.querySelectorAll('.index-terms .letter'), function (sec) { sec.hidden = !sec.querySelector('.term:not([hidden])'); });
      document.getElementById('tempty').hidden = shown > 0;
    });
  }

  // offline support
  if ('serviceWorker' in navigator) {
    var swPath = (document.body.classList.contains('lesson') || document.body.classList.contains('note')) ? '../sw.js' : 'sw.js';
    navigator.serviceWorker.register(swPath).catch(function () {});
  }
})();

// ---------- Save as PDF: opens the browser's print sheet (on phones: Share/Print -> Save as PDF), using the print layout ----------
(function () {
  [].forEach.call(document.querySelectorAll('[data-print]'), function (b) {
    var last = 0;
    b.addEventListener('click', function () { var t = Date.now(); if (t - last < 1500) return; last = t; try { window.print(); } catch (e) {} });
  });
})();

// ---------- lesson alerts (Web Push; Apple's push service on iPhone): a bell in the top bar ----------
(function () {
  var bell = document.getElementById('bell'), pop = document.getElementById('bell-pop');
  if (!bell || !pop || !bell.dataset.url || !bell.dataset.key) return;
  var api = bell.dataset.url.replace(/\/$/, ''), key = bell.dataset.key;
  var ios = /iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  var standalone = window.matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
  var supported = 'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window;
  var sub = null, busy = false;
  if (!supported && !(ios && !standalone)) return;   // nothing we can offer: keep the bar clean
  bell.hidden = false;

  function b2u(s) { s = s.replace(/-/g, '+').replace(/_/g, '/'); while (s.length % 4) s += '=';
    return Uint8Array.from(atob(s), function (c) { return c.charCodeAt(0); }); }
  function post(path, body) {
    return fetch(api + path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r; });
  }
  var EPOCH = '2026-12-06';
  function state() {
    if (ios && !standalone) return 'install';
    if (Notification.permission === 'denied') return 'blocked';
    return sub ? 'on' : 'off';
  }
  function paint() {
    var st = state();
    bell.className = 'tb-btn bell ' + st;
    bell.setAttribute('aria-label', { on: 'Lesson alerts are on', off: 'Get lesson alerts', blocked: 'Lesson alerts are blocked', install: 'Lesson alerts' }[st]);
    bell.title = bell.getAttribute('aria-label');
  }
  function open(html) {
    pop.innerHTML = html; pop.hidden = false; bell.setAttribute('aria-expanded', 'true');
  }
  function close() { pop.hidden = true; bell.setAttribute('aria-expanded', 'false'); }
  document.addEventListener('click', function (e) { if (!pop.hidden && !pop.contains(e.target) && e.target !== bell && !bell.contains(e.target)) close(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });

  function menu() {
    var st = state();
    if (st === 'install') return open('<p class="bp-head">Lesson alerts</p><p>On iPhone, alerts work from the Home Screen app. Tap <b>Share</b>, then <b>Add to Home Screen</b>, and open ChE Mētis from there.</p>');
    if (st === 'blocked') return open('<p class="bp-head">Alerts are blocked</p><p>Allow notifications for this site in your browser or phone settings, then come back and tap the bell.</p>');
    if (st === 'off') return open('<p class="bp-head">Lesson alerts</p><p>Get a short alert when a new lesson is published. Nothing else, and you can turn it off here any time.</p><p class="bp-acts"><button type="button" data-a="on">Turn on</button></p>');
    open('<p class="bp-head">Lesson alerts are on</p><p>You will get an alert when a new lesson is published.</p><p class="bp-acts"><button type="button" data-a="test">Send a test</button><button type="button" data-a="off">Turn off</button></p>');
  }
  pop.addEventListener('click', function (e) {
    var t = e.target.closest('button[data-a]'); if (!t || busy) return;
    var a = t.dataset.a;
    if (a === 'on') { busy = true; t.textContent = 'Turning on…'; subscribe(); }
    if (a === 'off') { busy = true; t.textContent = 'Turning off…';
      post('/unsubscribe', { endpoint: sub.endpoint }).catch(function () {}).then(function () { return sub.unsubscribe(); })
        .then(function () { sub = null; busy = false; paint(); close(); }); }
    if (a === 'test') { t.disabled = true; t.textContent = 'Sending…';
      post('/test', { endpoint: sub.endpoint }).then(function () { t.textContent = 'Sent'; })
        .catch(function () { t.textContent = 'Try again shortly'; t.disabled = false; }); }
  });
  bell.addEventListener('click', function (e) { e.stopPropagation(); if (!pop.hidden) return close(); menu(); });

  function subscribe() {
    Notification.requestPermission().then(function (p) {
      if (p !== 'granted') { busy = false; paint(); menu(); return; }
      return navigator.serviceWorker.ready.then(function (reg) {
        return reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: b2u(key) });
      }).then(function (s) { return post('/subscribe', s.toJSON()).then(function () {
        try { localStorage.setItem('pushSync', String(Date.now())); localStorage.setItem('pushEpoch', EPOCH); } catch (_) {}
        sub = s; busy = false; paint(); menu(); }); });
    }).catch(function () { busy = false; open('<p class="bp-head">Could not turn on alerts</p><p>Please try again in a moment.</p>'); });
  }

  paint();
  if (!supported || (ios && !standalone)) return;
  navigator.serviceWorker.ready.then(function (reg) { return reg.pushManager.getSubscription(); })
    .then(function (s) {
      // Fresh start (6 Dec 2026): the server list was cleared, so a subscription made before then is dropped here
      // and the bell shows off until the reader turns alerts on again.
      var ep = null; try { ep = localStorage.getItem('pushEpoch'); } catch (_) {}
      if (s && ep !== EPOCH) { s.unsubscribe().catch(function () {}); s = null; }
      sub = s;
      // re-send the subscription at most once a day, so the server always holds the phone's current push address
      var last = 0; try { last = +localStorage.getItem('pushSync') || 0; } catch (_) {}
      if (s && Date.now() - last > 864e5) post('/subscribe', s.toJSON()).then(function () {
        try { localStorage.setItem('pushSync', String(Date.now())); } catch (_) {} }).catch(function () {});
      paint();
    }).catch(function () {});
})();

// home: today's date in the top bar
(function () {
  var ed = document.getElementById('tb-ed'); if (!ed) return;
  var d = new Date();
  var day = d.toLocaleDateString('en-GB', { weekday: 'short' });
  var date = d.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' });
  var short = d.toLocaleDateString('en-GB', { day: '2-digit', month: 'short' });
  ed.innerHTML = '<span class="long"></span><span class="short"></span>';
  ed.firstChild.textContent = day + ' ' + date;
  ed.lastChild.textContent = short;
})();

// lesson: reading progress as a pipe. The fluid follows the page with a little inertia; the flow pattern
// drifts gently at rest, surges when you scroll fast, runs backwards when you scroll up, and coasts down when you stop.
(function () {
  var pipe = document.getElementById('pipe'), fluid = document.getElementById('progress');
  if (!pipe || !fluid) return;
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var P = 18, S = 64;                                   // stripe and streak periods (px)
  var stream = document.createElement('span'); stream.className = 'stream';
  var streak = document.createElement('span'); streak.className = 'streak';
  fluid.appendChild(stream); fluid.appendChild(streak);

  var heads = [].slice.call(document.querySelectorAll('.toc a'))
    .map(function (a) { return document.getElementById(a.getAttribute('href').slice(1)); }).filter(Boolean);
  var tocLinks = [].slice.call(document.querySelectorAll('.toc a'));
  var fl = heads.map(function (h, i) {
    var s = document.createElement('span'); s.className = 'flange';
    // a bolted flange joint, as drawn on a piping sketch: two raised-face flanges, a gasket, studs with nuts both sides
    s.innerHTML = '<svg class="fj" viewBox="0 0 14 26" aria-hidden="true">'
      + '<rect class="pl" x="3" y="0.5" width="3.6" height="25" rx="0.4"/><rect class="pl" x="7.4" y="0.5" width="3.6" height="25" rx="0.4"/>'
      + '<line class="gk" x1="7" y1="1" x2="7" y2="25"/>'
      + '<line class="st" x1="0.6" y1="3.4" x2="13.4" y2="3.4"/><line class="st" x1="0.6" y1="22.6" x2="13.4" y2="22.6"/>'
      + '<rect class="nt" x="0.4" y="2" width="2.2" height="2.8"/><rect class="nt" x="11.4" y="2" width="2.2" height="2.8"/>'
      + '<rect class="nt" x="0.4" y="21.2" width="2.2" height="2.8"/><rect class="nt" x="11.4" y="21.2" width="2.2" height="2.8"/></svg>';
    var t = (tocLinks[i] ? tocLinks[i].textContent : h.textContent).replace(/\s+/g, ' ').trim();
    var no = h.querySelector && h.querySelector('.secno');
    if (no && t.indexOf('§') !== 0) t = no.textContent.trim() + ' · ' + t.replace(/^\d+\s*[·.]?\s*/, '');
    var lab = document.createElement('span'); lab.className = 'fl-tip'; lab.textContent = t; s.appendChild(lab);
    s.setAttribute('role', 'link'); s.setAttribute('tabindex', '-1'); s.setAttribute('aria-label', 'Go to ' + t);
    s.addEventListener('click', function () { h.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' }); });
    pipe.appendChild(s); return s;
  });
  ['in', 'out'].forEach(function (k) { var e = document.createElement('span'); e.className = 'pipe-end ' + k; pipe.appendChild(e); });
  var at = [], wet = [], docH = 1;
  function measure() {
    docH = Math.max(1, document.documentElement.scrollHeight - innerHeight);
    at = heads.map(function (el) { return Math.max(0, Math.min(1, (el.getBoundingClientRect().top + scrollY - 160) / docH)); });
    fl.forEach(function (s, i) { s.style.left = (at[i] * 100) + '%'; });
  }
  function target() { return Math.max(0, Math.min(1, scrollY / docH)); }
  function flanges(w) {
    fl.forEach(function (s, i) {
      var now = w >= at[i] - 0.002;
      if (now !== wet[i]) {
        s.classList.toggle('wet', now);
        if (wet[i] !== undefined) { s.classList.remove('pop', 'drain'); void s.offsetWidth; s.classList.add(now ? 'pop' : 'drain'); }
        wet[i] = now;
      }
    });
  }
  measure();
  var w = target();
  fluid.style.width = (w * 100) + '%'; flanges(w);
  if (window.ResizeObserver) new ResizeObserver(function () { measure(); flanges(w); }).observe(document.body);
  addEventListener('resize', measure);

  if (reduce) {                                         // no motion: the level simply follows the page
    addEventListener('scroll', function () { w = target(); fluid.style.width = (w * 100) + '%'; flanges(w); }, { passive: true });
    return;
  }

  var off = 0, off2 = 0, vel = 0, lastY = scrollY, lastT = 0, running = false, still = 0;
  function frame(now) {
    var dt = lastT ? Math.min(0.05, (now - lastT) / 1000) : 0.016; lastT = now;
    var y = scrollY, v = Math.max(-4000, Math.min(4000, (y - lastY) / dt)); lastY = y;   // px/s, + = reading forward
    // quick to pick up speed, slow to let it go, so a flick surges and then coasts down
    vel += (v - vel) * (1 - Math.exp(-dt / (Math.abs(v) > Math.abs(vel) ? 0.05 : 0.32)));
    // Fine stripes stay below ~6 px per 60 Hz frame (a third of their 18 px period), or they would strobe and
    // seem to stand still or run backwards; the long streaks (64 px) carry the sense of a fast surge instead.
    var drift = 22 * Math.exp(-Math.abs(vel) / 60);
    var vs = 290 * Math.tanh(vel / 650) + drift;        // stripes, px/s
    var vk = 1150 * Math.tanh(vel / 1200) + drift;      // streaks, px/s
    off = (off + vs * dt) % P; off2 = (off2 + vk * dt) % S;
    stream.style.transform = 'translate3d(' + (off - P).toFixed(2) + 'px,0,0)';
    streak.style.transform = 'translate3d(' + (off2 - S).toFixed(2) + 'px,0,0)';
    var a = Math.abs(vel), mag = Math.min(1, a / 2200);
    var sk = Math.max(0, Math.min(1, (a - 300) / 1500)); sk = sk * sk * (3 - 2 * sk);   // smoothstep
    streak.style.opacity = sk.toFixed(3);
    stream.style.opacity = (1 - 0.55 * sk).toFixed(3);
    pipe.style.setProperty('--mag', mag.toFixed(3));
    var surge = vel;
    fluid.classList.toggle('back', surge < -60);
    // the level follows the page like a damped float: no jumps, no overshoot
    var t = target(); w += (t - w) * (1 - Math.exp(-dt / 0.11));
    fluid.style.width = (w * 100).toFixed(3) + '%'; flanges(w);
    // once everything has settled, hand the gentle drift to CSS and stop the loop (saves battery)
    still = (Math.abs(vel) < 15 && Math.abs(t - w) < 0.0004) ? (still || now) : 0;
    if (still && now - still > 400) { sleep(); return; }
    requestAnimationFrame(frame);
  }
  function sleep() {
    running = false; vel = 0;
    stream.style.setProperty('--p0', (off - P).toFixed(2) + 'px');
    streak.style.opacity = 0; stream.style.opacity = 1; pipe.style.setProperty('--mag', 0); fluid.classList.remove('back');
    stream.classList.add('drift');
  }
  function wake() {
    if (running) return;
    if (stream.classList.contains('drift')) {           // carry on from where the CSS drift has got to: no jump
      var m = new DOMMatrix(getComputedStyle(stream).transform);
      off = (m.m41 + P) % P;
      stream.classList.remove('drift');
      stream.style.transform = 'translate3d(' + (off - P).toFixed(2) + 'px,0,0)';
    }
    running = true; lastT = performance.now() - 16;
    requestAnimationFrame(frame);
  }
  addEventListener('scroll', wake, { passive: true });
  addEventListener('resize', wake);
  document.addEventListener('visibilitychange', function () { if (!document.hidden) { lastY = scrollY; wake(); } });
  wake();
})();
