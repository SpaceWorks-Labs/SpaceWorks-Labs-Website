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
    if (!doc.querySelector('link[href="/assets/box-open.css"]')) {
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

  // One loader everywhere: when a page takes longer than a moment to arrive, the box opens with a status label.
  var loader = doc.querySelector('[data-page-loader]');
  if (loader && hasWindow) {
    var pending;
    doc.addEventListener('click', function (event) {
      var link = event.target.closest && event.target.closest('a[href]');
      if (!link || event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      if (link.target && link.target !== '_self' || link.hasAttribute('download')) return;
      var url = new URL(link.href, location.href);
      if (url.origin !== location.origin || (url.pathname === location.pathname && url.hash)) return;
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

  // Scroll story and reveal-on-scroll, once.
  if (hasWindow && window.SwScroll) {
    var seq = doc.querySelector('[data-hero-seq]');
    if (seq) window.SwScroll.initSequence(seq, { scale: 1.18 });
    window.SwScroll.initReveal(doc.body);
  }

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
