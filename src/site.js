// Space Works website behaviour. Motion comes from the design system (design/motion): scroll-reveal.js (SwScroll),
// theme-reveal.js (SwThemeReveal) and box-open.css for the logo hover and loader. Every block is guarded so the page
// works without JavaScript and under prefers-reduced-motion.
(function () {
  var doc = document;
  var hasWindow = typeof window !== 'undefined';
  var reduced = function () { return hasWindow && window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches; };

  // Menus close on link click and on Escape.
  Array.prototype.slice.call(doc.querySelectorAll('.mobile-menu, .theme-menu')).forEach(function (menu) {
    menu.addEventListener('click', function (event) { if (event.target.closest('a')) menu.open = false; });
    menu.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && menu.open) { menu.open = false; menu.querySelector('summary').focus(); }
    });
  });

  // Theme: Light or Dark, Light by default, with the 720 ms theme reveal growing from the toggle (design/motion/theme-reveal).
  var toggle = doc.querySelector('[data-theme-toggle]');
  if (toggle && hasWindow && window.SwThemeReveal) {
    var label = function () {
      var dark = doc.documentElement.classList.contains('dark');
      toggle.setAttribute('aria-label', dark ? 'Switch to light theme' : 'Switch to dark theme');
      toggle.setAttribute('aria-pressed', String(dark));
    };
    label();
    toggle.addEventListener('click', function () {
      var next = doc.documentElement.classList.contains('dark') ? 'light' : 'dark';
      Promise.resolve(window.SwThemeReveal.switchTheme(next, toggle)).then(label, label);
      setTimeout(label, 0);
    });
    window.addEventListener('storage', function (event) {
      if (event.key === 'makerspace.theme' && (event.newValue === 'dark' || event.newValue === 'light')) {
        window.SwThemeReveal.applyTheme(event.newValue); label();
      }
    });
  }

  // The Space Works mark folds shut and opens back on hover and keyboard focus (design/motion/box-open, 2200 ms).
  var boxMarkup = null;
  function withBox(callback) {
    if (!doc.querySelector('link[href^="/assets/box-open.css"]')) {
      var link = doc.createElement('link'); link.rel = 'stylesheet'; link.href = '/assets/box-open.css'; doc.head.appendChild(link);
    }
    if (boxMarkup !== null) { callback(boxMarkup); return; }
    fetch('/assets/box-open.html').then(function (r) { return r.text(); }).then(function (html) { boxMarkup = html; callback(html); }).catch(function () {});
  }
  function ground(el) {
    for (var node = el; node && node.nodeType === 1; node = node.parentElement) {
      var bg = getComputedStyle(node).backgroundColor;
      if (bg && bg !== 'transparent' && !/rgba\(.*,\s*0\)$/.test(bg)) return bg;
    }
    return doc.documentElement.classList.contains('dark') ? '#000000' : '#FFF4E8';
  }
  Array.prototype.slice.call(doc.querySelectorAll('[data-logo]')).forEach(function (logo) {
    var host = logo.closest('a, button') || logo, box = logo.querySelector('.sw-logo-box'), running = false;
    if (!box) return;
    function start() {
      if (running || reduced()) return;
      running = true;
      withBox(function (html) {
        var dark = doc.documentElement.classList.contains('dark');
        box.innerHTML = '<span class="sw-box hov ' + (dark ? 'g-dark' : 'g-light') + '">' + html + '</span>';
        box.firstChild.style.setProperty('--sw-ground', ground(host));
        logo.setAttribute('data-logo-playing', '');
        var done = function () { running = false; logo.removeAttribute('data-logo-playing'); box.innerHTML = ''; };
        var timer = setTimeout(done, 2450);
        box.firstChild.addEventListener('animationend', function (event) {
          if (event.animationName === 'sw-boxh-w' || event.animationName === 'sw-box412h-w') { clearTimeout(timer); done(); }
        });
      });
    }
    host.addEventListener('pointerenter', function (event) { if (event.pointerType !== 'touch') start(); });
    host.addEventListener('focusin', function (event) { try { if (event.target.matches(':focus-visible')) start(); } catch (_) {} });
  });

  // The hero box replays its opening on hover and keyboard focus, like every Space Works mark.
  Array.prototype.slice.call(doc.querySelectorAll('[data-splash]')).forEach(function (splash) {
    var art = splash.querySelector('.sw-box'), busy = false;
    if (!art) return;
    function play() {
      if (busy || reduced()) return;
      busy = true;
      art.classList.remove('once', 'hov');
      void art.offsetWidth;
      art.classList.add('hov');
      var finish = function () { busy = false; };
      setTimeout(finish, 2450);
    }
    splash.addEventListener('pointerenter', function (event) { if (event.pointerType !== 'touch') play(); });
    splash.addEventListener('focusin', play);
  });

  // Cold-start splash hand-over (design/docs/motion.md, lib/splash.ts): after the box opens (1700 ms from first paint) it
  // flies to the header logo (520 ms, cubic-bezier(0.22,1,0.36,1)), then the splash fades (200 ms; 150 ms and no flight
  // under reduced motion), so the first paint hands over without a jump.
  var splashScreen = doc.querySelector('[data-splash-screen]');
  if (splashScreen && !doc.documentElement.classList.contains('sw-splash')) splashScreen = null;
  if (splashScreen && hasWindow) {
    var finishSplash = function () { doc.documentElement.classList.remove('sw-splash'); splashScreen.remove(); };
    var fadeSplash = function (ms) {
      if (!splashScreen.animate) { finishSplash(); return; }
      splashScreen.animate([{ opacity: 1 }, { opacity: 0 }], { duration: ms, easing: 'linear', fill: 'forwards' }).finished.then(finishSplash, finishSplash);
    };
    if (reduced() || !splashScreen.animate) fadeSplash(150);
    else setTimeout(function () {
      var art = splashScreen.querySelector('.sw-box'), target = doc.querySelector('[data-sw-logo-target] .sw-logo-box');
      var from = art.getBoundingClientRect(), to = target ? target.getBoundingClientRect() : null;
      if (!to || !to.width) { fadeSplash(200); return; }
      art.animate([{ transform: 'none' }, { transform: 'translate(' + (to.left - from.left) + 'px,' + (to.top - from.top) + 'px) scale(' + (to.width / from.width) + ',' + (to.height / from.height) + ')' }],
        { duration: 520, easing: 'cubic-bezier(0.22,1,0.36,1)', fill: 'forwards' }).finished.then(function () { fadeSplash(200); }, finishSplash);
    }, Math.max(0, 1700 - performance.now()));
  }

  // Microsoft Clarity (heatmaps and session recordings), loaded on every page when a project id is set (design DS-12).
  var clarityMeta = doc.querySelector && doc.querySelector('meta[name="sw-clarity"]');
  if (clarityMeta && hasWindow && !window.clarity) {
    window.clarity = function () { (window.clarity.q = window.clarity.q || []).push(arguments); };
    var clarityTag = doc.createElement('script');
    clarityTag.async = true; clarityTag.src = 'https://www.clarity.ms/tag/' + clarityMeta.getAttribute('content');
    doc.head.appendChild(clarityTag);
  }

  // The box loader, only on the way to the landing page: if the home page takes longer than a moment to arrive.
  var loader = doc.querySelector('[data-page-loader]');
  if (loader && hasWindow) {
    var pending;
    doc.addEventListener('click', function (event) {
      var link = event.target.closest && event.target.closest('a[href]');
      if (!link || event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      if (link.target && link.target !== '_self' || link.hasAttribute('download')) return;
      var url = new URL(link.href, location.href);
      if (url.origin !== location.origin || url.pathname !== '/' || location.pathname === '/') return;
      clearTimeout(pending);
      pending = setTimeout(function () {
        withBox(function (html) { loader.querySelector('.sw-box').innerHTML = html; loader.hidden = false; });
      }, 450);
    });
    window.addEventListener('pageshow', function () { clearTimeout(pending); loader.hidden = true; });
  }

  // Loader demo on the design-system page.
  var demo = doc.querySelector('[data-box-demo]');
  if (demo) withBox(function (html) { demo.innerHTML = html; });

  // The preview upgrades before the scroll story measures the height of its stacked panels.
  var seq = doc.querySelector('[data-hero-seq]');
  var sceneEl = seq && seq.querySelector('[data-seq="scene"]'), copyEl = seq && seq.querySelector('[data-seq="copy"]');
  var previewWide = hasWindow && window.matchMedia && window.matchMedia('(min-width: 720px)');
  var preview = doc.querySelector('[data-preview]');
  var refreshPreview = preview && initPreview(preview);

  function initPreview(preview) {
    var row = preview.querySelector('[data-pv-tabs]');
    if (!row) return;
    var tabs = Array.prototype.slice.call(row.querySelectorAll('[data-pv]'));
    var panels = tabs.map(function (tab) {
      var id = tab.getAttribute('data-pv');
      return id && preview.querySelector('[data-pv-panel="' + id + '"]');
    });
    if (!tabs.length || panels.some(function (panel) { return !panel; })) return;
    var title = preview.querySelector('[data-pv-title]'), indicator = row.querySelector('.sw-indicator');
    var figure = seq && seq.querySelector('[data-seq="figure"]'), reveal = seq && seq.querySelector('[data-seq="reveal"]');
    var focusable = 'a[href], button:not([disabled]), [tabindex="0"]';
    var active = -1, viaKeys = false, inPreview = false, handingOff = false, arriveTimer = 0;
    if (indicator) indicator.addEventListener('transitionend', function (event) { if (event.propertyName === 'transform') arrive(); });

    function vertical() { return previewWide && previewWide.matches; }
    function pinned() {
      return hasWindow && seq && sceneEl && seq.hasAttribute('data-animated') && typeof window.__swPaint === 'function';
    }
    function toProgress(progress) {
      var header = parseFloat(window.getComputedStyle(seq).getPropertyValue('--sw-hub-header-h')) || 0;
      var top = seq.getBoundingClientRect().top + window.scrollY;
      window.scrollTo(0, top - header + progress * (seq.offsetHeight - sceneEl.offsetHeight));
      window.__swPaint(); // Update inert before moving focus to the destination.
    }
    function placeIndicator(animate) {
      if (!indicator) return;
      var tab = tabs[active], x = tab.offsetLeft, y = tab.offsetTop, w = tab.offsetWidth, h = tab.offsetHeight;
      indicator.style.transition = animate && !reduced() ? '' : 'none';
      indicator.style.transform = 'translate(' + x + 'px, ' + y + 'px)';
      indicator.style.width = w + 'px'; indicator.style.height = h + 'px';
      indicator.style.opacity = '1';
      // The selected label turns light only once the dark box is under it, so it never sits light on the light row.
      clearTimeout(arriveTimer);
      if (animate && !reduced()) { row.removeAttribute('data-arrived'); arriveTimer = setTimeout(arrive, 260); }
      else arrive();
    }
    function arrive() { clearTimeout(arriveTimer); row.setAttribute('data-arrived', ''); }
    function scrollRow() {
      if (vertical()) return;
      var tab = tabs[active], left = tab.offsetLeft, right = left + tab.offsetWidth;
      if (left < row.scrollLeft) row.scrollLeft = left;
      else if (right > row.scrollLeft + row.clientWidth) row.scrollLeft = right - row.clientWidth;
    }
    function select(index) {
      active = index;
      tabs.forEach(function (tab, i) {
        var on = i === index, panel = panels[i];
        tab.setAttribute('aria-selected', String(on)); tab.tabIndex = on ? 0 : -1;
        tab.classList.toggle('active', on);
        if (!on) panel.removeAttribute('tabindex');
        else panel.tabIndex = 0;
        panel.hidden = !on;
      });
      if (title) title.textContent = tabs[index].textContent;
    }
    function activate(index) {
      inPreview = true;
      if (index !== active) {
        select(index);
        placeIndicator(true);
        var panel = panels[index];
        panel.classList.remove('sw-route-enter');
        if (!reduced()) {
          panel.setAttribute('data-sw-enter', 'lateral');
          void panel.offsetWidth;
          panel.classList.add('sw-route-enter');
        }
      }
      tabs[index].focus({ preventScroll: true });
      scrollRow();
    }

    row.removeAttribute('aria-hidden');
    row.inert = false; row.removeAttribute('inert');
    row.setAttribute('role', 'tablist');
    var tabLabel = row.getAttribute('data-label');
    if (tabLabel !== null) row.setAttribute('aria-label', tabLabel);
    tabs.forEach(function (tab, i) {
      var id = tab.getAttribute('data-pv'), panel = panels[i];
      tab.id = 'pv-tab-' + id;
      tab.setAttribute('role', 'tab');
      tab.setAttribute('aria-controls', 'pv-' + id);
      panel.setAttribute('role', 'tabpanel');
      panel.setAttribute('aria-labelledby', tab.id);
      tab.addEventListener('click', function () { activate(i); });
      tab.addEventListener('keydown', function (event) {
        var next, isVertical = vertical();
        if (event.key === 'Home') next = 0;
        else if (event.key === 'End') next = tabs.length - 1;
        else if (event.key === (isVertical ? 'ArrowDown' : 'ArrowRight')) next = (i + 1) % tabs.length;
        else if (event.key === (isVertical ? 'ArrowUp' : 'ArrowLeft')) next = (i + tabs.length - 1) % tabs.length;
        else return;
        event.preventDefault();
        if (pinned()) toProgress(0.48);
        activate(next);
      });
    });
    preview.setAttribute('data-live', '');
    select(0);

    doc.addEventListener('pointerdown', function (event) {
      viaKeys = false;
      if (!preview.contains(event.target)) inPreview = false;
    });
    doc.addEventListener('focusin', function (event) {
      inPreview = preview.contains(event.target);
      if (inPreview && viaKeys && !handingOff && !preview.contains(event.relatedTarget) && pinned()) toProgress(0.48);
    });
    doc.addEventListener('keydown', function (event) {
      if (event.key !== 'Tab') return;
      viaKeys = true;
      if (!pinned()) return;
      var focused = doc.activeElement, target, progress;
      var lost = (!focused || focused === doc.body) && inPreview && figure && figure.inert === true;
      var firstReveal = reveal && reveal.querySelector(focusable);
      if (event.shiftKey && (lost || focused === tabs[active])) {
        var copyStops = copyEl && copyEl.querySelectorAll(focusable);
        target = copyStops && copyStops[copyStops.length - 1]; progress = 0;
      } else if (!event.shiftKey && (lost || focused === panels[active])) {
        target = firstReveal; progress = 1;
      } else if (event.shiftKey && firstReveal && focused === firstReveal) {
        target = panels[active]; progress = 0.48;
      }
      if (!target) return;
      event.preventDefault();
      toProgress(progress);
      handingOff = true;
      target.focus({ preventScroll: true });
      handingOff = false;
    });

    return function () {
      row.setAttribute('aria-orientation', vertical() ? 'vertical' : 'horizontal');
      placeIndicator(false);
      scrollRow();
    };
  }

  // Keep the stacked hero if the preview would cover the copy at the start or clip at peak zoom.
  var frameEl = seq && seq.querySelector('[data-seq="frame"]'), place;
  if (hasWindow && window.SwScroll && sceneEl && copyEl && frameEl) {
    var story = null, scale = 1.18;
    var fits = function () {
      var h = sceneEl.offsetHeight;
      return h > 0 && 0.12 * h + copyEl.offsetHeight + 24 <= 0.92 * h &&
        0.30 * h + frameEl.offsetHeight * (1 + scale) / 2 + 24 <= h;
    };
    // The preview rises as the copy fades and settles by 0.42, before the zoom at 0.55.
    window.SwScroll.RANGES.rise = [0.12, 0.42];
    place = function () {
      if (!story) story = window.SwScroll.initSequence(seq, { scale: scale });
      if (story && seq.hasAttribute('data-animated') && !fits()) { story.destroy(); story = null; }
    };
  }
  if (place || refreshPreview) {
    var refreshHero = function () {
      if (place) place();
      if (refreshPreview) refreshPreview();
    };
    refreshHero();
    if (hasWindow) {
      var settle = 0;
      window.addEventListener('resize', function () { clearTimeout(settle); settle = setTimeout(refreshHero, 150); });
    }
    if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(refreshHero);
    if (previewWide && previewWide.addEventListener) previewWide.addEventListener('change', refreshHero);
    // SwScroll re-pins on its own when reduced motion is switched off, so check the fit again after it has measured.
    var motionPref = hasWindow && window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)');
    if (motionPref && motionPref.addEventListener) motionPref.addEventListener('change', function () { setTimeout(refreshHero, 0); });
  }
  if (hasWindow && window.SwScroll) window.SwScroll.initReveal(doc.body);

  // Handover story: the step nearest the middle of the screen is current, and the record shows rows up to it.
  var scrolly = doc.querySelector('[data-scrolly]');
  if (scrolly && hasWindow && typeof IntersectionObserver === 'function' && !reduced() &&
      window.matchMedia('(min-width: 1024px) and (min-height: 640px)').matches) {
    var ledger = scrolly.querySelector('[data-ledger]');
    var stepEls = Array.prototype.slice.call(scrolly.querySelectorAll('[data-step]'));
    var setStep = function (n) {
      stepEls.forEach(function (el) { if (+el.getAttribute('data-step') === n) el.setAttribute('aria-current', 'step'); else el.removeAttribute('aria-current'); });
      if (ledger) ledger.setAttribute('data-at', String(n));
    };
    scrolly.setAttribute('data-live', '');
    setStep(1);
    var watch = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) { if (entry.isIntersecting) setStep(+entry.target.getAttribute('data-step')); });
    }, { rootMargin: '-45% 0px -45% 0px' });
    stepEls.forEach(function (el) { watch.observe(el); });
  }

  // Areas explorer: tabs with arrow keys, Home and End; the panel wipes in on change (page-enter sw-hub-area-panel).
  var explorer = doc.querySelector('[data-explorer]');
  if (explorer) {
    var tabs = Array.prototype.slice.call(explorer.querySelectorAll('[role="tab"]'));
    var select = function (tab, focus) {
      tabs.forEach(function (t) {
        var on = t === tab, panel = doc.getElementById(t.getAttribute('aria-controls'));
        t.setAttribute('aria-selected', String(on)); t.tabIndex = on ? 0 : -1;
        if (panel) panel.hidden = !on;
      });
      if (focus) tab.focus();
    };
    explorer.setAttribute('data-live', '');
    select(tabs[0], false);
    tabs.forEach(function (tab, i) {
      tab.addEventListener('click', function () { select(tab, false); });
      tab.addEventListener('keydown', function (event) {
        var next = { ArrowRight: i + 1, ArrowDown: i + 1, ArrowLeft: i - 1, ArrowUp: i - 1, Home: 0, End: tabs.length - 1 }[event.key];
        if (next === undefined) return;
        event.preventDefault();
        select(tabs[(next + tabs.length) % tabs.length], true);
      });
    });
  }

  // Landing page (sitegen/pages_landing.py): decorative, once each, never under reduced motion.
  var stage = doc.querySelector('[data-lp-stage]');
  if (stage && hasWindow && !reduced() && window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
    var queued = false;
    stage.closest('section').addEventListener('pointermove', function (event) {
      if (queued) return;
      queued = true;
      requestAnimationFrame(function () {
        queued = false;
        stage.style.setProperty('--px', (event.clientX / window.innerWidth * 2 - 1).toFixed(3));
        stage.style.setProperty('--py', (event.clientY / window.innerHeight * 2 - 1).toFixed(3));
      });
    });
  }

  var canPlay = hasWindow && typeof IntersectionObserver === 'function' && !reduced() && !!Element.prototype.animate;
  function onceVisible(el, threshold, callback) {
    var io = new IntersectionObserver(function (entries) {
      if (entries.some(function (entry) { return entry.isIntersecting; })) { io.disconnect(); callback(); }
    }, { threshold: threshold });
    io.observe(el);
  }

  // The drill's journey: it hops from slot to slot, and each step lights up as it lands.
  var route = doc.querySelector('[data-lp-route]');
  if (route && canPlay) {
    var drill = route.querySelector('[data-lp-drill]'), replay = doc.querySelector('[data-lp-replay]');
    var stops = Array.prototype.slice.call(route.querySelectorAll('[data-lp-step]'));
    var slots = Array.prototype.slice.call(route.querySelectorAll('[data-lp-slot]'));
    var travelling = false;
    var lit = function (n) {
      stops.forEach(function (el, i) { el.toggleAttribute('data-on', i <= n); el.toggleAttribute('data-next', i < n); });
    };
    var travel = function () {
      if (travelling) return;
      travelling = true;
      replay.setAttribute('aria-disabled', 'true');
      var end = slots[3].getBoundingClientRect();
      var at = slots.map(function (slot) { var r = slot.getBoundingClientRect(); return [r.left - end.left, r.top - end.top]; });
      var move = function (p, scale) { return 'translate3d(' + p[0] + 'px,' + p[1] + 'px,0) scale(' + scale + ')'; };
      var hop = function (i) {
        if (i > 3) {
          drill.style.transform = '';
          route.removeAttribute('data-at');
          replay.removeAttribute('aria-disabled');
          travelling = false;
          return;
        }
        setTimeout(function () {
          var from = at[i - 1], to = at[i];
          var mid = [(from[0] + to[0]) / 2, (from[1] + to[1]) / 2 - 48];
          lit(i);
          drill.style.transform = move(to, 1);
          drill.animate([{ transform: move(from, 1) }, { transform: move(mid, 1.15) }, { transform: move(to, 1) }],
            { duration: 620, easing: 'cubic-bezier(0.4,0,0.2,1)' }).finished.then(function () { hop(i + 1); }, function () { hop(4); });
        }, 700);
      };
      route.setAttribute('data-at', '');
      lit(0);
      drill.style.transform = move(at[0], 1);
      hop(1);
    };
    onceVisible(route, 0.25, travel);
    replay.hidden = false;
    replay.addEventListener('click', travel);
  }

  // Closing scene: the tiles drop back into the box, then it folds shut and stays shut. The hover cycle
  // (box-open.css .hov) is shut 600 ms in, so it is held there.
  var packing = doc.querySelector('[data-lp-packing]');
  if (packing && canPlay) onceVisible(packing, 0.6, function () {
    var pieces = Array.prototype.slice.call(packing.querySelectorAll('.lp-tile')).reverse();
    Promise.all(pieces.map(function (tile, i) {
      var css = getComputedStyle(tile), x = -parseFloat(css.getPropertyValue('--x')), y = -parseFloat(css.getPropertyValue('--y'));
      return tile.animate([{ transform: 'none', opacity: 1 }, { opacity: 1, offset: 0.7 }, { transform: 'translate3d(' + x + 'px,' + y + 'px,0) scale(0.2)', opacity: 0 }],
        { duration: 620, delay: 700 + i * 110, easing: 'cubic-bezier(0.4,0,0.6,1)', fill: 'forwards' }).finished;
    })).then(function () {
      var lid = packing.querySelector('.sw-box');
      lid.classList.add('hov');
      setTimeout(function () {
        lid.getAnimations({ subtree: true }).forEach(function (a) { a.pause(); a.currentTime = 600; });
      }, 590);
    }, function () {});
  });

  // Copy buttons.
  doc.querySelectorAll('[data-copy-text]').forEach(function (button) {
    var labelNode = (button.querySelector && button.querySelector('span')) || button;
    var label = labelNode.textContent, reset;
    button.setAttribute('aria-live', 'polite');
    button.addEventListener('click', async function () {
      var text = button.getAttribute('data-copy-text');
      if (!text || button.disabled) return;
      clearTimeout(reset);
      button.disabled = true;
      try {
        await navigator.clipboard.writeText(text);
        labelNode.textContent = 'Copied';
        button.classList.add('done');
      } catch (error) {
        labelNode.textContent = 'Select and copy below';
        button.classList.remove('done');
      } finally {
        button.disabled = false;
        reset = setTimeout(function () { labelNode.textContent = label; button.classList.remove('done'); }, 2000);
      }
    });
  });

  // Ticking areas reprints the installer's own summary lines, edition included.
  // Edition rule (scripts/setup-area-questions.sh): events or bookings as the only primary area.
  var boxes = Array.prototype.slice.call(doc.querySelectorAll('[data-area]'));
  var presets = Array.prototype.slice.call(doc.querySelectorAll('[data-preset]'));
  var summary = doc.querySelector('[data-summary]');
  var PRIMARY = ['inventory', 'machines', 'events', 'bookings'];
  var ORDER = ['inventory', 'machines', 'events', 'bookings', 'membership', 'payments', 'reports', 'chat'];
  var byKey = {};
  boxes.forEach(function (box) { byKey[box.getAttribute('data-area')] = box; });
  function render() {
    var picked = ORDER.filter(function (key) { return byKey[key] && byKey[key].checked; });
    var primary = picked.filter(function (key) { return PRIMARY.indexOf(key) !== -1; });
    var edition = primary.length === 1 && (primary[0] === 'events' || primary[0] === 'bookings') ? primary[0] : 'makerspace';
    if (summary) summary.textContent = '  Areas: ' + (picked.join(',') || 'none') + '; edition: ' + edition;
    presets.forEach(function (button) {
      var wanted = button.getAttribute('data-preset').split(',').sort().join(',');
      button.setAttribute('aria-pressed', String(wanted === picked.slice().sort().join(',')));
    });
  }
  boxes.forEach(function (box) { box.addEventListener('change', render); });
  presets.forEach(function (button) {
    button.addEventListener('click', function () {
      var wanted = button.getAttribute('data-preset').split(',');
      boxes.forEach(function (box) { box.checked = wanted.indexOf(box.getAttribute('data-area')) !== -1; });
      render();
    });
  });
  if (boxes.length) render();

  var terminalForm = doc.querySelector('[data-terminal-form]');
  if (terminalForm) {
    var commandInput = doc.querySelector('#terminal-command');
    var response = doc.querySelector('[data-terminal-response]');
    terminalForm.hidden = false;
    terminalForm.addEventListener('submit', function (event) {
      event.preventDefault();
      var command = commandInput.value.trim().toLowerCase();
      if (!command) return;
      response.textContent = command === 'tinkerhub' ? 'six sebin' : 'Command not found.';
    });
  }
})();
