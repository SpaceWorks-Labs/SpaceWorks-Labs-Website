const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

const siteScript = fs.readFileSync(__dirname + '/src/site.js', 'utf8');
const clicks = {}, menuEvents = {};
let focused = false, copyText, timer, writes = 0;
const button = {
  textContent: 'Copy command', disabled: false,
  setAttribute() {}, getAttribute: () => 'curl example | bash',
  classList: { add() {}, remove() {} },
  addEventListener: (name, callback) => { clicks[name] = callback; }
};
const menu = {
  open: true,
  addEventListener: (name, callback) => { menuEvents[name] = callback; },
  querySelector: () => ({ focus() { focused = true; } })
};
const clipboard = { async writeText(text) { writes++; copyText = text; } };
vm.runInNewContext(siteScript, {
  document: {
    querySelector: () => null,
    querySelectorAll: selector => selector === '[data-copy-text]' ? [button] : selector === '.mobile-menu, .theme-menu' ? [menu] : []
  },
  navigator: { clipboard },
  setTimeout(callback) { timer = callback; return 1; }, clearTimeout() {}
});

function testHeroPreview() {
  function element(initialAttributes = {}, initialClasses = []) {
    const attributes = new Map(Object.entries(initialAttributes));
    const classes = new Set(initialClasses);
    const events = {};
    return {
      events,
      getAttribute(name) { return attributes.get(name) ?? null; },
      setAttribute(name, value) { attributes.set(name, String(value)); },
      removeAttribute(name) { attributes.delete(name); },
      get tabIndex() { return Number(this.getAttribute('tabindex') ?? -1); },
      set tabIndex(value) { this.setAttribute('tabindex', value); },
      classList: {
        add(name) { classes.add(name); },
        remove(name) { classes.delete(name); },
        contains(name) { return classes.has(name); },
        toggle(name, on) { if (on) classes.add(name); else classes.delete(name); }
      },
      addEventListener(name, callback) { events[name] = callback; }
    };
  }

  const ids = ['inventory', 'requests', 'machines', 'events', 'bookings', 'shop'];
  const labels = ['Inventory', 'Requests', 'Machines', 'Events', 'Bookings', 'Shop'];
  let focusedTab;
  const tabs = ids.map((id, i) => Object.assign(element({ 'data-pv': id, tabindex: '-1' }, i === 0 ? ['active'] : []), {
    textContent: labels[i],
    offsetLeft: 0, offsetTop: i * 44, offsetWidth: 112, offsetHeight: 44,
    focus() { focusedTab = this; }
  }));
  const panels = ids.map((id, i) => Object.assign(element({ 'data-pv-panel': id }), {
    id: `pv-${id}`, hidden: i !== 0, offsetWidth: 320
  }));
  const title = { textContent: 'Inventory' };
  const indicator = { style: {}, addEventListener() {} };
  const tablist = element({ 'aria-hidden': 'true', 'data-label': 'Preview areas' });
  tablist.querySelector = selector => selector === '.sw-indicator' ? indicator : null;
  tablist.querySelectorAll = selector => selector === '[data-pv]' ? tabs : [];
  const previewChildren = new Map([
    ['[data-pv-tabs]', tablist], ['[data-pv-title]', title],
    ...panels.map(panel => [`[data-pv-panel="${panel.getAttribute('data-pv-panel')}"]`, panel])
  ]);
  const preview = element({ 'data-preview': '' });
  preview.querySelector = selector => previewChildren.get(selector) ?? null;

  vm.runInNewContext(siteScript, {
    setTimeout: () => 0, clearTimeout() {},
    document: {
      querySelector: selector => selector === '[data-preview]' ? preview : null,
      querySelectorAll: () => [],
      addEventListener() {}
    },
    window: {
      matchMedia: query => ({ matches: query === '(min-width: 720px)' }),
      addEventListener() {}
    }
  });

  assert.equal(preview.getAttribute('data-live'), '');
  assert.equal(tablist.getAttribute('aria-hidden'), null);
  assert.equal(tablist.getAttribute('role'), 'tablist');
  assert.equal(tablist.getAttribute('aria-label'), tablist.getAttribute('data-label'));
  assert.equal(tablist.getAttribute('aria-orientation'), 'vertical');
  ids.forEach((id, i) => {
    assert.equal(tabs[i].getAttribute('role'), 'tab', `${id} tab role`);
    assert.equal(tabs[i].id, `pv-tab-${id}`);
    assert.equal(tabs[i].getAttribute('aria-controls'), panels[i].id);
    assert.equal(panels[i].getAttribute('role'), 'tabpanel', `${id} panel role`);
    assert.equal(panels[i].getAttribute('aria-labelledby'), tabs[i].id);
  });

  function assertSelection(selectedLabel) {
    tabs.forEach((tab, i) => {
      const selected = labels[i] === selectedLabel;
      assert.equal(tab.getAttribute('aria-selected'), String(selected), `${labels[i]} selected`);
      assert.equal(tab.tabIndex, selected ? 0 : -1, `${labels[i]} tab stop`);
      assert.equal(panels[i].hidden, !selected, `${labels[i]} panel hidden`);
      assert.equal(panels[i].getAttribute('tabindex'), selected ? '0' : null, `${labels[i]} panel tab stop`);
    });
    assert.equal(title.textContent, selectedLabel);
  }

  assertSelection('Inventory');
  const machines = ids.indexOf('machines');
  tabs[machines].events.click();
  assertSelection('Machines');
  assert.equal(focusedTab, tabs[machines]);
  assert.equal(panels[machines].classList.contains('sw-route-enter'), true);
  assert.equal(panels[machines].getAttribute('data-sw-enter'), 'lateral');

  for (const [key, expected] of [
    ['ArrowDown', 'Events'], ['ArrowUp', 'Machines'],
    ['End', 'Shop'], ['ArrowDown', 'Inventory'], ['ArrowUp', 'Shop'], ['Home', 'Inventory']
  ]) {
    let prevented = false;
    focusedTab.events.keydown({ key, preventDefault() { prevented = true; } });
    assert.equal(prevented, true, `${key} default prevented`);
    assertSelection(expected);
    assert.equal(focusedTab, tabs[labels.indexOf(expected)], `${key} moves focus to ${expected}`);
  }
}

(async () => {
  const firstClick = clicks.click();
  assert.equal(button.disabled, true);
  await clicks.click(); // Ignore repeated clicks while a write is pending.
  await firstClick;
  assert.equal(writes, 1);
  assert.equal(copyText, 'curl example | bash');
  assert.equal(button.textContent, 'Copied');
  assert.equal(button.disabled, false);
  timer();
  assert.equal(button.textContent, 'Copy command');

  clipboard.writeText = async () => { throw new Error('Permission denied'); };
  await clicks.click();
  assert.equal(button.textContent, 'Select and copy below');
  assert.equal(button.disabled, false);
  timer();
  assert.equal(button.textContent, 'Copy command');

  delete clipboard.writeText;
  await clicks.click();
  assert.equal(button.textContent, 'Select and copy below');
  assert.equal(button.disabled, false);

  menuEvents.click({ target: { closest: () => null } });
  assert.equal(menu.open, true);
  menuEvents.click({ target: { closest: () => ({}) } });
  assert.equal(menu.open, false);
  menu.open = true;
  menuEvents.keydown({ key: 'Enter' });
  assert.equal(menu.open, true);
  menuEvents.keydown({ key: 'Escape' });
  assert.equal(menu.open, false);
  assert.equal(focused, true);
  testHeroPreview();
  console.log('Clipboard success, denied/unavailable API, repeat clicks, mobile menu, and hero preview tab checks pass.');
})().catch(error => { console.error(error); process.exitCode = 1; });
