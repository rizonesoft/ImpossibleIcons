/* A folder in any colour with any sign, made here in the browser. The drawings are those of the set and still name their colours as
   the palette does; a colour of the folder is another value for each name. What is shown and what is taken come from the same picture. */
const $ = id => document.getElementById(id), made = JSON.parse($('made').textContent), all = s => [...document.querySelectorAll(s)];
const ways = ['face', 'sign', 'text', 'own'], WAIT = 15000, BATCH = 60;
let folder = {colour: 'blue', way: 'face', value: 'favorites'};     // what an address without a folder opens
let mine = null;     // the visitor's picture: {canvas, frame}
const held = {};     // the symbols and the letters, once they are here

/* Where a sign stands in the drawing for each size, in its units of 48: the side and the middle of a symbol, how much stronger its lines are, the top and foot of letters, and the most room of a picture. */
const PLACE = {
  '': {side: 19, middle: 28.4, line: 1.25, top: 20.6, foot: 36, room: [30, 19.4], unit: 0},
  '.24': {side: 20, middle: 28, line: 1.35, top: 20, foot: 36, room: [30, 20], unit: 2},
  '.20': {side: 19.2, middle: 28.8, line: 1.4, top: 21.6, foot: 36, room: [31.2, 19.2], unit: 2.4},
  '.16': {side: 21, middle: 28.5, line: 1.5, top: 21, foot: 36, room: [30, 18], unit: 3}
};
/* What people put on a folder, before all the others. tests/test_make.py knows that each is a symbol. */
const FIRST = 'Heart FavoriteStar Home People Contact Camera Picture MusicNote Video Movies Game Mail Phone Message Calendar Clock Education Library Notebook ReadingList Edit Color Highlight Font Code Bug DeveloperTools Robot Globe Cloud Download Upload Car Airplane Train Bus Walk MapPin Flag Shop ShoppingCart Money Work Calculator ChartMultiple Health Food FoodCake AnimalDog Paw Leaf Moon Lightbulb Lock Shield Settings Repair Trophy Rocket Emoji2'.split(' ');
const drawnFor = px => px <= 16 ? '.16' : px <= 20 ? '.20' : px <= 24 ? '.24' : '';
const plain = s => s.toLowerCase().normalize('NFD').replace(/[^a-z0-9 ]/g, ' ').trim();
const words = name => name.replace(/([a-z0-9])([A-Z])|([A-Z])([A-Z][a-z])/g, '$1$3 $2$4');     // HeartBroken is Heart Broken
const address = name => words(name).toLowerCase().replaceAll(' ', '-');
const letters = text => [...new Intl.Segmenter().segment(text.trim())].map(s => s.segment).filter(s => s.trim()).slice(0, 2).join('');
const tones = () => made.colours[folder.colour].tones;
const coloured = drawing => drawing.replace(/palette:([\w.]+)/g, (_, name) => tones()[name]);

/* The sign as a piece of the drawing. */
function sign(v, picture) {
  const at = PLACE[v], ink = y => `<defs><linearGradient id="sign" gradientUnits="userSpaceOnUse" x1="0" y1="${y[0]}" x2="0" y2="${y[1]}"><stop offset="0" stop-color="${tones()['blue.700']}"/><stop offset="1" stop-color="${tones()['folder.glyph.bottom']}"/></linearGradient></defs>`;
  if (folder.way === 'sign') {
    const grid = v ? 16 : 20, k = at.side / grid;
    const drawing = held.signs.signs[folder.value][v ? 1 : 2].replaceAll('currentColor', 'url(#sign)').replace(/stroke-width="([\d.]+)"/g, (_, w) => `stroke-width="${+(w * at.line).toFixed(2)}"`);
    return `${ink([0, grid])}<g transform="translate(${+(24 - at.side / 2).toFixed(2)} ${+(at.middle - at.side / 2).toFixed(2)}) scale(${+k.toFixed(4)})" fill="url(#sign)">${drawing}</g>`;
  }
  if (folder.way === 'text' && outlined(folder.value)) {
    const rows = [...folder.value].map(c => held.letters.letters[c]), wide = rows.reduce((n, r) => n + r[0], 0), low = Math.min(...rows.map(r => r[1])), high = Math.max(...rows.map(r => r[2]));
    const foot = low < -30 ? low : 0, top = high > held.letters.capital + 30 || low < -30 ? high : held.letters.capital, k = Math.min((at.foot - at.top) / (top - foot), 36 / wide);
    let x = 0; const line = (at.top + at.foot) / 2 + k * (top + foot) / 2;
    return `${ink([top, foot])}<g transform="translate(${+(24 - k * wide / 2).toFixed(2)} ${+line.toFixed(2)}) scale(${k.toFixed(5)} ${(-k).toFixed(5)})" fill="url(#sign)">${rows.map(r => { const d = `<path transform="translate(${x} 0)" d="${r[3]}"/>`; x += r[0]; return d; }).join('')}</g>`;
  }
  const one = laid(v);
  if (!one) return '';
  const {x, y, w, h, edge} = one, card = edge ? `<rect x="${x - edge}" y="${y - edge}" width="${w + 2 * edge}" height="${h + 2 * edge}" rx="${v ? 0 : 1.2}" fill="#fff"/>` : '';
  return card + (picture ? `<image x="${x}" y="${y}" width="${w}" height="${h}" preserveAspectRatio="none" href="${one.canvas.toDataURL('image/png')}"/>` : '');
}
const outlined = text => [...text].every(c => c in held.letters.letters);
/* A picture on the folder: as large as the room lets it be, on whole pixels where the drawing is small. A picture that fills its corners, a photo, gets a white edge, so it stands out from any colour. */
function laid(v) {
  const one = folder.way === 'own' ? mine : folder.way === 'text' ? written(folder.value) : null;
  if (!one) return null;
  const at = PLACE[v], edge = one.frame ? at.unit || 1.1 : 0, room = at.room.map(r => r - 2 * edge), k = Math.min(room[0] / one.canvas.width, room[1] / one.canvas.height);
  const whole = n => at.unit ? Math.max(1, Math.round(n / at.unit)) * at.unit : n, w = whole(one.canvas.width * k), h = whole(one.canvas.height * k);
  const put = (middle, side) => { const p = middle - side / 2; return +(at.unit ? Math.round(p / at.unit) * at.unit : p).toFixed(2); };
  return {canvas: one.canvas, edge, x: put(24, w), y: put(at.middle, h), w: +w.toFixed(2), h: +h.toFixed(2)};
}
/* Letters that the font of this website does not have are written by the visitor's own system and go in as a picture. */
function written(text) {
  const c = new OffscreenCanvas(900, 500), g = c.getContext('2d', {willReadFrequently: true});
  g.font = '800 240px "Plus Jakarta Sans", system-ui, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = tones()['blue.700']; g.fillText(text, 450, 250);
  return trimmed(c);
}
/* Without its empty edge; null when nothing is on it. */
function trimmed(from) {
  const g = from.getContext('2d', {willReadFrequently: true}), {width, height} = from, {data} = g.getImageData(0, 0, width, height), seen = (x, y) => data[4 * (y * width + x) + 3];
  let [l, t, r, b] = [width, height, -1, -1];
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) if (seen(x, y) > 8) { l = Math.min(l, x); r = Math.max(r, x); t = Math.min(t, y); b = Math.max(b, y); }
  if (r < 0) return null;
  const canvas = Object.assign(document.createElement('canvas'), {width: r - l + 1, height: b - t + 1});
  canvas.getContext('2d').drawImage(from, -l, -t);
  return {canvas, frame: [[l, t], [r, t], [l, b], [r, b]].every(([x, y]) => seen(x, y) > 250)};
}

/* The whole drawing for a size, complete in itself: no script, no font and no address in it. */
function drawing(v, {picture = true, px = 48} = {}) {
  const face = folder.way === 'face' && folder.value ? folder.value : 'closed';
  return coloured(made.faces[face].drawings[v]).replace(/width="48" height="48"/, `width="${px}" height="${px}"`).replace(/<\/svg>\s*$/, sign(v, picture) + '</svg>\n');
}
async function painted(px) {
  const v = drawnFor(px), url = URL.createObjectURL(new Blob([drawing(v, {picture: false, px})], {type: 'image/svg+xml'})), image = new Image(), one = laid(v);
  try { await new Promise((done, stop) => { image.onload = done; image.onerror = () => stop(new Error('the drawing cannot be shown')); image.src = url; }); } finally { URL.revokeObjectURL(url); }
  const canvas = Object.assign(document.createElement('canvas'), {width: px, height: px}), g = canvas.getContext('2d'), k = px / 48;
  g.imageSmoothingQuality = 'high'; g.drawImage(image, 0, 0, px, px);
  if (one) {
    let from = one.canvas;     // by halves, because a browser that goes to a tenth in one step leaves most of the picture out
    while (from.width > 2 * one.w * k && from.height > 2 * one.h * k) { const half = Object.assign(document.createElement('canvas'), {width: Math.ceil(from.width / 2), height: Math.ceil(from.height / 2)}); half.getContext('2d').drawImage(from, 0, 0, half.width, half.height); from = half; }
    g.drawImage(from, one.x * k, one.y * k, one.w * k, one.h * k);
  }
  return canvas;
}

/* What the folder is called, for a person and for a file. */
function named() {
  const {way, value} = folder, colour = made.colours[folder.colour].title;
  const what = way === 'own' ? mine && 'your picture' : way === 'face' ? value && made.faces[value].title : way === 'sign' ? words(value) : value;
  return {title: `${colour} folder${what ? ` with ${way === 'text' ? 'the letters ' : ''}${what}` : ''}`, file: ['folder', folder.colour, way === 'sign' ? address(value) : way === 'text' ? value.replace(/[^\p{L}\p{N}]/gu, '') : way === 'own' ? mine && 'picture' : value].filter(Boolean).join('-').toLowerCase()};
}
let turn = 0;
/* Everything on the page that shows the folder. Only the last change is shown, also when an earlier one takes longer. */
async function show(first) {
  const now = ++turn, done = [];
  $('colour-name').textContent = made.colours[folder.colour].title;
  for (const i of all('#faces img')) i.src = 'data:image/svg+xml,' + encodeURIComponent(coloured(made.faces[i.dataset.face].drawings[drawnFor(48 * devicePixelRatio)]));
  if (!first) keepAddress();
  const {title} = named(), big = document.querySelector('.big canvas');
  try {
    for (const c of all('canvas[data-px]')) { const px = Math.round(c.dataset.px * devicePixelRatio); done.push([c, done.find(d => d[1].width === px)?.[1] ?? await painted(px)]); if (now !== turn) return; }
  } catch { $('took').textContent = 'The browser could not draw this folder. Try another sign.'; return; }
  for (const [c, from] of done) { c.width = c.height = from.width; c.getContext('2d').drawImage(from, 0, 0); }
  big.setAttribute('aria-label', title); $('took').textContent = ''; if (!first) $('says').textContent = title + '.';
  document.documentElement.dataset.shows = title;
}

/* The address holds the folder. Safari refuses the hundredth change within ten seconds, so it follows five times a second. */
let later = 0;
function keepAddress() { later ||= setTimeout(writeAddress, 200); }
function writeAddress() {
  clearTimeout(later); later = 0;
  const p = new URLSearchParams({colour: folder.colour}), {way, value} = folder;
  if (value && way !== 'own') p.set(way, way === 'sign' ? address(value) : value);
  history.replaceState(history.state, '', '?' + p);
}
addEventListener('pagehide', () => { if (later) writeAddress(); });

/* The symbols and the letters come when they are asked for, once. */
function load(what) {
  return held[what] ? Promise.resolve(held[what]) : load[what] ??= fetch(made[what], {signal: AbortSignal.timeout(WAIT)}).then(a => { if (!a.ok) throw new Error(a.status); return a.json(); }).then(d => held[what] = d).finally(() => { load[what] = undefined; });
}
let names = [], shown = 0;
function found() {
  const asked = plain($('find').value).split(' ').filter(Boolean), rank = ([name, [meaning]]) => {
    const title = ` ${plain(words(name))} `, about = ` ${plain(meaning)} `; let sum = title.length / 1000;
    for (const w of asked) { const hit = title === ` ${w} ` ? 0 : title.startsWith(` ${w} `) ? 1 : title.includes(` ${w} `) ? 2 : about.includes(` ${w} `) ? 3 : title.includes(` ${w}`) ? 4 : about.includes(` ${w}`) ? 5 : -1; if (hit < 0) return -1; sum += hit; }
    return sum;
  };
  const rows = Object.entries(held.signs.signs);
  names = asked.length ? rows.map(r => [rank(r), r[0]]).filter(r => r[0] >= 0).sort((a, b) => a[0] - b[0]).map(r => r[1]) : [...new Set([...folder.way === 'sign' ? [folder.value] : [], ...FIRST, ...rows.map(r => r[0])])];     // the chosen one is always among the first
  shown = 0; $('symbols').replaceChildren(); more();
  $('symbols-found').textContent = names.length ? `${names.length.toLocaleString('en')} ${names.length === 1 ? 'symbol' : 'symbols'}` : 'No symbol has that name. Try another word.';
}
function more() {
  const add = names.slice(shown, shown += BATCH);
  $('symbols').insertAdjacentHTML('beforeend', add.map(n => `<label class="pick" title="${words(n)}"><input type="radio" name="symbol" value="${n}"${folder.way === 'sign' && folder.value === n ? ' checked' : ''}><svg viewBox="0 0 20 20" width="30" height="30" fill="currentColor" aria-hidden="true">${held.signs.signs[n][2]}</svg><span class="sr">${words(n)}</span></label>`).join(''));
  $('more').hidden = shown >= names.length;
}
async function symbols() {
  $('again').hidden = true;
  if (!held.signs) $('symbols-found').textContent = 'The symbols are loading.';
  try { await load('signs'); found(); } catch { $('symbols-found').textContent = 'The symbols could not be loaded.'; $('again').hidden = false; }
}

const choose = (way, value) => { folder = {...folder, way, value}; for (const [name, kind] of [['face', 'face'], ['symbol', 'sign']]) all(`[name=${name}]`).forEach(i => i.checked = way === kind && i.value === value); show(); };
function open(way) {
  all('[name=way]').forEach(i => i.checked = i.value === way); all('[data-way]').forEach(p => p.hidden = p.dataset.way !== way);
  if (way === 'sign') symbols();
  if (way === 'text') load('letters').catch(() => {});
}
$('colours').addEventListener('change', e => { folder.colour = e.target.value; show(); });
$('faces').addEventListener('change', e => choose('face', e.target.value));
$('symbols').addEventListener('change', e => choose('sign', e.target.value));
document.querySelector('.way').addEventListener('change', e => open(e.target.value));
$('find').addEventListener('input', () => { if (held.signs) found(); });
$('more').addEventListener('click', () => { const at = shown; more(); $('symbols').children[at]?.querySelector('input').focus(); });
$('again').addEventListener('click', symbols);
let typed = 0;
async function write(text) {
  const now = ++typed, two = letters(text);
  if (!two) { if (folder.way === 'text') choose('face', ''); return; }
  try { await load('letters'); } catch { if (now === typed) $('text-says').textContent = 'The letters could not be loaded. Type them again.'; return; }
  if (now !== typed) return;
  $('text-says').textContent = two === text.trim().replace(/\s/g, '') ? '' : `A folder has room for two: ${two}`;
  if (!outlined(two)) { try { if (!written(two)) { $('text-says').textContent = 'Your browser has no picture for this letter.'; return; } } catch { $('text-says').textContent = 'Your browser cannot write this letter into a picture.'; return; } }
  choose('text', two);
}
$('text').addEventListener('input', e => { if (!e.isComposing) write(e.target.value); });
$('text').addEventListener('compositionend', e => write(e.target.value));

/* A picture of the visitor. The browser shows it as an image, in which no script runs and which loads nothing, and only its pixels go on. */
let picked = 0;
$('own').addEventListener('change', async e => {
  const file = e.target.files[0], now = ++picked;
  if (!file) return;     // the window was closed without a choice: everything stays
  const no = text => { if (now === picked) $('own-says').textContent = `${file.name}: ${text}`; };
  e.target.value = '';     // the same file can be chosen again
  if (file.size > 50e6) return no('this file is larger than 50 MB. Choose a smaller picture.');
  const url = URL.createObjectURL(file), image = new Image();
  try {
    await new Promise((done, stop) => { image.onload = done; image.onerror = stop; image.src = url; });
    const k = Math.min(1, 512 / Math.max(image.naturalWidth, image.naturalHeight)), side = n => Math.max(1, Math.round((n || 512) * (n ? k : 1)));
    const canvas = new OffscreenCanvas(side(image.naturalWidth), side(image.naturalHeight)), g = canvas.getContext('2d', {willReadFrequently: true});
    g.imageSmoothingQuality = 'high'; g.drawImage(image, 0, 0, canvas.width, canvas.height);
    const one = trimmed(canvas);
    if (now !== picked) return;     // another picture was chosen while this one was read
    if (!one) return no('there is nothing to see in this picture.');
    mine = one; $('own-away').hidden = false; $('own-says').textContent = `${file.name} is on your folder. It stays in your browser, so the address of this page cannot bring it back.`;
    choose('own', 'own');
  } catch { no('your browser cannot show this file as a picture.'); } finally { URL.revokeObjectURL(url); }
});
$('own-away').addEventListener('click', () => { picked++; mine = null; $('own-away').hidden = true; $('own-says').textContent = 'The picture is taken away.'; $('own').focus(); if (folder.way === 'own') choose('face', ''); });

/* The files. An ICO is a list of PNG pictures, as ico() in tools/website.py writes it. */
const png = async px => { const canvas = await painted(px), blob = await new Promise(done => canvas.toBlob(done, 'image/png')); if (!blob) throw new Error('no picture came'); return blob; };
/* Only the 256 is a PNG in an ICO: programs on the .NET Framework draw noise from a smaller one. The others are 32 bits a pixel from the bottom up, and a mask of what is clear. */
function bitmap(canvas) {
  const s = canvas.width, {data} = canvas.getContext('2d').getImageData(0, 0, s, s), row = Math.ceil(s / 32) * 4, whole = new Uint8Array(40 + 4 * s * s + row * s), head = new DataView(whole.buffer);
  head.setUint32(0, 40, true); head.setInt32(4, s, true); head.setInt32(8, 2 * s, true); head.setUint16(12, 1, true); head.setUint16(14, 32, true);
  for (let y = 0; y < s; y++) for (let x = 0; x < s; x++) {
    const from = 4 * (y * s + x), to = 40 + 4 * ((s - 1 - y) * s + x);
    whole[to] = data[from + 2]; whole[to + 1] = data[from + 1]; whole[to + 2] = data[from]; whole[to + 3] = data[from + 3];
    if (!data[from + 3]) whole[40 + 4 * s * s + (s - 1 - y) * row + (x >> 3)] |= 128 >> (x & 7);
  }
  return new Blob([whole]);
}
async function ico() {
  const pictures = []; for (const px of made.ico) pictures.push([px, px > 255 ? await png(px) : bitmap(await painted(px))]);
  const head = new DataView(new ArrayBuffer(6 + 16 * pictures.length)); let at = head.byteLength;
  head.setUint16(2, 1, true); head.setUint16(4, pictures.length, true);
  pictures.forEach(([px, {size}], i) => { const e = 6 + 16 * i; head.setUint8(e, px % 256); head.setUint8(e + 1, px % 256); head.setUint16(e + 4, 1, true); head.setUint16(e + 6, 32, true); head.setUint32(e + 8, size, true); head.setUint32(e + 12, at, true); at += size; });
  return new Blob([head, ...pictures.map(p => p[1])], {type: 'image/x-icon'});
}
$('files').addEventListener('click', async e => {
  const b = e.target.closest('[data-take]');
  if (!b || b.ariaDisabled === 'true') return;
  const [kind, size = ''] = b.dataset.take.split(' '), {file} = named(), end = `${size && '-' + size}.${kind}`;
  b.ariaDisabled = 'true'; $('took').textContent = '';
  try {
    const blob = kind === 'ico' ? await ico() : kind === 'png' ? await png(+size) : new Blob([drawing(size && '.' + size)], {type: 'image/svg+xml'}), url = URL.createObjectURL(blob);
    Object.assign(document.createElement('a'), {href: url, download: file + end}).click(); setTimeout(() => URL.revokeObjectURL(url), 60000);
    $('took').textContent = `${file + end} is made.`;
  } catch { $('took').textContent = `The browser could not make ${file + end}. Your folder is still here, try again.`; } finally { b.ariaDisabled = null; }
});

/* The folder of the address. What it does not know it leaves out, and says so. */
async function start() {
  const p = new URLSearchParams(location.search), way = ways.find(w => w !== 'own' && p.get(w)), asked = way && p.get(way).slice(0, 60);
  if (p.has('colour') || way) folder = {colour: Object.hasOwn(made.colours, p.get('colour')) ? p.get('colour') : 'yellow', way: 'face', value: ''};
  document.querySelector(`#colours [value=${folder.colour}]`).checked = true;
  for (const i of all('#colours img')) { const was = folder.colour; folder.colour = i.dataset.colour; i.src = 'data:image/svg+xml,' + encodeURIComponent(coloured(made.faces.closed.drawings[drawnFor(48 * devicePixelRatio)])); folder.colour = was; }
  if (way === 'face' && Object.hasOwn(made.faces, asked) && asked !== 'closed') folder.value = asked;
  const face = document.querySelector(`#faces [value="${folder.value}"]`); if (face) face.checked = true;
  $('bench').hidden = false;
  if (way === 'text') { $('text').value = letters(asked); open('text'); await show(true); return write($('text').value); }
  if (way === 'sign') {
    show(true); open('sign');
    try { await load('signs'); } catch { return; }
    const key = plain(asked).replaceAll(' ', ''), name = Object.keys(held.signs.signs).find(n => n.toLowerCase() === key);
    if (!name) { $('find').value = plain(asked); found(); $('says').textContent = 'No symbol has the name in this address.'; return; }
    choose('sign', name); return found();
  }
  return show(true);
}
/* Another zoom or another screen has other pixels. */
let seen = devicePixelRatio;
addEventListener('resize', () => { if (devicePixelRatio !== seen) { seen = devicePixelRatio; show(true); } });
start();
