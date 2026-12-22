// Copyright (C) 2026 Timothy A. Sipkens. SPDX-License-Identifier: MIT
{
const $ = id => document.getElementById(id);
const root = document.documentElement;
const store = {
  get(k) { try { return localStorage.getItem('colormaps-' + k); } catch { return null; } },
  set(k, v) { try { localStorage.setItem('colormaps-' + k, v); } catch {} },
};
const KINDS = {
  sequential: ['Sequential', 'For ordered data, low to high. These run dark to light unless you reverse them.'],
  diverging: ['Diverging', 'For data with a meaningful middle, such as a difference from zero.'],
  cyclic: ['Cyclic', 'For values that wrap around, such as phase, angle or time of day. The two ends match.'],
  qualitative: ['Qualitative', 'For categories with no order. Line colours are used in sequence and repeat, and trimming does not apply.'],
  other: ['Other', 'Rainbows, constant-lightness and special-purpose maps. Check the lightness curve before using one for data.'],
};
const PKGS = Object.keys(VERSIONS);

// ---------- data
MAPS.forEach(m => {
  m.table = decode(m.rgb);
  m.label = m.name.replace(/^(cmo\.|cmr\.|cmc\.|cet_)/, '');
  m.slug = m.name.replace(/[^A-Za-z0-9]/g, '-');
  m.find = [m.name, m.pkg, m.kind, ...m.alias].join(' ').toLowerCase();
  const n = m.table.length / 3, L = Array.from({ length: n }, (_, i) => lstar(m.table, i));
  m.range = Math.max(...L) - Math.min(...L);
  m.hue = sortHue(m);
});
const byId = new Map(MAPS.map(m => [m.slug, m]));
// What the filters start at. A pressed pill means that group is shown.
const defaults = () => ({ q: '', kinds: new Set(['sequential']), pkgs: new Set(PKGS.filter(p => p !== 'matplotlib' && p !== 'colorcet')), pinned: false });
const st = { ...defaults(), sort: 'hue', vision: '', lo: 0, hi: 1, n: 8, rev: false, sel: byId.get('cmo-thermal') };
let pins = new Set((store.get('pins') || '').split(' ').filter(s => byId.has(s)));

// ---------- drawing
const dpr = Math.min(window.devicePixelRatio || 1, 2);
function fit(cv) {
  const w = Math.round(cv.clientWidth * dpr), h = Math.round(cv.clientHeight * dpr);
  if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
  const g = cv.getContext('2d');
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, w, h);
  return [g, w, h];
}
const rgb = (t, i) => `rgb(${t[3 * i]},${t[3 * i + 1]},${t[3 * i + 2]})`;
const shown = m => seenAs(getMap(m, st.lo, st.hi, st.rev), st.vision);
const shownLines = m => seenAs(lineColors(m, st.n, st.lo, st.hi, st.rev), st.vision);

// One smooth surface, 0 to 1, for the inspector.
const FW = 200, FH = 125, FIELD = new Float32Array(FW * FH);
{
  const hill = [[.24, .34, .17, 1], [.66, .62, .22, 1.05], [.86, .18, .15, .75], [.42, .88, .16, -.75], [.5, .12, .16, -.6], [.04, .85, .2, .45]];
  let lo = 1e9, hi = -1e9;
  for (let y = 0; y < FH; y++) for (let x = 0; x < FW; x++) {
    const u = x / FW, v = y / FH;
    let z = .12 * Math.sin(5 * u + 3 * v);
    for (const [a, b, s, h] of hill) z += h * Math.exp(-((u - a) ** 2 + ((v - b) * .7) ** 2) / (2 * s * s));
    FIELD[y * FW + x] = z; lo = Math.min(lo, z); hi = Math.max(hi, z);
  }
  for (let i = 0; i < FIELD.length; i++) FIELD[i] = Math.max(0, (FIELD[i] - lo) / (hi - lo));
}
const tile = document.createElement('canvas'); tile.width = FW; tile.height = FH;
const tg = tile.getContext('2d'), img = tg.createImageData(FW, FH);
function drawField(g, w, h, t) {
  const n = t.length / 3, d = img.data;
  for (let i = 0; i < FIELD.length; i++) {
    const j = 3 * Math.min(Math.floor(FIELD[i] * n), n - 1);
    d[4 * i] = t[j]; d[4 * i + 1] = t[j + 1]; d[4 * i + 2] = t[j + 2]; d[4 * i + 3] = 255;
  }
  tg.putImageData(img, 0, 0);
  g.imageSmoothingQuality = 'high';
  g.drawImage(tile, 0, 0, w, h);
}
function drawStrip(g, w, h, t) {
  const n = t.length / 3;
  for (let x = 0; x < w; x++) { g.fillStyle = rgb(t, Math.min(Math.floor(x / w * n), n - 1)); g.fillRect(x, 0, 1, h); }
}
function drawLines(g, w, h, t, pad) {
  const n = t.length / 3, lift = .5;
  g.lineWidth = Math.max(1.5, Math.min(2.4, 22 / n)) * dpr; g.lineJoin = 'round'; g.lineCap = 'round';
  for (let i = 0; i < n; i++) {
    const f = i / (n - 1 || 1);
    g.strokeStyle = rgb(t, i); g.beginPath();
    for (let x = 0; x <= 60; x++) {
      const u = x / 60, y = (1 - lift) * (.5 + .5 * Math.sin(u * 6.28 - f * 1.8)) + lift * f;
      g.lineTo(pad + u * (w - 2 * pad), h - pad - y * (h - 2 * pad));
    }
    g.stroke();
  }
}
function drawCard(m) {
  const [g, w, h] = fit(m.cv);
  if (!w) return;
  drawStrip(g, w, h, shown(m));
}

// ---------- cards: drawn when near the screen, redrawn when stale
const near = new Set();
let version = 0, queued = false;
const paint = () => { queued = false; for (const m of near) if (m.drawn !== version) { drawCard(m); m.drawn = version; } };
const queue = () => { if (!queued) { queued = true; requestAnimationFrame(paint); } };
const watch = new IntersectionObserver(es => {
  for (const e of es) { const m = byId.get(e.target.dataset.id); e.isIntersecting ? near.add(m) : near.delete(m); }
  queue();
}, { rootMargin: '300px' });
const star = document.querySelector('#iPin svg').outerHTML;

MAPS.forEach(m => {
  const c = m.el = document.createElement('article');
  c.className = 'card'; c.dataset.id = m.slug;
  c.innerHTML = `<button class="open" type="button"><canvas aria-hidden="true"></canvas><span class="cap"><span class="nm"></span><span class="pk"></span></span></button><button class="pin" type="button">${star}</button>`;
  c.querySelector('.nm').textContent = m.label; c.querySelector('.nm').title = m.name;
  c.querySelector('.pk').textContent = m.pkg;
  m.cv = c.querySelector('canvas');
  c.querySelector('.pin').setAttribute('aria-label', 'Pin ' + m.name);
  watch.observe(c);
});
$('sections').innerHTML = Object.entries(KINDS).map(([k, [title, text]]) =>
  `<section class="sec" id="${k}"><h2><button type="button" aria-expanded="true" aria-controls="g-${k}">${title}<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></button><span></span></h2><p>${text}</p><div class="grid" id="g-${k}"></div></section>`).join('') +
  '<div class="empty panel" id="empty" hidden><p></p><button class="btn" type="button">Reset filters</button></div>';

let order = [];
function layout() {
  const q = st.q.trim().toLowerCase().replace(/_r$/, '').split(/\s+/);
  const found = MAPS.filter(m => (!st.pinned || pins.has(m.slug)) && q.every(w => m.find.includes(w)));
  const hits = found.filter(m => st.kinds.has(m.kind) && st.pkgs.has(m.pkg));
  const cmp = { name: (a, b) => a.label.localeCompare(b.label, 'en', { sensitivity: 'base', numeric: true }), hue: (a, b) => a.hue - b.hue, range: (a, b) => b.range - a.range }[st.sort];
  order = [];
  for (const k in KINDS) {
    const list = hits.filter(m => m.kind === k).sort(cmp);
    const s = $(k);
    s.hidden = !list.length;
    s.querySelector('h2 span').textContent = list.length;
    $('g-' + k).replaceChildren(...list.map(m => m.el));
    order.push(...list);
  }
  $('empty').hidden = order.length > 0;
  $('empty').firstChild.textContent = !st.kinds.size || !st.pkgs.size ? 'Pick at least one type and one package.'
    : st.pinned && !pins.size ? 'Nothing pinned yet. Use the star on a colormap to keep it here.' : 'No colormaps match these filters.';
  // Searching or viewing pins: say when the pills are hiding matches.
  const seq = [...st.kinds].every(k => k === 'sequential');
  $('loLab2').textContent = seq ? 'lo, dark end' : 'lo, start'; $('hiLab2').textContent = seq ? 'hi, light end' : 'hi, end';
  const extra = found.length - hits.length;
  $('more').hidden = !extra || !(st.q.trim() || st.pinned);
  $('moreText').textContent = `${extra} more in other types or packages.`;
  chips();
}

// ---------- filter chips
const chip = (box, label, on, click) => {
  const b = document.createElement('button');
  b.type = 'button'; b.className = 'chip'; b.textContent = label; b.onclick = click; box.append(b);
  return () => b.setAttribute('aria-pressed', on());
};
const sync = [];
const flip = (set, v) => { set.has(v) ? set.delete(v) : set.add(v); layout(); drawWall(); };
for (const k in KINDS) sync.push(chip($('kinds'), KINDS[k][0], () => st.kinds.has(k), () => flip(st.kinds, k)));
for (const p of PKGS) sync.push(chip($('pkgs'), p, () => st.pkgs.has(p), () => flip(st.pkgs, p)));
sync.push(chip($('pins'), 'Pinned only', () => st.pinned, () => { st.pinned = !st.pinned; layout(); }));
const chips = () => {
  sync.forEach(f => f());
  for (const m of MAPS) m.el.querySelector('.pin').setAttribute('aria-pressed', pins.has(m.slug));
  $('iPin').setAttribute('aria-pressed', pins.has(st.sel.slug));
};
const pin = m => { pins.has(m.slug) ? pins.delete(m.slug) : pins.add(m.slug); store.set('pins', [...pins].join(' ')); st.pinned ? layout() : chips(); };

// ---------- inspector
const rule = () => getComputedStyle(document.querySelector('.foot')).borderTopColor;
function args() {
  if (st.sel.kind === 'qualitative') return '';
  return (st.lo > 0 ? `, lo=${+st.lo.toFixed(2)}` : '') + (st.hi < 1 ? `, hi=${+st.hi.toFixed(2)}` : '');
}
// Wavelength (nm) at position f, 0 to 1, of an untrimmed visible spectrum map.
const nm = (m, f) => Math.round(m.nm[0] + f * (m.nm[1] - m.nm[0]));
function code(m, name) {
  if (!m.nm) return `cmap = cm.get("${name}"${args()})\ncm.set_color_order(${st.n}, "${name}"${args()})`;
  const which = name === 'visible' ? '' : `, "${name}"`;
  return `cmap = cm.spectrum(${nm(m, st.lo)}, ${nm(m, st.hi)}${which})\ncm.set_color_order(${st.n}, cmap)`;
}
function inspect() {
  const m = st.sel, seq = m.kind === 'sequential', qual = m.kind === 'qualitative';
  const name = m.name + (st.rev ? '_r' : '');
  $('iName').textContent = m.label + (st.rev ? '_r' : '');
  $('iMeta').textContent = `${m.pkg}, ${m.kind}` + (m.flip ? `. Flipped here: ${m.pkg} runs it light to dark.` : '');
  for (const el of document.querySelectorAll('input[data-k]')) el.value = st[el.dataset.k];
  for (const s of ['', '2']) { $('loOut' + s).textContent = st.lo.toFixed(2); $('hiOut' + s).textContent = st.hi.toFixed(2); }
  if (m.nm) { $('loOut').textContent += `, ${nm(m, st.lo)} nm`; $('hiOut').textContent += `, ${nm(m, st.hi)} nm`; }
  $('nOut').textContent = st.n;
  $('loLab').textContent = seq ? 'lo, dark end' : 'lo, start'; $('hiLab').textContent = seq ? 'hi, light end' : 'hi, end';
  $('lo').disabled = $('hi').disabled = qual;
  for (const b of document.querySelectorAll('.rev')) b.setAttribute('aria-pressed', st.rev);
  $('iPin').setAttribute('aria-pressed', pins.has(m.slug));

  const t = shown(m), raw = getMap(m, st.lo, st.hi, st.rev), n = raw.length / 3;
  { const [g, w, h] = fit($('strip')); if (w) drawStrip(g, w, h, t); }
  { const [g, w, h] = fit($('surf')); if (w) drawField(g, w, h, t); }
  { const [g, w, h] = fit($('plot')); if (w) drawLines(g, w, h, shownLines(m), 6 * dpr); }

  const L = Array.from({ length: n }, (_, i) => lstar(raw, i));
  $('lRange').textContent = `${Math.round(L[0])} to ${Math.round(L[n - 1])}`;
  {
    const [g, w, h] = fit($('lstar')), p = 5 * dpr, y = v => h - p - v / 100 * (h - 2 * p);
    if (w) {
      const line = rule();
      g.strokeStyle = rule(); g.lineWidth = dpr;
      for (const v of [0, 50, 100]) { g.beginPath(); g.moveTo(0, y(v)); g.lineTo(w, y(v)); g.stroke(); }
      const step = Math.max(1, Math.floor(n / 90));
      for (let i = 0; i < n; i += step) {
        const x = p + i / (n - 1) * (w - 2 * p);
        g.beginPath(); g.arc(x, y(L[i]), 3.6 * dpr, 0, 7); g.fillStyle = line; g.fill();
        g.beginPath(); g.arc(x, y(L[i]), 3 * dpr, 0, 7); g.fillStyle = rgb(t, i); g.fill();
      }
    }
  }
  const lc = lineColors(m, st.n, st.lo, st.hi, st.rev), ls = shownLines(m);
  $('sw').replaceChildren(...Array.from({ length: st.n }, (_, i) => {
    const b = document.createElement('button'), x = hex(lc, i);
    b.type = 'button'; b.style.background = rgb(ls, i); b.title = x; b.setAttribute('aria-label', 'Copy ' + x);
    b.onclick = () => copy(x, null, x);
    return b;
  }));
  $('code').textContent = `import colormaps as cm\n\n${code(m, name)}`;
  $('alias').textContent = m.alias.length ? 'Also called ' + m.alias.join(', ') : '';
  $('alias').hidden = !m.alias.length;
  $('credit').replaceChildren(...credit(m.src));
  readout(null);
}
// "Colours: <source> by <people>. Cite <paper>", with links
const link = (text, href) => { const a = document.createElement('a'); a.textContent = text; a.href = href; return a; };
function credit(key) {
  const c = CREDITS[key];
  return ['Colours: ', link(c.title, c.url), ` by ${c.by}.`, ...(c.cite ? [' Cite ', link(...c.cite), '.'] : [])];
}
function readout(x) {
  const t = getMap(st.sel, st.lo, st.hi, st.rev), n = t.length / 3;
  if (x === null) {
    const ends = st.sel.nm ? `, ${nm(st.sel, st.rev ? st.hi : st.lo)} to ${nm(st.sel, st.rev ? st.lo : st.hi)} nm` : '';
    $('read').textContent = `${n} colours${ends}. Point to read, tap to copy.`;
    return null;
  }
  const i = Math.max(0, Math.min(n - 1, Math.floor(x * n))), f = i / (n - 1);
  // Trimmed, then reversed, like getMap().
  const lam = st.sel.nm ? `, ${nm(st.sel, st.lo + (st.rev ? 1 - f : f) * (st.hi - st.lo))} nm` : '';
  $('read').textContent = `${hex(t, i)} at ${f.toFixed(2)}${lam}, L* ${Math.round(lstar(t, i))}`;
  return hex(t, i);
}
const at = (e, el) => { const r = el.getBoundingClientRect(); return (e.clientX - r.left) / r.width; };
$('strip').onpointermove = e => readout(at(e, $('strip')));
$('strip').onpointerleave = e => { if (e.pointerType === 'mouse') readout(null); };
$('strip').onclick = e => { const x = readout(at(e, $('strip'))); copy(x, null, x); };

async function copy(text, btn, what = 'Code') {
  let ok = true;
  try { await navigator.clipboard.writeText(text); } catch { ok = false; }
  const msg = ok ? `${what} copied` : 'Copy was blocked';
  $('live').textContent = msg;
  if (btn) {
    // Icon buttons show a tick or a cross; the others say so.
    const icon = btn.classList.contains('copy');
    btn.dataset.h ??= btn.innerHTML;
    btn.innerHTML = icon ? svg(ok ? 'M5 12.5l4.5 4.5L19 7.5' : 'M6 6l12 12M18 6 6 18') : ok ? 'Copied' : 'Blocked';
    clearTimeout(btn.timer); btn.timer = setTimeout(() => btn.innerHTML = btn.dataset.h, 1500);
  } else $('read').textContent = msg;
}
$('copyCode').onclick = e => copy($('code').textContent, e.currentTarget);
$('copySrc').onclick = e => copy(SOURCE, e.currentTarget);
// A copy button, two squares, in the corner of each example in the Python section.
const svg = d => `<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`;
document.querySelectorAll('#python pre').forEach(pre => {
  const box = document.createElement('div'), b = document.createElement('button');
  box.className = 'code'; b.className = 'btn icon copy'; b.type = 'button'; b.setAttribute('aria-label', 'Copy code');
  b.innerHTML = svg('M9 9h10a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1H9a1 1 0 0 1-1-1V10a1 1 0 0 1 1-1zM5 15H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v1');
  b.onclick = () => copy(pre.textContent, b);
  pre.replaceWith(box); box.append(pre, b);
});
$('copyHex').onclick = e => { const c = lineColors(st.sel, st.n, st.lo, st.hi, st.rev); copy(JSON.stringify(Array.from({ length: st.n }, (_, i) => hex(c, i))), e.currentTarget, 'Colours'); };

// ---------- selecting; on small screens the inspector is a bottom sheet
const small = matchMedia('(max-width: 1020px)');
let back = null;
function sheet(up) {
  if (up === $('insp').classList.contains('up')) return;
  for (const id of ['insp', 'scrim']) $(id).classList.toggle('up', up);
  document.body.style.overflow = up ? 'hidden' : '';
  if (up) { back = document.activeElement; $('insp').scrollTop = 0; $('iClose').focus({ preventScroll: true }); }
  else back?.focus({ preventScroll: true });
}
small.onchange = () => { sheet(false); inspect(); };
function select(m, open) {
  st.sel.el.classList.remove('sel'); st.sel = m; m.el.classList.add('sel');
  try { history.replaceState(null, '', '#' + m.slug); } catch {}
  inspect();
  if (open && small.matches) sheet(true);
}
$('sections').onclick = e => {
  const card = e.target.closest('.card'), m = card && byId.get(card.dataset.id);
  if (e.target.closest('.pin')) pin(m);
  else if (m) select(m, true);
  else if (e.target.closest('#empty .btn')) { Object.assign(st, defaults()); $('q').value = ''; layout(); drawWall(); }
  else {
    const b = e.target.closest('h2 button');
    if (b) { const open = b.getAttribute('aria-expanded') !== 'true'; b.setAttribute('aria-expanded', open); $(b.getAttribute('aria-controls')).hidden = !open; }
  }
};
$('sections').onkeydown = e => {
  const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key], card = e.target.closest('.card');
  if (!d || !card) return;
  const next = order[order.indexOf(byId.get(card.dataset.id)) + d];
  if (next) { e.preventDefault(); next.el.querySelector('.open').focus(); select(next, false); }
};
$('iPin').onclick = () => pin(st.sel);
$('iClose').onclick = $('scrim').onclick = () => sheet(false);
addEventListener('keydown', e => { if (e.key === 'Escape') sheet(false); });

// ---------- controls
const refresh = () => { version++; queue(); inspect(); drawWall(); };
$('q').oninput = e => { st.q = e.target.value; layout(); };
$('sort').onchange = e => { st.sort = e.target.value; layout(); };
$('vision').onchange = e => { st.vision = e.target.value; refresh(); };
// The trim sliders are in both the filter panel and the inspector; inspect() keeps them in step.
const every = (q, f) => document.querySelectorAll(q).forEach(f);
every('input[data-k]', el => el.oninput = () => {
  const k = el.dataset.k;
  st[k] = +el.value;
  if (st.hi - st.lo < .05) st[k] = k === 'lo' ? st.hi - .05 : st.lo + .05;
  refresh();
});
every('.rev', b => b.onclick = () => { st.rev = !st.rev; refresh(); });
$('untrim').onclick = () => { Object.assign(st, { lo: 0, hi: 1, n: 8 }); refresh(); };
every('.reset', b => b.onclick = () => { Object.assign(st, { lo: 0, hi: 1, n: 8, rev: false }); refresh(); });

// ---------- wall of sequential colormaps
const wallAll = MAPS.filter(m => m.kind === 'sequential').sort((a, b) => a.hue - b.hue);
let wallMaps = wallAll;
let over = null;
function drawWall() {
  wallMaps = wallAll.filter(m => !st.pkgs.size || st.pkgs.has(m.pkg));
  const [g, w, h] = fit($('wall')), k = wallMaps.length;
  if (!w) return;
  wallMaps.forEach((m, i) => {
    const t = shown(m), n = t.length / 3, x0 = Math.round(i * w / k), x1 = Math.round((i + 1) * w / k);
    const grad = g.createLinearGradient(0, h, 0, 0);
    for (let j = 0; j <= 24; j++) grad.addColorStop(j / 24, rgb(t, Math.round(j / 24 * (n - 1))));
    g.fillStyle = grad; g.fillRect(x0, 0, x1 - x0, h);
  });
  const rest = `${k} sequential colormaps side by side, ` + (st.rev ? 'light at the bottom, dark at the top.' : 'dark at the bottom, light at the top.');
  $('wallNote').textContent = over ? `${over.name}, ${over.pkg}` : rest;
}
const wallAt = e => wallMaps[Math.max(0, Math.min(wallMaps.length - 1, Math.floor(at(e, $('wall')) * wallMaps.length)))];
$('wall').onpointermove = e => { over = wallAt(e); $('wallNote').textContent = `${over.name}, ${over.pkg}. Select to open it.`; };
$('wall').onpointerleave = () => { over = null; drawWall(); };
$('wall').onclick = e => {
  const m = wallAt(e);
  select(m, true);
  // On wide screens the inspector is below the banner, so bring it and the card into view.
  if (!small.matches) (m.el.offsetParent ? m.el : $('insp')).scrollIntoView({ block: 'center' });
};

// ---------- theme
const isDark = () => (root.dataset.theme || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')) === 'dark';
const themed = () => { $('theme').setAttribute('aria-checked', isDark()); inspect(); };
if (store.get('theme') && !root.dataset.theme) root.dataset.theme = store.get('theme');
$('theme').onclick = () => { root.dataset.theme = isDark() ? 'light' : 'dark'; store.set('theme', root.dataset.theme); };
new MutationObserver(themed).observe(root, { attributes: true, attributeFilter: ['data-theme'] });
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', themed);

// ---------- links to a section or colormap that the pills are hiding
$('moreBtn').onclick = () => { st.kinds = new Set(Object.keys(KINDS)); st.pkgs = new Set(PKGS); layout(); drawWall(); };
document.querySelectorAll('.nav a').forEach(a => a.addEventListener('click', () => {
  const k = a.hash.slice(1);
  if (KINDS[k] && !st.kinds.has(k)) { st.kinds.add(k); layout(); }
}));

// ---------- start
const route = () => { const m = byId.get(location.hash.slice(1)); if (m && m !== st.sel) { st.kinds.add(m.kind); st.pkgs.add(m.pkg); layout(); drawWall(); select(m, false); } };
addEventListener('hashchange', route);
st.sel.el.classList.add('sel');
layout(); themed(); drawWall(); route();
let width = innerWidth;
addEventListener('resize', () => { if (innerWidth !== width) { width = innerWidth; refresh(); } });
const spy = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) document.querySelectorAll('.nav a').forEach(a => a.classList.toggle('current', a.hash === '#' + e.target.id)); }), { rootMargin: '-15% 0px -80% 0px' });
document.querySelectorAll('.sec').forEach(s => spy.observe(s));
}
