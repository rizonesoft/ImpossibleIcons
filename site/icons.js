/* Search, sizes, grounds and the panel. The page of an icon is what the panel shows, so both always say the same. */
const $ = id => document.getElementById(id), grid = $('grid'), cells = [...grid.children], sizes = JSON.parse(grid.dataset.sizes);
const plain = s => s.toLowerCase().normalize('NFD').replace(/[^a-z0-9 ]/g, ' ').trim();
let category = '', open = '';
/* The first words of a name count most, then its other words, then the words it is known by. */
function rank(cell, words) {
  const name = cell.dataset.title, known = cell.dataset.words;
  let sum = 0;
  for (const w of words) {
    const hit = name === w ? 0 : name.startsWith(w) || known.startsWith(w + ' ') ? 1 : ` ${name}`.includes(` ${w}`) ? 2 : ` ${known}`.includes(` ${w}`) ? 3 : name.includes(w) ? 4 : -1;
    if (hit < 0) return -1;
    sum += hit;
  }
  return sum;
}
function show(keep) {
  const words = plain($('q').value).split(' ').filter(Boolean);
  const found = cells.map((c, i) => [category && c.dataset.category !== category ? -1 : rank(c, words), i, c]).filter(f => f[0] >= 0).sort((a, b) => a[0] - b[0] || a[1] - b[1]).map(f => f[2]);
  grid.replaceChildren(...found);
  $('found').textContent = found.length === 1 ? '1 icon' : `${found.length} icons`;
  $('none').hidden = !!found.length; grid.hidden = !found.length;
  if (!keep) keepAddress();
}
function size() {
  const s = sizes[$('size').value], twice = sizes.includes(s * 2) ? `, /png/${s * 2}/` : '';
  grid.style.setProperty('--s', s + 'px'); $('px').textContent = s + ' px'; $('size').setAttribute('aria-valuetext', `${s} pixels`);
  for (const c of cells) {
    const img = c.querySelector('img'), n = c.dataset.name;
    img.srcset = `/png/${s}/${n}.png` + (twice && ` 1x${twice}${n}.png 2x`); img.src = `/png/${s}/${n}.png`;
  }
}
const ground = () => { const g = document.querySelector('[name=ground]:checked').value; g === 'page' ? delete grid.dataset.ground : grid.dataset.ground = g; };
function keepAddress() {
  const p = new URLSearchParams(), g = document.querySelector('[name=ground]:checked').value;
  if ($('q').value.trim()) p.set('q', $('q').value.trim());
  if (category) p.set('in', category);
  if ($('size').value !== $('size').defaultValue) p.set('size', sizes[$('size').value]);
  if (g !== 'page') p.set('on', g);
  history.replaceState(history.state, '', (p.size ? '?' + p : location.pathname) + (open ? '#' + open : ''));
}
const pick = name => { category = name; document.querySelectorAll('.chips button').forEach(b => b.setAttribute('aria-pressed', b.dataset.in === name)); };
$('q').addEventListener('input', () => show());
$('size').addEventListener('input', () => { size(); keepAddress(); });
document.querySelector('.ground').addEventListener('change', () => { ground(); keepAddress(); });
document.querySelector('.chips').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { pick(b.dataset.in); show(); } });
$('clear').addEventListener('click', () => { $('q').value = ''; pick(''); show(); $('q').focus(); });
addEventListener('keydown', e => { if (e.key === '/' && !/INPUT|TEXTAREA/.test(document.activeElement.tagName)) { e.preventDefault(); $('q').focus(); } });

const panel = $('panel');
async function openIcon(name) {
  if (!cells.some(c => c.dataset.name === name)) return;
  open = name;
  const text = await (await fetch(`/icons/${name}/`)).text();
  if (open !== name) return;
  const article = new DOMParser().parseFromString(text, 'text/html').querySelector('.icon'), title = article.querySelector('h1'), small = document.createElement('h2');
  small.className = 'name'; small.textContent = title.textContent; title.replaceWith(small);
  article.querySelectorAll('section>h2').forEach(h => { const n = document.createElement('h3'); n.textContent = h.textContent; h.replaceWith(n); });
  $('shown').replaceChildren(article); $('own').href = `/icons/${name}/`; panel.setAttribute('aria-label', small.textContent); panel.scrollTop = 0;
  if (!panel.open) panel.showModal();
  keepAddress();
}
const step = by => { const now = [...grid.children], at = now.findIndex(c => c.dataset.name === open); if (now.length) openIcon(now[(at + by + now.length) % now.length].dataset.name); };
grid.addEventListener('click', e => { const a = e.target.closest('a'); if (a && !e.ctrlKey && !e.metaKey && !e.shiftKey) { e.preventDefault(); openIcon(a.dataset.name); } });
$('shown').addEventListener('click', e => { const a = e.target.closest('.more a'); if (a && !e.ctrlKey && !e.metaKey && !e.shiftKey) { e.preventDefault(); openIcon(a.pathname.split('/')[2]); } });
$('prev').addEventListener('click', () => step(-1)); $('next').addEventListener('click', () => step(1)); $('close').addEventListener('click', () => panel.close());
panel.addEventListener('keydown', e => { if (e.key === 'ArrowRight') step(1); if (e.key === 'ArrowLeft') step(-1); });
panel.addEventListener('click', e => { if (e.target === panel && e.clientX < panel.getBoundingClientRect().left) panel.close(); });
panel.addEventListener('close', () => { const was = open; open = ''; keepAddress(); grid.querySelector(`[data-name="${was}"]`)?.focus(); });

const asked = new URLSearchParams(location.search);
$('q').value = asked.get('q') ?? '';
if (document.querySelector(`.chips [data-in="${CSS.escape(asked.get('in') ?? '')}"]`)) pick(asked.get('in') ?? '');
if (sizes.includes(+asked.get('size'))) $('size').value = sizes.indexOf(+asked.get('size'));
const on = [...document.querySelectorAll('[name=ground]')].find(r => r.value === asked.get('on')); if (on) on.checked = true;
ground(); if ($('size').value !== $('size').defaultValue) size(); show(true); if (location.hash) openIcon(location.hash.slice(1));
