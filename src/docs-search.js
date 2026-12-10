// Client-side search over /docs/search-index.json, built at deploy time from every docs page.
(function () {
  var input = document.querySelector('[data-docs-input]');
  var list = document.querySelector('[data-docs-results]');
  if (!input || !list) return;
  var index = null, timer, shown = '';
  function load() {
    if (index) return Promise.resolve(index);
    list.innerHTML = '<li class="empty" role="status"><span class="sw-box loop" aria-hidden="true" data-search-spinner></span> Loading the guides</li>';
    fetch('/assets/box-open.html').then(function (r) { return r.text(); }).then(function (html) {
      var spin = list.querySelector('[data-search-spinner]'); if (spin) spin.innerHTML = html;
    }).catch(function () {});
    return fetch('/docs/search-index.json').then(function (r) { return r.json(); }).then(function (data) { index = data; return data; });
  }
  function escape(text) { var d = document.createElement('div'); d.textContent = text; return d.innerHTML; }
  function search(query) {
    var words = query.toLowerCase().split(/\s+/).filter(Boolean);
    if (!words.length) { list.innerHTML = ''; return; }
    load().then(function (rows) {
      var hits = rows.map(function (r) {
        var hay = (r.t + ' ' + r.s + ' ' + r.p).toLowerCase(), body = r.d.toLowerCase(), score = 0;
        for (var i = 0; i < words.length; i++) {
          if (hay.indexOf(words[i]) !== -1) score += 3; else if (body.indexOf(words[i]) !== -1) score += 1; else return null;
        }
        return { r: r, score: score };
      }).filter(Boolean).sort(function (a, b) { return b.score - a.score; }).slice(0, 12);
      shown = query;
      list.innerHTML = hits.length ? hits.map(function (h) {
        return '<li><a href="' + h.r.u + '"><strong>' + escape(h.r.t) + '</strong><small>' + escape(h.r.p + ' · ' + h.r.s) + '</small><span>' + escape(h.r.d) + '</span></a></li>';
      }).join('') : '<li class="empty">No guides match “' + escape(query) + '”. Try fewer words.</li>';
    });
  }
  input.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(function () { search(input.value); }, 120); });
  // Enter opens the first result once results are shown; otherwise it searches.
  input.closest('form').addEventListener('submit', function (event) {
    event.preventDefault();
    clearTimeout(timer);
    var first = list.querySelector('a');
    if (first && input.value.trim() && shown === input.value) window.location.href = first.getAttribute('href'); else search(input.value);
  });
  // Arrow keys move between the input and the result links; Escape goes back to the input.
  function links() { return Array.prototype.slice.call(list.querySelectorAll('a')); }
  input.addEventListener('keydown', function (event) {
    if (event.key === 'ArrowDown' && links().length) { event.preventDefault(); links()[0].focus(); }
  });
  list.addEventListener('keydown', function (event) {
    var all = links(), i = all.indexOf(document.activeElement);
    if (i === -1) return;
    if (event.key === 'ArrowDown' && i < all.length - 1) { event.preventDefault(); all[i + 1].focus(); }
    else if (event.key === 'ArrowUp') { event.preventDefault(); (i ? all[i - 1] : input).focus(); }
    else if (event.key === 'Escape') { input.focus(); }
  });
})();
