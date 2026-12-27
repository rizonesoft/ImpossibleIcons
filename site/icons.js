/* Search, sizes, grounds and the panel. The page of an icon is what the panel shows, so both always say the same. */
const $ = id => document.getElementById(id), grid = $('grid'), quick = $('quick'), cells = [...grid.children], sizes = JSON.parse(grid.dataset.sizes);
const plain = s => s.toLowerCase().normalize('NFD').replace(/[^a-z0-9 ]/g, ' ').trim();
let category = '', open = '';
/* The whole name counts most, then the first word it is known by, the first word of its name, any whole word it is known by (the ending of a file), the start of its name, its other words, and the start of a word it is known by. */
function rank(cell, words) {
  const name = cell.dataset.title, known = cell.dataset.words;
  let sum = 0;
  for (const w of words) {
    const hit = name === w ? 0 : known.startsWith(w + ' ') ? .3 : name.startsWith(w + ' ') ? .5 : ` ${known} `.includes(` ${w} `) ? .7 : name.startsWith(w) ? 1 : ` ${name}`.includes(` ${w}`) ? 2 : ` ${known}`.includes(` ${w}`) ? 3 : name.includes(w) ? 4 : -1;
    if (hit < 0) return -1;
    sum += hit;
  }
  return sum;
}
function show(keep) {
  // An ending with its dot, alone or after the name of a file, asks for the kind of file: `.cmd` is the script, `cmd` the program.
  const ending = /\.([a-z0-9]{1,8})$/i.exec($('q').value.trim())?.[1].toLowerCase(), words = ending ? [ending] : plain($('q').value).split(' ').filter(Boolean);
  const kind = c => ending && c.dataset.category === 'files' && ` ${c.dataset.words} `.includes(` ${ending} `);
  const found = cells.map((c, i) => [category && c.dataset.category !== category ? -1 : kind(c) ? 0 : rank(c, words) + (ending ? .1 : 0), i, c]).filter(f => f[0] >= 0).sort((a, b) => a[0] - b[0] || a[1] - b[1]).map(f => f[2]);
  quick.hidden = true; $('copied').after(quick); grid.replaceChildren(...found);
  $('found').textContent = found.length === 1 ? '1 icon' : `${found.length} icons`;
  $('none').hidden = !!found.length; grid.hidden = !found.length;
  if (!keep) keepAddress();
}
/* The file for an icon at this size on this screen: the first rule that holds, asked of the browser with the rules that the page was sent with (fits() in tools/website.py). */
const fits = JSON.parse(grid.dataset.fits), fit = (size, set) => fits[set][size].find(([media]) => matchMedia(media).matches)[1];
/* A system with a theme of few colours starts on the ground for high contrast. The address then always names the ground, because another visitor starts on another one. */
const few = matchMedia('(forced-colors: active)'), night = matchMedia('(prefers-color-scheme: dark)'), start = () => few.matches ? night.matches ? 'black' : 'white' : 'page';
const chosen = () => document.querySelector('[name=ground]:checked').value;
let shownAs = [fit(sizes[$('size').defaultValue], 'colour'), ''].join();     // the page is sent with the right files for this
function size() {
  const s = sizes[$('size').value], on = chosen();
  quick.hidden = true; $('copied').after(quick);
  grid.style.setProperty('--s', s + 'px'); $('px').textContent = s + ' px'; $('size').setAttribute('aria-valuetext', `${s} pixels`);
  const colour = fit(s, 'colour'), clear = on === 'black' || on === 'white' ? fit(s, 'contrast').replace('GROUND', on) : '', now = [colour, clear].join();
  if (now === shownAs) return;     // an ordinary ground after another one changes no file
  shownAs = now;
  for (const c of cells) {
    const img = c.querySelector('img');
    c.querySelectorAll('source').forEach(s => s.remove()); img.src = (clear && 'contrast' in c.dataset ? clear : colour).replace('*', c.dataset.name);     // a program keeps its own icon there
  }
}
/* Another zoom, or a window that goes to another screen, has other pixels. A zoom also changes the size of the window, a screen of the same size does not. */
let seen = devicePixelRatio;
const sharpen = () => { if (devicePixelRatio !== seen) { seen = devicePixelRatio; size(); } };
const watch = () => matchMedia(`(resolution: ${devicePixelRatio}dppx)`).addEventListener('change', () => { sharpen(); watch(); }, {once: true});
addEventListener('resize', sharpen);
const ground = () => { const g = chosen(); g === 'page' ? delete grid.dataset.ground : grid.dataset.ground = g; };
/* The address follows at most five times a second: Safari refuses the hundredth change within ten seconds, which a key held down reaches. */
let kept = -200, later = 0;
function keepAddress() {
  if (later) return;
  const wait = kept + 200 - performance.now();
  wait > 0 ? later = setTimeout(writeAddress, wait) : writeAddress();
}
function writeAddress() {
  clearTimeout(later); later = 0; kept = performance.now();
  const p = new URLSearchParams(), g = chosen();
  if ($('q').value.trim()) p.set('q', $('q').value.trim());
  if (category) p.set('in', category);
  if ($('size').value !== $('size').defaultValue) p.set('size', sizes[$('size').value]);
  if (g !== 'page' || few.matches) p.set('on', g);
  const part = document.getElementById(location.hash.slice(1)) ? location.hash : '';     // a part of this page, such as #take
  history.replaceState(history.state, '', (p.size ? '?' + p : location.pathname) + (open ? '#' + open : part));
}
addEventListener('pagehide', () => { if (later) writeAddress(); });
const pick = name => { category = name; document.querySelectorAll('.chips button').forEach(b => b.setAttribute('aria-pressed', b.dataset.in === name)); };
$('q').addEventListener('input', () => show());
$('size').addEventListener('input', () => { size(); keepAddress(); });
// An arrow key chooses the next ground, and Safari leaves that one where it is, below the edge of a small screen.
document.querySelector('.ground').addEventListener('change', e => { own = false; ground(); size(); keepAddress(); e.target.closest('label').scrollIntoView({block: 'nearest'}); });
document.querySelector('.chips').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { pick(b.dataset.in); show(); } });
$('clear').addEventListener('click', () => { $('q').value = ''; pick(''); show(); $('q').focus(); });
addEventListener('keydown', e => { if (e.key === '/' && !/INPUT|TEXTAREA/.test(document.activeElement.tagName)) { e.preventDefault(); $('q').focus(); } });

/* One button copies the icon that the pointer or the focus is on. It stands right behind that icon, so Tab leads from the icon to its button; a finger has no pointer that rests, and opens the panel as ever. */
function offer(cell) {
  if (!cell || cell.nextElementSibling === quick || quick.matches(':focus-visible')) return;     // a pointer that rests on the list takes it from nobody who came by key
  const name = cell.querySelector('span').textContent;
  quick.dataset.copy = `/svg/${cell.dataset.name}.svg`; quick.dataset.is = cell.dataset.is; quick.dataset.done = `${name} is copied as SVG.`; quick.setAttribute('aria-label', `Copy ${name} as SVG`);
  cell.after(quick); quick.hidden = false;
  quick.style.left = cell.offsetLeft + cell.offsetWidth - quick.offsetWidth - 3 + 'px'; quick.style.top = cell.offsetTop + 3 + 'px';
}
grid.addEventListener('pointerover', e => { if (e.pointerType !== 'touch') offer(e.target.closest('a')); });
grid.addEventListener('focusin', e => { if (e.target.matches(':focus-visible')) offer(e.target.closest('a')); });
grid.addEventListener('keydown', e => { if (e.key === 'Tab') offer(e.target.closest('a')); });     // the pointer may have taken it to another icon

const panel = $('panel'), WAIT = 15000;
let asked = null;
/* A line in the place of the icon: what happens, and the way on when it does not come. */
function tell(text, name, again) {
  const line = document.createElement('p'), ways = document.createElement('p'), link = document.createElement('a'), retry = document.createElement('button');
  line.setAttribute('role', 'status'); line.className = 'told';
  $('shown').inert = false; $('shown').replaceChildren(line); line.textContent = text;     // in this order it is read out
  if (!again) return;
  link.className = retry.className = 'btn'; link.href = `/icons/${name}/`; link.textContent = 'Open its own page';
  retry.type = 'button'; retry.textContent = 'Try again'; retry.addEventListener('click', () => openIcon(name));
  ways.className = 'do'; ways.append(retry, link); $('shown').append(ways);
}
async function openIcon(name) {
  const cell = cells.find(c => c.dataset.name === name);
  if (!cell) return;
  document.dispatchEvent(new Event('leave')); asked?.abort();     // only the answer to the last press counts, also when an earlier one was for the same icon
  const mine = asked = new AbortController(), title = cell.querySelector('span').textContent, here = `/icons/${name}/`;
  open = name; $('own').href = here; panel.setAttribute('aria-label', title);
  if ($('shown').contains(document.activeElement)) $('next').focus();
  $('shown').inert = true;     // the icon before may stand there a moment longer, but nothing of it is taken for this one
  if (!panel.open) panel.showModal();
  keepAddress();
  const slow = setTimeout(() => tell(`${title} is loading.`), 200), end = setTimeout(() => mine.abort(), WAIT);
  try {
    const answer = await fetch(here, {signal: mine.signal});
    if (!answer.ok) throw new Error(`answers ${answer.status}`);
    const text = await answer.text(), page = new DOMParser().parseFromString(text, 'text/html'), article = page.querySelector('.icon'), own = page.querySelector('link[rel=canonical]');
    if (asked !== mine) return;
    if (!article || !/<\/html>\s*$/.test(text) || !own || new URL(own.href).pathname !== here) throw new Error('is another page, or a part of one');
    const head = article.querySelector('h1'), small = document.createElement('h2');
    small.className = 'name'; small.textContent = head.textContent; head.replaceWith(small);
    article.querySelectorAll('section>h2').forEach(h => { const n = document.createElement('h3'); n.textContent = h.textContent; h.replaceWith(n); });
    clearTimeout(slow); $('shown').inert = false; $('shown').replaceChildren(article); panel.scrollTop = 0;
  } catch {
    if (asked !== mine) return;     // another icon was asked for, or the panel was closed
    clearTimeout(slow); tell(`${title} could not be loaded.`, name, true);
  } finally {
    clearTimeout(slow); clearTimeout(end);
  }
}
/* Through the icons that are shown; an icon that is not among them has its place among all. */
const step = by => {
  const shown = [...grid.querySelectorAll('a')], now = shown.some(c => c.dataset.name === open) ? shown : cells, at = now.findIndex(c => c.dataset.name === open);
  openIcon(now[(at + by + now.length) % now.length].dataset.name);
};
grid.addEventListener('click', e => { const a = e.target.closest('a'); if (a && !e.ctrlKey && !e.metaKey && !e.shiftKey) { e.preventDefault(); openIcon(a.dataset.name); } });
$('shown').addEventListener('click', e => { const a = e.target.closest('.more a'); if (a && !e.ctrlKey && !e.metaKey && !e.shiftKey) { e.preventDefault(); openIcon(a.pathname.split('/')[2]); } });
$('prev').addEventListener('click', () => step(-1)); $('next').addEventListener('click', () => step(1)); $('close').addEventListener('click', () => panel.close());
panel.addEventListener('keydown', e => { if (e.target.tagName === 'TEXTAREA') return; if (e.key === 'ArrowRight') step(1); if (e.key === 'ArrowLeft') step(-1); });
panel.addEventListener('click', e => { if (e.target === panel && e.clientX < panel.getBoundingClientRect().left) panel.close(); });
panel.addEventListener('close', () => {
  if (panel.open) return;     // this word comes a moment late: another icon is open by now
  const was = open;
  document.dispatchEvent(new Event('leave')); asked?.abort(); asked = null; open = ''; $('shown').replaceChildren(); keepAddress();
  (grid.hidden ? $('q') : grid.querySelector(`[data-name="${was}"]`) ?? $('q')).focus();
});

const view = new URLSearchParams(location.search);
$('q').value = view.get('q') ?? '';
if (document.querySelector(`.chips [data-in="${CSS.escape(view.get('in') ?? '')}"]`)) pick(view.get('in') ?? '');
if (sizes.includes(+view.get('size'))) $('size').value = sizes.indexOf(+view.get('size'));
const grounds = [...document.querySelectorAll('[name=ground]')], named = grounds.find(r => r.value === view.get('on')), system = () => { grounds.find(r => r.value === start()).checked = true; };
let own = !named; named ? named.checked = true : system();     // the ground is the system's own until the address or the visitor names one
for (const theme of [few, night]) theme.addEventListener('change', () => { if (own) { system(); ground(); size(); } keepAddress(); });
ground(); watch(); size(); show(true);
const first = location.hash.slice(1); if (few.matches) keepAddress(); if (first) openIcon(first);
