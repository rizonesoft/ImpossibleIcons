/* The page that makes a folder, and the button that copies from the list. What a visitor chooses is what the page shows and what every
   file holds; an address and a picture of somebody else's can do nothing but fail. */
import {readFileSync} from 'node:fs';
import {join} from 'node:path';
import zlib from 'node:zlib';

const PIXEL = (side, paint) => {     // a PNG made here: paint(x, y) gives [r, g, b, a]
  const raw = Buffer.concat(Array.from({length: side}, (_, y) => Buffer.from([0, ...Array.from({length: side}, (_, x) => paint(x, y)).flat()])));
  const chunk = (kind, data) => { const b = Buffer.alloc(12 + data.length); b.writeUInt32BE(data.length); b.write(kind, 4); data.copy(b, 8); b.writeUInt32BE(zlib.crc32(b.subarray(4, 8 + data.length)), 8 + data.length); return b; };
  const head = Buffer.alloc(13); head.writeUInt32BE(side, 0); head.writeUInt32BE(side, 4); head.set([8, 6, 0, 0, 0], 8);
  return Buffer.concat([Buffer.from('89504e470d0a1a0a', 'hex'), chunk('IHDR', head), chunk('IDAT', zlib.deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]);
};
/* The pixels of a bitmap in an ICO, and none that its mask says otherwise of. */
const bitmap = (d, s) => { if (d.readUInt32LE(0) !== 40 || d.readInt32LE(4) !== s || d.readInt32LE(8) !== 2 * s || d.length !== 40 + 4 * s * s + Math.ceil(s / 32) * 4 * s) return () => [0, 0, 0, 0];
  return (x, y) => { const i = 40 + 4 * ((s - 1 - y) * s + x), hidden = d[40 + 4 * s * s + (s - 1 - y) * Math.ceil(s / 32) * 4 + (x >> 3)] >> 7 - (x & 7) & 1; return hidden === +!d[i + 3] ? [d[i + 2], d[i + 1], d[i], d[i + 3]] : [255, 0, 255, 255]; }; };
const file = (name, buffer, mimeType = 'image/png') => ({name, mimeType, buffer: Buffer.from(buffer)});
const PHOTO = file('photo.png', PIXEL(80, x => [220, 30 + x, 40, 255])), LOGO = file('logo.png', PIXEL(64, (x, y) => (x - 32) ** 2 + (y - 32) ** 2 < 600 ? [10, 120, 60, 255] : [0, 0, 0, 0]));

export default async function ({browser, engine, address, say, shots}) {
  const context = await browser.newContext({viewport: {width: 1280, height: 900}, acceptDownloads: true}), page = await context.newPage(), tell = text => say(`${engine}: /make/: ${text}`, context);
  const asked = []; page.on('request', r => { if (!/^(data|blob):/.test(r.url())) asked.push(r.url()); });
  page.on('pageerror', e => tell(e.message)); page.on('dialog', d => { tell(`a dialog opens: ${d.message()}`); d.dismiss(); });
  const shows = async (title, text) => page.waitForFunction(t => document.documentElement.dataset.shows === t, title, {timeout: 8000}).then(() => true, async () => { tell(`${text}: it shows "${await page.evaluate(() => document.documentElement.dataset.shows)}" and not "${title}"`); return false; });
  const to = (query, title, text) => page.goto(`${address}/make/${query}`, {waitUntil: 'load'}).then(() => shows(title, text));

  // From the first page, and from a folder of the set.
  await page.goto(address, {waitUntil: 'load'}); await page.click('.links a[href="/make/"]'); await shows('Blue folder with Favorites', 'the way from the first page');
  await page.goto(`${address}/icons/folder_music/`, {waitUntil: 'load'}); await page.click('.get a[href^="/make/"]'); await shows('Blue folder with Music', 'the way from a folder');

  // A yellow folder is the icon of the set, in every size.
  const far = await page.evaluate(async () => {
    const pixels = (from, s) => { const c = new OffscreenCanvas(s, s), g = c.getContext('2d'); g.drawImage(from, 0, 0); return g.getImageData(0, 0, s, s).data; }, bad = [];
    for (const face of Object.keys(made.faces)) for (const s of [16, 20, 24, 32, 48, 256]) {
      folder = {colour: 'yellow', way: 'face', value: face === 'closed' ? '' : face};
      const theirs = new Image(); theirs.src = `/png/${s}/folder_${face}.png`; await theirs.decode();
      const a = pixels(await painted(s), s), b = pixels(theirs, s); let sum = 0;
      for (let i = 0; i < a.length; i += 4) for (let j = 0; j < 4; j++) sum += Math.abs((j < 3 ? a[i + j] * a[i + 3] / 255 - b[i + j] * b[i + 3] / 255 : a[i + j] - b[i + j]));
      if (sum / a.length > 3) bad.push(`${face} at ${s}: ${(sum / a.length).toFixed(1)}`);
    }
    return bad;
  });
  if (far.length) tell(`a yellow folder is not the icon of the set: ${far.slice(0, 5)}`);

  // Every colour, by pointer and by key.
  await to('?colour=yellow', 'Yellow folder', 'a plain folder');
  await page.focus('#colours input:checked');
  for (const [i, title] of ['Orange', 'Red', 'Pink', 'Violet', 'Indigo', 'Blue', 'Cyan', 'Teal', 'Green', 'Brown', 'Grey'].entries()) {
    if (i % 2) await page.click(`#colours label:has-text("${title}")`); else await page.keyboard.press('ArrowRight');
    if (!await shows(`${title} folder`, 'a colour')) break;
    if (await page.textContent('#colour-name') !== title) tell('the name of the colour is another');
  }
  if (!await page.evaluate(() => { document.querySelector('#colours input:checked').focus(); return getComputedStyle(document.querySelector('#colours label:has(:checked)')).outlineStyle !== 'none'; })) tell('the focus on a colour is not to be seen');

  // The symbols: they come when they are asked for, a line that breaks is said, and the way on works.
  if (asked.some(u => u.includes('signs.json'))) tell('the symbols are loaded before anybody asks');
  await page.route('**/signs.json*', r => r.abort()); await page.click('.way label:has([value=sign])');
  await page.waitForSelector('#again', {state: 'visible', timeout: 6000}).catch(() => tell('symbols that do not come are not said'));
  await page.unroute('**/signs.json*'); await page.click('#again'); await page.waitForSelector('#symbols svg', {timeout: 8000}).catch(() => tell('a second try brings no symbols'));
  const many = () => page.locator('#symbols input').count();
  if (await many() !== 60) tell(`${await many()} symbols at first and not 60`);
  await page.click('#more'); if (await many() !== 120 || !await page.evaluate(() => [...document.querySelectorAll('#symbols input')].indexOf(document.activeElement) === 60)) tell('more symbols do not come, or the focus is lost');
  await page.fill('#find', 'zzzz'); if (await many() || !/No symbol/.test(await page.textContent('#symbols-found'))) tell('a search without a result does not say so');
  for (const [word, wanted] of Object.entries({heart: 'Heart', car: 'Car', camera: 'Camera', rocket: 'Rocket'})) { await page.fill('#find', word); const first = await page.getAttribute('#symbols input', 'value'); if (first !== wanted) tell(`"${word}" finds ${first} first`); }
  await page.fill('#find', 'heart'); await page.click('#symbols label'); await shows('Grey folder with Heart', 'a symbol');
  await page.waitForFunction(() => location.search === '?colour=grey&sign=heart', null, {timeout: 3000}).catch(() => tell(`the address is ${page.url()}`));

  // Every file of one folder is that folder: nine pictures in the ICO, four drawings, fourteen PNG files.
  const takes = await page.locator('[data-take]').evaluateAll(all => all.map(b => b.dataset.take));
  if (takes.join() !== 'ico,png 512,svg,svg 24,svg 20,svg 16,' + [16, 20, 24, 32, 40, 48, 60, 64, 72, 80, 96, 128, 256].map(s => `png ${s}`)) tell(`it offers ${takes}`);
  const take = async what => { const [came] = await Promise.all([page.waitForEvent('download', {timeout: 10000}).catch(() => null), page.click(`[data-take="${what}"]`)]); if (!came) { tell(`${what} does not come`); return null; } return {name: came.suggestedFilename(), data: readFileSync(await came.path())}; };
  /* How far a picture is from the folder that is chosen, and its size. */
  const beside = (data, type, px) => page.evaluate(async ([data, type, px]) => {
    const image = new Image(); image.src = `data:${type};base64,${data}`; await image.decode();
    const pixels = from => { const c = new OffscreenCanvas(px, px), g = c.getContext('2d'); g.drawImage(from, 0, 0, px, px); return g.getImageData(0, 0, px, px).data; }, a = pixels(image), b = pixels(await painted(px));
    let sum = 0, seen = 0; for (let i = 0; i < a.length; i++) { sum += Math.abs(a[i] - b[i]); seen += a[i]; }
    return {far: sum / a.length, seen, width: image.naturalWidth, height: image.naturalHeight};
  }, [data.toString('base64'), type, px]);
  const same = async (what, data, type, px, own = px) => { const is = await beside(data, type, px).catch(e => ({far: e.message})); if (!(is.far < 1.5) || !is.seen || is.width !== own || is.height !== own) tell(`${what} is not the folder: ${JSON.stringify(is)}`); };
  const every = async (start, wanted) => {
    await page.evaluate(() => { document.querySelector('.take .get details').open = true; });
    for (const [i, what] of takes.entries()) {
      if (i % 8 === 7) await page.waitForTimeout(1100);     // Chromium takes ten downloads in a second and drops the next
      const got = await take(what); if (!got) continue;
      const [kind, size = ''] = what.split(' '); if (got.name !== `${start}${size && '-' + size}.${kind}`) tell(`${what} is called ${got.name}`);
      if (kind === 'png') await same(what, got.data, 'image/png', +size);
      if (kind === 'svg') {
        const text = got.data.toString(); await same(what, got.data, 'image/svg+xml', +size || 48, 48);
        if (/<script|<foreignObject|\son\w+=|palette:|currentColor|undefined|NaN/i.test(text) || [...text.matchAll(/(?:href|url)[=(]"?([^")]*)/g)].some(m => !/^(#|data:image\/png;base64,)/.test(m[1]))) tell(`${what} asks for something or can do something`);
      }
      if (kind === 'ico') {
        const n = got.data.readUInt16LE(4), sizes = []; let end = 6 + 16 * n;
        for (let e = 6; e < 6 + 16 * n; e += 16) { const px = got.data[e] || 256, long = got.data.readUInt32LE(e + 8), at = got.data.readUInt32LE(e + 12); sizes.push(px); if (at !== end) tell('the pictures of the ICO overlap'); end = at + long; const part = got.data.subarray(at, end); if ((part.readUInt32BE(0) === 0x89504e47) !== (px === 256)) tell(`the ${px} of the ICO has the wrong form`); await same(`the ${px} of the ICO`, px === 256 ? part : PIXEL(px, bitmap(part, px)), 'image/png', px); }
        if (sizes.join() !== wanted || end !== got.data.length) tell(`the ICO holds ${sizes}`);
      }
    }
  };
  await every('folder-grey-heart', '16,20,24,32,40,48,64,128,256');

  // An address opens the folder that it was taken from, in each way; what nobody knows is left out and can do nothing.
  for (const [query, title] of Object.entries({'?colour=violet&sign=heart': 'Violet folder with Heart', '?sign=HEART-BROKEN&colour=red': 'Red folder with Heart Broken', '?colour=teal&face=games': 'Teal folder with Games', '?colour=pink&text=AB': 'Pink folder with the letters AB', '?text=%C3%A9': 'Yellow folder with the letters é',
    '?colour=green': 'Green folder', '?colour=mauve&face=closed': 'Yellow folder', '?colour=__proto__&face=constructor': 'Yellow folder', '?colour=red&sign=%3Cimg%20src%3Dx%20onerror%3Dalert(1)%3E': 'Red folder', '?colour=red&sign=toString': 'Red folder', '?face=music&sign=heart&text=Q': 'Yellow folder with Music', ['?text=' + 'x'.repeat(5000)]: 'Yellow folder with the letters xx'})) {
    if (!await to(query, title, query.slice(0, 60))) continue;
    if (query.startsWith('?colour=red&sign=%')) await page.waitForSelector('#symbols-found:has-text("No symbol")', {timeout: 6000}).catch(() => tell('a symbol that is not known is not said'));
    if (/^\?colour=(violet|teal|pink)/.test(query)) { await page.reload({waitUntil: 'load'}); await shows(title, 'after loading again ' + query); }
  }
  await to('?colour=blue&text=%3Cb', 'Blue folder with the letters <b', 'letters that are signs of a page');
  if (await page.evaluate(() => new DOMParser().parseFromString(drawing(''), 'image/svg+xml').querySelector('parsererror, b'))) tell('letters break the drawing');

  // Letters.
  await page.fill('#text', 'gÅ'); await shows('Blue folder with the letters gÅ', 'letters with a tail and a ring');
  await page.fill('#text', 'ABC'); await shows('Blue folder with the letters AB', 'three letters'); if (!/room for two/.test(await page.textContent('#text-says'))) tell('that a third letter is left out is not said');
  await page.fill('#text', '\u5bb6'); if (await shows('Blue folder with the letters \u5bb6', 'a letter that the font does not have')) { const got = await take('svg'); if (got && !got.data.includes('data:image/png')) tell('a letter that the font does not have is not in the drawing'); }
  await page.fill('#text', ' '); await shows('Blue folder', 'no letters');

  // A picture of one's own never leaves the page, and what is none is refused while the folder stays.
  await page.click('.way label:has([value=own])'); const before = asked.length, own = f => page.setInputFiles('#own', f), says = text => page.waitForFunction(t => document.getElementById('own-says').textContent.includes(t), text, {timeout: 8000}).catch(async () => tell(`about a picture it says "${await page.textContent('#own-says')}" and not "${text}"`));
  await own(LOGO); await shows('Blue folder with your picture', 'a picture');
  await own(file('half.png', PHOTO.buffer.subarray(0, 60))); await says('half.png');     // a browser may show the half that it has, which is nothing
  for (const bad of [file('page.png', '<!doctype html><script>alert(1)</script>'), file('code.png', 'alert(1)', 'text/javascript')]) { await own(bad); await says(`${bad.name}: your browser cannot show`); }
  await own(file('empty.png', PIXEL(20, () => [0, 0, 0, 0]))); await says('nothing to see');
  if (await page.evaluate(() => document.documentElement.dataset.shows) !== 'Blue folder with your picture') tell('a file that is no picture takes the folder away');
  await own(file('drawing.svg', `<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40"><script>alert(1)</script><image href="${address}/silk-light.jpg?asked" width="40" height="40"/><rect width="40" height="40" fill="#c03" onclick="alert(1)"/></svg>`, 'image/svg+xml')); await says('drawing.svg is on your folder');
  await page.evaluate(() => { const real = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, 'src'); let first = true; Object.defineProperty(HTMLImageElement.prototype, 'src', {configurable: true, get: real.get, set(v) { if (first) { first = false; setTimeout(() => real.set.call(this, v), 700); } else real.set.call(this, v); }}); });
  await own(LOGO); await own(PHOTO); await says('photo.png is on'); await page.waitForTimeout(900); await says('photo.png is on');     // the slower one was chosen first
  await every('folder-blue-picture', '16,20,24,32,40,48,64,128,256');
  if (await page.evaluate(() => { const g = document.querySelector('.big canvas').getContext('2d'), k = g.canvas.width / 48, at = (x, y) => [...g.getImageData(x * k, y * k, 1, 1).data]; return at(24, 28).join() === at(24, 38.9).join() || at(24, 28)[0] < 180; })) tell('a photo is not on the folder');
  if (asked.length !== before) tell(`while a picture was chosen and taken the page asked for ${asked.slice(before)}`);
  if (/own|picture/.test(page.url())) tell('the address names the picture');
  await page.click('#own-away'); await shows('Blue folder', 'the picture taken away');

  // A file that cannot be made is said, and the folder stays.
  await page.evaluate(() => { HTMLCanvasElement.prototype.toBlob = done => done(null); }); await page.click('[data-take=ico]');
  await page.waitForSelector('#took:has-text("could not make folder-blue.ico")', {timeout: 6000}).catch(() => tell('an ICO that cannot be made is not said'));
  await context.close();

  // On a phone the folder comes first and stays while a sign is chosen; the files come last. In a theme with few colours what is chosen has a line around it.
  const phone = await browser.newContext({viewport: {width: 390, height: 844}, hasTouch: true, ...engine === 'chromium' ? {forcedColors: 'active'} : {}}), small = await phone.newPage();
  await small.goto(`${address}/make/?colour=teal&sign=heart`, {waitUntil: 'load'}); await small.waitForSelector('#symbols svg', {timeout: 8000}).catch(() => {});
  if (!await small.evaluate(() => { const top = s => document.querySelector(s).getBoundingClientRect().top; const right = top('.shown .big') < top('.shown .true') && top('.shown .true') < top('.choices') && top('.choices') < top('.take'); scrollTo(0, document.querySelector('#symbols').getBoundingClientRect().top + scrollY); const at = top('.shown .big'); return right && at >= 0 && at < 40; })) say(`${engine}: /make/ on a phone: the folder is not first, or it does not stay`, phone);
  if (engine === 'chromium' && await small.evaluate(() => getComputedStyle(document.querySelector('#colours label:has(:checked)')).outlineStyle) === 'none') say(`${engine}: /make/ with few colours: what is chosen is not to be seen`, phone);
  await phone.close();
  const plain = await browser.newContext({javaScriptEnabled: false}), still = await plain.newPage();
  await still.goto(`${address}/make/`); if (!await still.locator('noscript a, .told a').first().isVisible() || await still.locator('#bench').isVisible()) say(`${engine}: /make/ without scripts does not say so`, plain);
  await plain.close();

  await copies({browser, engine, address, say});
  if (shots && engine === 'chromium') { const one = await browser.newContext({viewport: {width: 1280, height: 900}}), p = await one.newPage(); await p.goto(`${address}/make/?colour=violet&sign=heart`, {waitUntil: 'networkidle'}); await p.screenshot({path: join(shots, 'make.png')}); await one.close(); }
}

/* The one button of the list, and the code for React and Vue on a page and in the panel. */
async function copies({browser, engine, address, say}) {
  const context = await browser.newContext({viewport: {width: 1280, height: 900}}), tell = text => say(`${engine}: copying: ${text}`, context), page = await context.newPage();
  await page.addInitScript(() => { window.copied = []; Object.defineProperty(navigator, 'clipboard', {configurable: true, value: {writeText: async t => { if (window.refuse) throw new Error('no'); copied.push(t); }}}); });
  const text = path => page.request.get(address + path).then(r => r.text()), last = () => page.evaluate(() => copied.at(-1)), until = (what, why) => page.waitForFunction(what, null, {timeout: 6000}).catch(() => tell(why));
  await page.goto(address, {waitUntil: 'load'});
  await page.hover('#grid [data-name=mail]'); await page.click('#quick'); await until(() => document.querySelector('#copied + .said p')?.textContent === 'Mail is copied as SVG.', 'one press on the button of the list is not said');
  if (await last() !== await text('/svg/mail.svg') || await page.evaluate(() => document.getElementById('panel').open)) tell('one press does not copy the drawing, or opens the panel');
  await page.keyboard.press('Escape'); if (await page.locator('#copied + .said').count()) tell('Escape does not take the words away');
  if (engine !== 'webkit') {     // Safari goes to a link by Tab only when its user has asked for that
    await page.focus('#q'); await page.focus('#grid [data-name=music]'); await page.keyboard.press('Shift'); await page.keyboard.press('Tab');
    if (await page.evaluate(() => document.activeElement.id + document.activeElement.getAttribute('aria-label')) !== 'quickCopy Music as SVG') tell(`Tab after an icon leads to ${await page.evaluate(() => document.activeElement.outerHTML.slice(0, 80))}`);
    await page.keyboard.press('Enter'); await until(() => document.querySelector('#copied + .said p')?.textContent === 'Music is copied as SVG.', 'Enter on the button is not said'); if (await last() !== await text('/svg/music.svg')) tell('Enter on the button does not copy');
    await page.keyboard.press('Tab'); if (!await page.evaluate(() => document.activeElement.matches('#grid a'))) tell('Tab after the button does not lead to the next icon');
  }
  await page.fill('#q', 'mail'); if (await page.isVisible('#quick')) tell('the button stays when its icon is gone');
  await page.evaluate(() => { window.refuse = true; }); await page.hover('#grid [data-name=mail]'); await page.click('#quick');
  await until(() => document.querySelector('#copied + .said textarea')?.value.startsWith('<svg'), 'a browser that refuses the clipboard leaves no text to copy'); await page.evaluate(() => { window.refuse = false; });
  await page.route('**/svg/mail.svg', r => r.fulfill({contentType: 'image/svg+xml', body: '<svg/>'})); const before = await page.evaluate(() => copied.length);
  await page.hover('#grid [data-name=mail]'); await page.click('#quick'); await until(() => /could not be loaded/.test(document.querySelector('#copied + .said p')?.textContent), 'another drawing in its place is not said'); if (await page.evaluate(() => copied.length) !== before) tell('another drawing in its place is copied');
  await page.unroute('**/svg/mail.svg');
  for (const place of ['/icons/mail/', '/#mail']) {
    await page.goto('about:blank'); await page.goto(address + place, {waitUntil: 'load'}); await page.waitForSelector('.icon .get', {timeout: 6000}).catch(() => tell(`${place} does not open`));
    for (const path of ['/code/mail.jsx', '/code/mail.vue']) { const had = await page.evaluate(() => copied.length); await page.click(`.icon [data-copy="${path}"]`); await page.waitForFunction(n => copied.length > n, had, {timeout: 6000}).catch(() => {}); if (await last() !== await text(path)) tell(`${path} is not copied on ${place}`); }
  }
  await context.close();
  const phone = await browser.newContext({viewport: {width: 390, height: 844}, hasTouch: true, ...engine === 'firefox' ? {} : {isMobile: true}}), one = await phone.newPage();
  await one.goto(address, {waitUntil: 'load'}); await one.tap('#grid [data-name=file_explorer]').catch(() => one.locator('#grid a').first().tap());
  await one.waitForSelector('#panel[open] .icon', {timeout: 6000}).catch(() => say(`${engine}: a finger on an icon does not open the panel`, phone));
  await phone.close();
}
