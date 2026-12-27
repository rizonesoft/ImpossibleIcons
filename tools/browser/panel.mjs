/* The panel and the copy buttons when the line is slow, breaks or answers with something else, and what a visitor is told. */
import {createHash} from 'node:crypto';
import {readFile} from 'node:fs/promises';
import {join} from 'node:path';
const later = ms => new Promise(done => setTimeout(done, ms));

async function states({browser, engine, address, say}) {
  const context = await browser.newContext({viewport: {width: 1280, height: 900}}), page = await context.newPage(), tell = text => say(text, context);
  page.on('pageerror', e => tell(`${engine}: ${e.message}`));
  const until = (what, text, given) => page.waitForFunction(what, given, {timeout: 6000}).then(() => true, () => tell(`${engine}: ${text}`));
  const name = () => page.textContent('#panel .name', {timeout: 5000}).catch(() => '');
  const shows = (title, text) => until(t => document.querySelector('#panel .name')?.textContent === t, text, title);
  const failed = text => until(() => /could not be loaded/.test(document.querySelector('#panel .told')?.textContent) && document.querySelector('#panel .told + .do a')?.getAttribute('href') === '/icons/mail/', text);
  const cell = id => page.click(`#grid [data-name="${id}"]`), titles = {};
  await page.goto(address, {waitUntil: 'load'}); const order = await page.locator('#grid a').evaluateAll(all => all.map(a => a.dataset.name));
  for (const id of ['mail', 'music', 'settings']) titles[id] = await page.textContent(`#grid [data-name="${id}"] span`);

  // Held back: it says so. Broken, refused or another page: the way on, and the next press works.
  let free; const held = new Promise(done => free = done);
  await page.route('**/icons/mail/', async r => { await held; await r.continue().catch(() => {}); });
  await cell('mail');
  await until(() => /is loading/.test(document.querySelector('#panel .told')?.textContent), 'an icon that is slow does not say that it loads');
  if (await page.locator('#panel [role=status]').count() !== 1 || await page.locator('#panel[aria-busy]').count()) tell(`${engine}: that it loads is not read out`);
  free(); await shows(titles.mail, 'an icon that is slow does not come'); await page.unroute('**/icons/mail/');
  const other = await browser.newContext(), clock = await other.newPage(), stands_ = () => clock.evaluate(() => document.querySelector('#panel [role=status]')?.textContent ?? '');
  await clock.clock.install(); await clock.goto(address, {waitUntil: 'load'}); await clock.clock.pauseAt(new Date(Date.now() + 3600000));     // its time goes on only by hand
  await clock.route('**/icons/mail/', () => {}); await clock.click('#grid [data-name="mail"]');
  for (const [ms, wanted] of [[150, ''], [100, `${titles.mail} is loading.`], [14700, `${titles.mail} is loading.`], [100, `${titles.mail} could not be loaded.`]]) {
    await clock.clock.runFor(ms); if (wanted.includes('not be')) await clock.waitForSelector('#panel .do', {timeout: 6000}).catch(() => {});
    if (await stands_() !== wanted) say(`${engine}: an answer that never comes: "${await stands_()}" and not "${wanted}"`, other);
  }
  await other.close();
  const [mail, music] = await Promise.all(['mail', 'music'].map(async id => (await page.request.get(`${address}/icons/${id}/`)).text()));
  for (const [what, answer] of Object.entries({'a broken line': r => r.abort(), 'a refusal': r => r.fulfill({status: 503, contentType: 'text/html', body: mail}), 'half a page': r => r.fulfill({contentType: 'text/html', body: mail.slice(0, mail.indexOf('In a page'))}), 'no page of an icon': r => r.fulfill({contentType: 'text/html', body: '<p>Sign in'}), 'the page of another icon': r => r.fulfill({contentType: 'text/html', body: music})})) {
    await page.keyboard.press('Escape');
    await page.route('**/icons/mail/', answer); await cell('mail'); await failed(`${what} is not said`); await page.unroute('**/icons/mail/');
    await page.click('#panel .told + .do button'); await shows(titles.mail, `after ${what} a second try does not work`);
  }
  await page.keyboard.press('Escape');

  // The icon before still stands there for a moment: no press and no key takes its file for the new one.
  await cell('mail'); await shows(titles.mail, 'an icon does not come');
  await page.route('**/icons/music/', async r => { await later(1500); await r.continue().catch(() => {}); });
  if (!await page.evaluate(async () => {
    await Promise.all(document.getAnimations().map(a => a.finished.catch(() => {}))); document.querySelector('#shown .get a').scrollIntoView({block: 'center'});
    const link = document.querySelector('#shown .get a'), box = link.getBoundingClientRect(), there = () => document.elementFromPoint(box.x + box.width / 2, box.y + box.height / 2)?.closest('#shown a');
    link.focus();
    if (there() !== link || document.activeElement !== link) return false;     // until now a press and a key reach it
    openIcon('music');
    return document.querySelector('#shown .get a') === link && !there() && document.activeElement.closest('#panel') && !document.activeElement.closest('#shown');
  })) tell(`${engine}: the file of the icon before is taken for the new one`);
  await shows(titles.music, 'an icon after another does not come'); await page.unroute('**/icons/music/');
  if (await page.evaluate(() => document.getElementById('shown').inert)) tell(`${engine}: an icon that came cannot be used`);
  await page.keyboard.press('Escape');

  // A, B and A again, answered in the wrong order: the last press counts. Closed while it loads: it stays closed and empty.
  let calls = 0, others = 0;
  await page.route('**/icons/mail/', async r => { const first = !calls++; await later(first ? 900 : 100); await (first ? r.fulfill({contentType: 'text/html', body: music}) : r.continue()).catch(() => {}); });
  await page.route('**/icons/music/', async r => { others++; await later(500); await r.continue().catch(() => {}); });
  const sent = async there => { for (let n = 0; n < 200 && !there(); n++) await later(10); if (!there()) tell(`${engine}: a press asks for nothing`); };     // Firefox drops a request that is taken back before it left
  await page.evaluate(() => { openIcon('mail'); }); await sent(() => calls === 1);
  await page.evaluate(() => { openIcon('music'); }); await sent(() => others === 1);
  await page.evaluate(() => { openIcon('mail'); });     // without waiting for its answer, like a press
  await shows(titles.mail, 'of three quick presses the last does not come');
  await later(1300);     // the older answers are in by now
  const stands = await name(); if (stands !== titles.mail) tell(`${engine}: an older answer takes the place of the last one: ${stands}`);
  await page.evaluate(() => { document.getElementById('panel').close(); openIcon('settings'); });     // closed and opened in one moment
  await shows(titles.settings, 'an icon that is opened right after closing does not come');
  await until(() => location.hash === '#settings', 'closing takes the address of the icon after it');
  await page.keyboard.press('Escape'); await cell('music'); await page.keyboard.press('Escape'); await later(900);
  if (await page.evaluate(() => document.getElementById('panel').open || document.getElementById('shown').childElementCount || location.hash)) tell(`${engine}: an icon that was closed while it loaded comes back`);
  await page.unroute('**/icons/mail/'); await page.unroute('**/icons/music/');

  // An address whose icon is not among the shown: it opens, both arrows lead on, and the focus ends on something that is there.
  await page.goto(address + '/?q=folder&in=files&size=32&on=dark#folder_music', {waitUntil: 'load'});
  await shows('Music Folder', 'an address whose icon is not shown does not open it');
  const opened = id => until(i => location.hash === '#' + i && document.querySelector('#shown .get a')?.getAttribute('href') === `/ico/${i}.ico`, `${id} does not come when an arrow leads there`, id);
  let at = order.indexOf('folder_music');
  for (const [button, by] of [['#next', 1], ['#next', 1], ['#prev', -1]]) { await page.click(button); await opened(order[at += by]); }
  await page.keyboard.press('Escape');
  await until(() => !document.getElementById('panel').open && document.activeElement !== document.body && document.activeElement.checkVisibility(), 'after closing the focus is nowhere');
  await until(() => !location.hash && location.search === '?q=folder&in=files&size=32&on=dark', 'the address lost its view');
  await page.goto(address + '/?in=files#mail', {waitUntil: 'load'}); await shows(titles.mail, 'an address whose icon is of another category does not open it'); await page.keyboard.press('Escape');
  await until(() => !document.getElementById('panel').open && document.activeElement.id === 'q', 'after closing an icon that is not shown the focus is not in the search');
  await page.goto(`${address}/?q=#${order[0]}`, {waitUntil: 'load'}); await opened(order[0]);
  await page.click('#prev'); await opened(order.at(-1)); await page.click('#next'); await opened(order[0]);     // from one end to the other
  await context.close();
}

async function copying({browser, engine, address, say}) {
  const context = await browser.newContext({viewport: {width: 1280, height: 900}}), page = await context.newPage(), tell = text => say(text, context);
  page.on('pageerror', e => tell(`${engine}: ${e.message}`));
  if (engine === 'chromium') await context.grantPermissions(['clipboard-read', 'clipboard-write']);
  const until = (what, text, given) => page.waitForFunction(what, given, {timeout: 6000}).then(() => true, () => tell(`${engine}: ${text}`));
  // Copying: done, refused with the text to take by hand, not loaded, and a second try. In the panel and on the page.
  const [drawing, another] = await Promise.all(['mail', 'music'].map(async n => (await page.request.get(`${address}/svg/${n}.svg`)).text()));
  const said = (text, what) => until(t => [...document.querySelectorAll('.said [role=status]')].some(l => l.checkVisibility() && l.textContent.startsWith(t)), what, text);
  const clip = refuse => page.evaluate(no => { window.took = null; Object.defineProperty(navigator, 'clipboard', {configurable: true, value: {writeText: async t => { if (no) throw new Error('refused'); window.took = t; }}}); }, refuse);
  for (const place of ['/icons/mail/', '/#mail']) {
    await page.goto('about:blank'); await page.goto(address + place, {waitUntil: 'load'}); await page.waitForSelector('.icon .get [data-copy]', {timeout: 6000});
    const svg = '.icon .get [data-copy]', code = '.icon .snip [data-copy]', html = await page.textContent('.icon .snip code');
    if (engine === 'chromium') {     // the real clipboard, which the others show to no script
      await page.click(svg); await said('Copied', `${place}: a copy does not say so`);
      if (await page.evaluate(() => navigator.clipboard.readText()) !== drawing) tell(`${engine}: ${place}: the clipboard does not hold the drawing`);
      await page.click(code); await page.waitForFunction(async t => await navigator.clipboard.readText() === t, html, {timeout: 6000}).catch(() => tell(`${engine}: ${place}: the clipboard does not hold the code`));
      if (await page.locator('.said').count() !== 1) tell(`${engine}: ${place}: two copies say that they are the one`);
    }
    await clip(false);
    for (const [button, wanted] of [[svg, drawing], [code, html]]) { await page.click(button); await until(t => window.took === t, `${place}: ${button} does not copy what it says`, wanted); }
    await clip(true); await page.click(code); await said('The browser does not let', `${place}: a refused copy is not said`);
    if (await page.evaluate(() => { const a = document.activeElement; return a.tagName === 'TEXTAREA' && a.value.slice(a.selectionStart, a.selectionEnd); }) !== html) tell(`${engine}: ${place}: the text is not selected to copy by hand`);
    await clip(false); await page.route('**/svg/mail.svg', r => r.abort()); await page.click(svg); await said('The file could not be loaded', `${place}: a drawing that does not come is not said`);
    await page.unroute('**/svg/mail.svg'); await page.click(svg); await said('Copied', `${place}: a second try does not copy`);
    // Half a drawing, a broken one, another icon's and another page never reach the clipboard.
    for (const body of [drawing.slice(0, -20), drawing.replace('</', '<'), another, '<!doctype html><p>Sign in']) {
      await clip(false); await page.route('**/svg/mail.svg', r => r.fulfill({contentType: 'image/svg+xml', body})); await page.click(svg); await said('The file could not be loaded', `${place}: a drawing that is none is not said`);
      if (await page.evaluate(() => window.took) !== null) tell(`${engine}: ${place}: what is no drawing is copied`);
      await page.unroute('**/svg/mail.svg');
    }
    // A drawing on its way: what the copy before said is gone at once, and that it loads is said.
    await clip(false); await page.click(code); await said('Copied', `${place}: a copy does not say so`);
    let come; const held = new Promise(done => { come = done; });
    await page.route('**/svg/mail.svg', async r => { await held; await r.continue().catch(() => {}); }); await page.click(svg);
    if (await page.evaluate(() => [...document.querySelectorAll('.said')].some(l => l.textContent.startsWith('Copied')))) tell(`${engine}: ${place}: a copy on its way says that it is done`);
    await said('The drawing is loading', `${place}: a slow drawing does not say that it loads`); come(); await said('Copied', `${place}: a slow drawing is not copied`); await page.unroute('**/svg/mail.svg');
    // A slow drawing, and the code asked for after it: the code stays, and nothing more is said.
    let asks = 0;
    let go; const free = new Promise(done => { go = done; });
    await page.route('**/svg/mail.svg', async r => { asks++; await free; await r.continue().catch(() => {}); });
    await page.click(svg); await said('The drawing is loading', `${place}: a slow drawing does not say that it loads`);     // that line moves the buttons below it
    await page.click(code); await until(t => window.took === t, `${place}: a copy waits for the one before`, html);
    const past = r => r.url().endsWith('/svg/mail.svg'), done = Promise.race([page.waitForEvent('requestfinished', past), page.waitForEvent('requestfailed', past), later(900)]);
    go(); await done; await later(150);
    if (await page.evaluate(() => window.took) !== html) tell(`${engine}: ${place}: an older copy takes the place of the last one`);
    if (place === '/#mail') {     // another icon is asked for, and the old one still stands there: its drawing is not copied
      asks = 0; await clip(false); await page.route('**/icons/music/', async r => { await later(1500); await r.continue().catch(() => {}); });
      await page.unroute('**/svg/mail.svg'); let send; const asked = new Promise(r => { send = r; }); await page.route('**/svg/mail.svg', async r => { asks++; await asked; await r.continue().catch(() => {}); });
      await page.click(svg); for (let n = 0; n < 200 && !asks; n++) await later(5);
      // The drawing comes after the other icon was asked for, however slow this computer is: it is over when it has come whole, or when the page gave it up.
      const mine = r => r.url().endsWith('/svg/mail.svg'), over = Promise.race([page.waitForEvent('requestfinished', mine), page.waitForEvent('requestfailed', mine)]);
      await page.evaluate(() => { openIcon('music'); }); send(); await over; await later(150);
      if (await page.evaluate(() => window.took) !== null) tell(`${engine}: the drawing of the icon before is copied`);
      await page.unroute('**/icons/music/'); await page.evaluate(() => { openIcon('mail'); }); await page.waitForSelector('#own[href="/icons/mail/"]'); await page.waitForSelector(svg);
      await page.unroute('**/svg/mail.svg'); await page.route('**/svg/mail.svg', async r => { asks++; await later(600); await r.continue().catch(() => {}); });
      // closed while a drawing is on its way: nothing is copied
      asks = 0; await clip(false); await page.click(svg); for (let n = 0; n < 200 && !asks; n++) await later(10);
      await page.keyboard.press('Escape'); await later(900);
      if (await page.evaluate(() => window.took) !== null) tell(`${engine}: a closed panel copies`);
    }
    await page.unroute('**/svg/mail.svg');
  }
  await context.close();
}

async function choices({browser, engine, address, say}) {
  // What stays when the storage refuses, and the choice of light or dark after a reload.
  for (const refuses of [false, true]) {
    const other = await browser.newContext({viewport: {width: 1280, height: 900}, colorScheme: 'light'}), one = await other.newPage(), tell = text => say(text, other);
    one.on('pageerror', e => tell(`${engine}: ${refuses ? 'without storage: ' : ''}${e.message}`));
    if (refuses) await one.addInitScript(() => Object.defineProperty(window, 'localStorage', {get() { throw new DOMException('no', 'SecurityError'); }}));
    await one.goto(address, {waitUntil: 'load'}); await one.click('#theme');
    const dark = () => one.evaluate(() => getComputedStyle(document.documentElement).colorScheme);
    if (await dark() !== 'dark') tell(`${engine}: the button does not make it dark${refuses ? ' without storage' : ''}`);
    await one.reload({waitUntil: 'load'});
    if (await dark() !== (refuses ? 'light' : 'dark')) tell(`${engine}: a reload forgets the choice of light or dark`);
    // The key for the search, the chips with their counts, each step of the slider with the drawing made for it.
    await one.keyboard.press('/');
    if (await one.evaluate(() => document.activeElement.id) !== 'q' || await one.inputValue('#q')) tell(`${engine}: / does not lead to the search`);
    if (!refuses) {
      for (const chip of await one.locator('.chips button').all()) {
        await chip.click(); const count = +await chip.locator('small').textContent(), there = await one.locator('#grid a').count();
        if (count !== there || !(await one.textContent('#found')).startsWith(`${count} `)) tell(`${engine}: a category says ${count} and shows ${there}`);
      }
      const grounds = new Set();
      for (const on of ['light', 'dark', 'silk', 'black', 'white', 'page']) { await one.click(`.ground label:has([value=${on}])`); grounds.add(await one.evaluate(() => { const s = getComputedStyle(document.getElementById('grid')); return s.backgroundColor + s.backgroundImage; })); await one.waitForFunction(g => new URLSearchParams(location.search).get('on') === g, on === 'page' ? null : on, {timeout: 5000}).catch(() => tell(`${engine}: the address does not name the ground ${on}`)); }
      if (grounds.size !== 6) tell(`${engine}: there are ${grounds.size} grounds and not six`);
      await one.goto(address + '/?in=folders&size=64&on=light', {waitUntil: 'load'});
      const back = await one.evaluate(() => [document.querySelector('.chips [aria-pressed=true]').dataset.in, document.getElementById('px').textContent, document.querySelector('[name=ground]:checked').value, document.getElementById('grid').dataset.ground, document.querySelector('#grid img').clientWidth].join());
      if (back !== 'folders,64 px,light,light,64') tell(`${engine}: an address brings back ${back}`);
      await one.click('.chips [data-in=""]'); await one.focus('#size'); await one.keyboard.press('Home');
      const steps = await one.evaluate(() => JSON.parse(document.getElementById('grid').dataset.sizes));
      if (steps.join() !== '16,20,24,32,40,48,60,64,72,80,96,128,256') tell(`${engine}: the slider has ${steps}`);
      for (const s of steps) {
        await one.waitForFunction(n => { const i = document.querySelector('#grid img'); return i.complete && i.currentSrc.includes(`/png/${n}/`) && i.naturalWidth === n && i.clientWidth === n; }, s, {timeout: 6000}).catch(() => tell(`${engine}: the step ${s} does not show the drawing for ${s}`));
        await one.keyboard.press('ArrowRight');
      }
    }
    await other.close();
  }
}

async function pictures({browser, engine, address, say, shots}) {
  // Without scripts every icon has its page and its files.
  const plain = await browser.newContext({javaScriptEnabled: false}), still = await plain.newPage(), tell = text => say(text, plain);
  await still.goto(address, {waitUntil: 'load'}); await still.click('#grid [data-name="mail"]');
  if (await still.locator('[data-copy]:visible').count()) tell(`${engine}: without scripts there is a button that does nothing`);
  if (new URL(still.url()).pathname !== '/icons/mail/') tell(`${engine}: without scripts an icon does not lead to its page`);
  const files = (await (await still.request.get(address + '/site.json')).json()).files;
  for (const [name, least] of [['mail', 18], ['folder_music', 31]]) {     // one that keeps its icon in high contrast, and one with files for that
    await still.goto(`${address}/icons/${name}/`, {waitUntil: 'load'});
    const wanted = Object.keys(files).filter(f => new RegExp(`^(ico|svg|png/\\d+|contrast/.*|download/contrast)/${name}\\.(.*)$`).test(f)).map(f => `${address}/${f}`).sort();
    const led = (await still.locator('.get a[download]').evaluateAll(all => all.map(a => a.href))).sort();     // where a press leads, as the browser sees it
    if (wanted.length < least || wanted.join() !== led.join()) tell(`${engine}: without scripts the page of ${name} leads to ${led} and not to ${wanted}`);
    const seen = await still.locator('.true img').evaluateAll(all => all.map(i => [i.width, i.closest('.clear') ? i.closest('[data-ground]').dataset.ground : '', i.naturalWidth && i.naturalHeight ? new URL(i.currentSrc).pathname : 'a picture that is none']));     // the page has loaded, so each is there; a promise is never kept without scripts
    for (const [size, on, got] of seen) if (got !== wants(name, size, 1, on)) tell(`${engine}: without scripts the page of ${name} shows ${got} for ${size}${on && ' on ' + on}`);
    if (seen.filter(([, on]) => on).length !== (name === 'mail' ? 0 : 8)) tell(`${engine}: without scripts the page of ${name} shows ${seen.length} pictures`);
    for (const file of led) {
      const answer = await still.request.get(file);
      if (!answer.ok() || createHash('sha256').update(await answer.body()).digest('hex') !== files[new URL(file).pathname.slice(1)]) tell(`${engine}: without scripts ${file} is not there or is another file`);
    }
  }
  await plain.close();

  // The open panel on a phone and on a desk, by day and by night: its buttons stay while it scrolls, and what it leads to is right.
  if (engine !== 'chromium') return;
  for (const width of [390, 1280]) for (const theme of ['light', 'dark']) {
    const other = await browser.newContext({viewport: {width, height: 900}, colorScheme: theme}), one = await other.newPage(), tell = text => say(text, other);
    await one.goto(address + '/#mail', {waitUntil: 'networkidle'}); await one.waitForSelector('#panel .icon', {timeout: 6000});
    if (shots) await one.screenshot({path: join(shots, `panel-${width}-${theme}.png`)});
    if (await one.getAttribute('#own', 'href') !== '/icons/mail/') tell(`${engine}: at ${width}: the own page of an icon is another`);
    await one.evaluate(() => { const p = document.getElementById('panel'); p.scrollTop = p.scrollHeight; });
    if (shots) await one.screenshot({path: join(shots, `panel-${width}-${theme}-end.png`)});
    for (const id of ['#prev', '#next', '#own', '#close']) if (!await one.evaluate(q => { const b = document.querySelector(q), r = b.getBoundingClientRect(); return b.contains(document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2)); }, id)) tell(`${engine}: at ${width}: ${id} is out of reach when the panel scrolls`);
    const next = one.locator('#panel .more a').first(), wanted = (await next.getAttribute('href')).split('/')[2]; await next.click();
    await one.waitForFunction(w => location.hash === '#' + w && document.querySelector('#panel .get a')?.getAttribute('href') === `/ico/${w}.ico` && document.getElementById('own').getAttribute('href') === `/icons/${w}/`, wanted, {timeout: 6000}).catch(() => tell(`${engine}: at ${width}: More like it does not open ${wanted}`));
    await one.click('#close'); await one.waitForFunction(() => document.activeElement.closest('#grid'));     // the focus goes back a moment later, and the page with it
    if (width > 800) { await one.evaluate(() => scrollTo(0, 900)); await one.waitForFunction(() => scrollY > 890 && Math.abs(document.getElementById('tool').getBoundingClientRect().top) <= 1, null, {timeout: 6000}).catch(async () => tell(`${engine}: the tools do not stay on top while the icons scroll: ${await one.evaluate(() => [scrollY, document.getElementById('tool').getBoundingClientRect().top, innerHeight, document.documentElement.scrollHeight])}`)); }
    await other.close();
  }
}

/* The file that the page has to show for so many pixels: the PNG with just those, else the drawing for that size. Written out again here, so that the page does not judge itself. */
const PNG = [16, 20, 24, 32, 40, 48, 60, 64, 72, 80, 96, 128, 256], CONTRAST = [16, 24, 32, 48];
const wants = (name, size, ratio, on, same = [...PNG, 1000].find(p => Math.fround(ratio) <= Math.fround(p / size)), pixels = Math.fround(ratio) === Math.fround(same / size) ? same : same - .5) => on ? CONTRAST.includes(pixels) ? `/contrast/${on}/${pixels}/${name}.png` : `/contrast/${on}/svg/${name}${pixels <= 20 ? '.16' : ''}.svg`
  : PNG.includes(pixels) ? `/png/${pixels}/${name}.png` : `/svg/${name}${pixels <= 16 ? '.16' : pixels <= 20 ? '.20' : pixels <= 24 ? '.24' : ''}.svg`;
/* What an icon of the grid shows once it is decoded. A file that is not there never is, and then this says so. Firefox names the picture before until the new one is there, so what is wanted has six seconds to come. */
const shown = async (page, name, wanted) => { await page.waitForFunction(([name, wanted]) => { const i = document.querySelector(`#grid [data-name="${name}"] img`); i.loading = 'eager'; return i.currentSrc && new URL(i.currentSrc).pathname === wanted; }, [name, wanted], {timeout: 6000}).catch(() => {}); return page.evaluate(async name => { const i = document.querySelector(`#grid [data-name="${name}"] img`); i.loading = 'eager'; await i.decode().catch(() => {}); return i.naturalWidth ? new URL(i.currentSrc).pathname : 'nothing'; }, name); };

/* Every step of the slider at four zooms, on an ordinary ground and on those for high contrast. */
async function screens({browser, engine, address, say}) {
  for (const ratio of [1, 1.1, 1.2, 1.25, 1.5, 1.75, 2.5]) {
    const other = await browser.newContext({viewport: {width: 1280, height: 900}, deviceScaleFactor: ratio}), one = await other.newPage(), tell = text => say(`${engine}: at ${ratio} pixels for one ${text}`, other);
    const check = async (what, size, on) => { for (const [name, ground] of [['settings', on], ['mail', '']]) { const wanted = wants(name, size, ratio, ground), got = await shown(one, name, wanted); if (got !== wanted) tell(`${what} shows ${got} and not ${wanted}`); } };
    await one.goto(address, {waitUntil: 'load'}); await check('the first look', 64, '');     // nobody has touched the slider yet
    if ([1.1, 1.2, 1.75].includes(ratio)) {     // the pages as they are sent: a PNG for 20 at 120 percent, else the drawing
      await one.goto(address + '/icons/settings/', {waitUntil: 'load'});
      for (const on of ['', 'black', 'white']) {
        const seen = await one.evaluate(async on => { const all = [...document.querySelectorAll(on ? `.clear [data-ground=${on}] img` : '.true:not([data-ground]) img')]; await Promise.all(all.map(i => i.decode().catch(() => {}))); return all.map(i => [i.width, i.naturalWidth && i.naturalHeight ? new URL(i.currentSrc).pathname : 'a picture that is none']); }, on);
        if (seen.length < 4) tell(`the page shows ${seen.length} sizes`);
        for (const [size, got] of seen) if (got !== wants('settings', size, ratio, on)) tell(`the page of an icon shows ${got} for ${size}${on && ' on ' + on}`);
      }
      await other.close(); continue;
    }
    for (const on of ['', 'black', 'white']) {
      await one.click(`.ground label:has([value=${on || 'page'}])`); await one.focus('#size'); await one.keyboard.press('Home');
      for (const size of PNG) { await one.waitForFunction(s => document.getElementById('px').textContent === s, `${size} px`, {timeout: 6000}).catch(() => tell(`the slider does not come to ${size}`)); await check(`the step ${size}${on && ' on ' + on}`, size, on); await one.keyboard.press('ArrowRight'); }
    }
    await other.close();
  }
  // Just beside a whole number, where two ways to count would part: no PNG is right there, and the page as it is sent and the slider show the same drawings.
  for (const ratio of [1.00103, .99897, 1.00003, 1 + 2 ** -23, 1 - 2 ** -24]) {     // the last two are the nearest numbers of 32 bits
    const other = await browser.newContext({viewport: {width: 1280, height: 900}, deviceScaleFactor: ratio}), one = await other.newPage();
    const files = async on => Object.fromEntries(await one.evaluate(async on => { const all = [...document.querySelectorAll(on ? `.clear [data-ground=${on}] img` : '.true:not([data-ground]) img')]; await Promise.all(all.map(i => i.decode().catch(() => {}))); return all.map(i => [i.width, i.naturalWidth && i.naturalHeight ? new URL(i.currentSrc).pathname : 'a picture that is none']); }, on));
    await one.goto(address + '/icons/settings/', {waitUntil: 'load'});
    const sent = {page: await files(''), black: await files('black')};
    for (const [on, all] of Object.entries(sent)) for (const [size, file] of Object.entries(all)) if (file !== wants('settings', +size, ratio, on === 'page' ? '' : on)) say(`${engine}: at ${ratio} pixels for one the page of the icon shows ${file} for ${size} on ${on}, and no PNG has those pixels`, other);
    await one.goto(address, {waitUntil: 'load'});
    for (const [on, wanted] of Object.entries(sent)) for (const [size, file] of Object.entries(wanted).filter(([size]) => ['24', '48', '80'].includes(size))) {
      await one.evaluate(([size, on]) => { const s = document.getElementById('size'); s.value = JSON.parse(document.getElementById('grid').dataset.sizes).indexOf(+size); s.dispatchEvent(new Event('input')); document.querySelector(`.ground [value=${on}]`).click(); }, [size, on]);
      const got = await shown(one, 'settings', file);
      if (got !== file) say(`${engine}: at ${ratio} pixels for one the list shows ${got} for ${size} on ${on}, and the page of the icon ${file}`, other);
    }
    await other.close();
  }
  await grounds({browser, engine, address, say});
  // An address that names a size, on a sharp screen, and a window that is moved to another one.
  const other = await browser.newContext({viewport: {width: 1280, height: 900}, deviceScaleFactor: 1.25}), one = await other.newPage();
  await one.goto(address + '/?size=48', {waitUntil: 'load'});
  if (!await one.evaluate(() => document.querySelector('#grid img').src.includes('/png/60/'))) say(`${engine}: an address with a size does not show the drawing for this screen`, other);
  if (engine === 'chromium') {
    const wire = await other.newCDPSession(one);
    await wire.send('Emulation.setDeviceMetricsOverride', {width: 1067, height: 750, deviceScaleFactor: 1.5, mobile: false});
    await one.waitForFunction(() => document.querySelector('#grid img').src.includes('/png/72/'), null, {timeout: 6000}).catch(() => say(`${engine}: a window on another screen keeps the drawing of the screen before`, other));
  }
  await other.close();
  // A screen with other pixels alone, where the window keeps its size: no browser can be told to do that, so the page is told what it would hear. Twice, because it has to go on listening.
  const third = await browser.newContext({viewport: {width: 1280, height: 900}}), two = await third.newPage();
  await two.addInitScript(() => {
    const real = matchMedia.bind(window); let ratio = 1;
    Object.defineProperty(window, 'devicePixelRatio', {get: () => ratio});
    window.matchMedia = query => { if (!query.includes('dppx')) return real(query); const asked = query.match(/^\((max-)?resolution:([\d.]+)dppx\)$/); if (asked) return {matches: asked[1] ? ratio <= Math.fround(asked[2]) : ratio === Math.fround(asked[2])}; const heard = new EventTarget(); window.moved = to => { ratio = to; heard.dispatchEvent(new Event('change')); }; return heard; };
  });
  await two.goto(address + '/?size=48', {waitUntil: 'load'});
  for (const [to, file] of [[1.25, 60], [1.5, 72], [1, 48]]) if (!await two.evaluate(([to, file]) => { moved(to); return document.querySelector('#grid img').src.includes(`/png/${file}/`); }, [to, file])) say(`${engine}: a screen with ${to} pixels for one does not get the file for ${file} when the window keeps its size`, third);
  await third.close();
  // The row of a taskbar shows three icons beside the one that is looked at, and all are sharp.
  const last = await browser.newContext({viewport: {width: 1280, height: 900}, deviceScaleFactor: 2.5}), bar = await last.newPage();
  await bar.goto(address + '/icons/mail/', {waitUntil: 'networkidle'});
  const row = await bar.evaluate(async () => { const all = [...document.querySelectorAll('.use .bar:last-child img')]; all[0].scrollIntoView(); await Promise.all(all.map(i => i.decode())); return all.map(i => i.currentSrc.split('/').at(-2)); });
  if (row.join() !== '60,60,60,60') say(`${engine}: the taskbar shows the files for ${row} and not for 60`, last);
  await last.close();
}

/* The grounds for high contrast by the keyboard, by an address, at another zoom, narrow and wide, and back again; and the files of the panel after a step with the arrow. */
async function grounds({browser, engine, address, say}) {
  for (const width of [390, 1280]) {
    const other = await browser.newContext({viewport: {width, height: 900}}), one = await other.newPage(), tell = text => say(`${engine}: at ${width}: ${text}`, other);
    one.on('pageerror', e => tell(e.message));
    const check = async (what, size, on, ratio = 1) => { const wanted = wants('folder_music', size, ratio, on), got = await shown(one, 'folder_music', wanted); if (got !== wanted) tell(`${what} shows ${got} and not ${wanted}`); };
    await one.goto(address, {waitUntil: 'load'}); await one.focus('[name=ground]:checked');
    await one.evaluate(() => { window.touched = l => { const r = l.getBoundingClientRect(); return r.left >= 0 && r.right <= innerWidth && r.top >= 0 && r.bottom <= innerHeight && l.contains(document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2)); }; });
    for (const on of ['light', 'dark', 'silk', 'black', 'white']) {
      await one.keyboard.press('ArrowRight'); await check(`the key for ${on}`, 64, /black|white/.test(on) ? on : '');
      if (!await one.evaluate(() => touched(document.querySelector('.ground label:has(:checked)')))) tell(`the key leaves the ground ${on} out of sight`);
    }
    // Each can be seen and touched where a person scrolls to it: nothing lies over it, and it ends within the width.
    if (!await one.evaluate(() => [...document.querySelectorAll('.ground label')].every(l => { l.scrollIntoView({block: 'nearest'}); return touched(l); }))) tell('a ground cannot be reached');
    await one.keyboard.press('ArrowLeft'); await check('the key back to black', 64, 'black');
    for (const on of ['black', 'white']) {
      await one.goto(address + `/?size=24&on=${on}`, {waitUntil: 'load'}); await check('an address', 24, on);
      if (engine === 'chromium') {
        const wire = await other.newCDPSession(one); await wire.send('Emulation.setDeviceMetricsOverride', {width: Math.round(width * .8), height: 720, deviceScaleFactor: 1.25, mobile: false});
        await one.waitForFunction(() => document.querySelector('#grid [data-name=folder_music] img').src.endsWith('.svg'), null, {timeout: 6000}).catch(() => {}); await check(`another zoom on ${on}`, 24, on, 1.25);
        await wire.send('Emulation.clearDeviceMetricsOverride'); await one.waitForFunction(() => document.querySelector('#grid [data-name=folder_music] img').src.endsWith('.png'), null, {timeout: 6000}).catch(() => {}); await check(`the first zoom again on ${on}`, 24, on);
      }
      await one.click('.ground label:has([value=page])'); await check(`the way back from ${on}`, 24, '');
    }
    // The panel, one step on: its files are those of the icon that it shows, and a copy is its drawing.
    await one.goto(address + '/?in=folders#folder_libraries', {waitUntil: 'load'}); await one.waitForSelector('#panel .clear', {timeout: 6000});
    await one.keyboard.press('ArrowRight'); await one.waitForFunction(() => location.hash === '#folder_music' && document.querySelector('#own').getAttribute('href') === '/icons/folder_music/' && !document.getElementById('shown').inert && document.querySelector('#panel .clear a[href*=folder_music]'), null, {timeout: 6000}).catch(() => tell('a step with the arrow does not come'));
    const files = (await (await one.request.get(address + '/site.json')).json()).files, wanted = Object.keys(files).filter(f => /^(download\/)?contrast\/(.*\/)?folder_music\./.test(f)).sort();
    const led = (await one.locator('#panel .clear a[download]').evaluateAll(all => all.map(a => new URL(a.href).pathname.slice(1)))).sort();
    if (wanted.length !== 13 || led.join() !== wanted.join()) tell(`the panel leads to ${led} and not to ${wanted}`);
    for (const path of led) { const answer = await one.request.get(`${address}/${path}`); if (!answer.ok() || createHash('sha256').update(await answer.body()).digest('hex') !== files[path]) tell(`${path} is not there or is another file`); }
    // With the keyboard alone: the first stop after the buttons of the icon that is shown is reached with Tab, and Return takes the files of that icon in one step.
    await one.focus('#panel .clear a'); const came = one.waitForEvent('download', {timeout: 6000}).catch(() => null);
    await one.keyboard.press('Shift+Tab'); await one.keyboard.press('Tab');
    if (await one.evaluate(() => document.activeElement.getAttribute('href')) !== '/download/contrast/folder_music.zip') tell('Tab does not come to all files for high contrast');
    await one.keyboard.press('Enter'); const took = await came;
    if (!took || took.suggestedFilename() !== 'folder_music-contrast.zip' || createHash('sha256').update(await readFile(await took.path())).digest('hex') !== files['download/contrast/folder_music.zip']) tell('Return does not take all files for high contrast');
    const pictures = await one.evaluate(async () => { const all = [...document.querySelectorAll('#panel .clear img')]; await Promise.all(all.map(i => i.decode().catch(() => {}))); return all.map(i => i.naturalWidth && new URL(i.currentSrc).pathname); });
    const eight = ['black', 'white'].flatMap(on => CONTRAST.map(size => wants('folder_music', size, 1, on)));
    if (pictures.join() !== eight.join()) tell(`the panel shows ${pictures}`);
    await one.evaluate(() => { window.took = null; Object.defineProperty(navigator, 'clipboard', {configurable: true, value: {writeText: async t => { window.took = t; }}}); });
    const drawings = ['black', 'white'].flatMap(on => ['', '.16'].map(d => `/contrast/${on}/svg/folder_music${d}.svg`)), copies = await one.locator('#panel .clear [data-copy]').evaluateAll(all => all.map(b => b.dataset.copy));
    if (copies.join() !== drawings.join()) tell(`the panel copies ${copies}`);
    const named = await one.locator('#panel .clear .btn').evaluateAll(all => all.map(b => b.textContent)); if (new Set(named.map(n => n.replace(/[\d.]+ KB/, ''))).size !== 17) tell(`two buttons for high contrast have one name: ${named}`);
    for (const button of await one.locator('#panel .clear [data-copy]').all()) {
      const path = await button.getAttribute('data-copy'), text = await (await one.request.get(address + path)).text(); await button.click();
      await one.waitForFunction(t => window.took === t, text, {timeout: 6000}).catch(() => tell(`${path} is not what its button copies`));
    }
    // A theme with few colours takes the grounds of a page away unless it keeps them, and white lines on white are nothing.
    if (engine === 'chromium') for (const colorScheme of ['light', 'dark']) {
      await one.emulateMedia({forcedColors: 'active', colorScheme}); await one.goto(address + '/?on=black#folder_music', {waitUntil: 'load'}); await one.waitForSelector('#panel .clear', {timeout: 6000});
      const seen = await one.evaluate(() => ['#grid', '#panel .clear [data-ground=black]', '#panel .clear [data-ground=white]'].map(q => getComputedStyle(document.querySelector(q)).backgroundColor));
      if (seen.join(' ') !== 'rgb(0, 0, 0) rgb(0, 0, 0) rgb(255, 255, 255)') tell(`a ${colorScheme} theme with few colours makes the grounds ${seen}`);
    }
    // Such a theme starts on its own ground, unless the address or the visitor names another one, and the address says which.
    if (engine !== 'webkit') for (const [colorScheme, own, other_] of [['dark', 'black', 'white'], ['light', 'white', 'black']]) {
      await one.emulateMedia({forcedColors: 'active', colorScheme});
      const now = () => one.evaluate(() => [document.querySelector('[name=ground]:checked').value, new URLSearchParams(location.search).get('on'), location.hash].join(' '));
      const is = async (what, wanted) => { await one.waitForTimeout(250); const got = await now(); if (got !== wanted) tell(`a ${colorScheme} theme with few colours: ${what} gives "${got}" and not "${wanted}"`); };
      await one.goto(address, {waitUntil: 'load'}); await is('the first look', `${own} ${own} `); await check('the first look with few colours', 64, own);
      await one.focus('#size'); await one.keyboard.press('ArrowRight'); await check('another size with few colours', 72, own);
      await one.click('.ground label:has([value=page])'); await is('the choice of the page', 'page page '); await check('the page again with few colours', 72, ''); await one.reload({waitUntil: 'load'}); await is('the same address again', 'page page ');
      await one.goto(address + `/?on=${other_}`, {waitUntil: 'load'}); await is('an address with a ground', `${other_} ${other_} `);
      await one.goto(address + '/?on=pink', {waitUntil: 'load'}); await is('a ground that does not exist', `${own} ${own} `);
      await one.goto(address + '/#take', {waitUntil: 'load'}); await is('a part of the page', `${own} ${own} #take`);
      if (!await one.evaluate(() => { const at = document.getElementById('take').getBoundingClientRect(); return at.top < innerHeight && at.bottom > 0; })) tell(`a ${colorScheme} theme with few colours does not go to the part that the address names`);
      // An address made with this theme by a visitor, opened by someone whose theme is the other one, or has all colours.
      await one.goto(address, {waitUntil: 'load'}); await one.fill('#q', 'music'); await one.click('.chips [data-in=folders]'); await one.focus('#size'); for (const _ of [1, 2]) await one.keyboard.press('ArrowLeft');
      await one.click('#grid [data-name=folder_music]'); await one.waitForSelector('#panel .clear', {timeout: 6000}); await is('an icon that is opened', `${own} ${own} #folder_music`); const made = one.url();
      for (const theirs of [{forcedColors: 'active', colorScheme: colorScheme === 'dark' ? 'light' : 'dark'}, {forcedColors: 'none', colorScheme}]) {
        await one.goto('about:blank'); await one.emulateMedia(theirs); await one.goto(made, {waitUntil: 'load'}); await is('its address with another theme', `${own} ${own} #folder_music`);
        const view = await one.evaluate(() => [document.getElementById('q').value, document.querySelector('.chips [aria-pressed=true]')?.dataset.in, document.getElementById('px').textContent].join(' '));
        if (view !== 'music folders 48 px') tell(`its address with another theme shows "${view}"`);
        await check('its address with another theme', 48, own);
      }
      await one.emulateMedia({forcedColors: 'active', colorScheme});
      await one.goto(address + '/#folder_music', {waitUntil: 'load'}); await is('an address of an icon', `${own} ${own} #folder_music`);
      // A theme that changes while the page is open takes the ground with it, and leaves the one that the visitor chose.
      await one.emulateMedia({forcedColors: 'none', colorScheme}); await one.goto(address, {waitUntil: 'load'}); await one.emulateMedia({forcedColors: 'active', colorScheme});
      await is('the theme that comes while the page is open', `${own} ${own} `); await check('the theme that comes while the page is open', 64, own);
      await one.emulateMedia({forcedColors: 'none', colorScheme}); await is('the theme that goes', 'page  '); await check('the theme that goes', 64, '');
      await one.click(`.ground label:has([value=${other_}])`); await one.emulateMedia({forcedColors: 'active', colorScheme}); await is('the theme after a choice', `${other_} ${other_} `);
    }
    await one.emulateMedia({forcedColors: 'none', colorScheme: 'dark'}); await one.goto(address, {waitUntil: 'load'});
    if (await one.evaluate(() => document.querySelector('[name=ground]:checked').value + location.search) !== 'page') tell('an ordinary dark theme does not start on the page');
    // Where the keyboard is stays in sight: the ring has 3:1 on what it is drawn on, on each ground in each theme.
    const ring = async (what, line, under) => {
      const seen = await one.evaluate(([line, under]) => { const of = q => getComputedStyle(document.querySelector(q)); return [of(line).outlineStyle, parseFloat(of(line).outlineWidth), of(line).outlineColor, of(under).backgroundColor]; }, [line, under]);
      const light = c => { const [r, g, b] = c.match(/[\d.]+/g).map(v => v / 255).map(v => v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); return .2126 * r + .7152 * g + .0722 * b; }, [low, high] = [light(seen[2]), light(seen[3])].sort((a, b) => a - b);
      if (seen[0] === 'none' || seen[1] < 2 || (high + .05) / (low + .05) < 3) tell(`${what}: the ring of the keyboard is ${seen}`);
      return seen.slice(0, 3).join();
    };
    for (const colorScheme of ['light', 'dark']) for (const on of ['light', 'dark', 'silk', 'black', 'white']) {
      await one.emulateMedia({forcedColors: 'none', colorScheme}); await one.goto(`${address}/?on=${on}&size=48`, {waitUntil: 'load'}); await one.focus('[name=ground]:checked'); await one.keyboard.press('ArrowRight'); await one.keyboard.press('ArrowLeft');
      await ring(`the ground ${on} in a ${colorScheme} theme`, '.ground label:has(:checked)', '.ground label:has(:checked)');
      await one.focus('#grid a'); await ring(`an icon on ${on} in a ${colorScheme} theme`, '#grid a', '#grid');
      await one.click('.ground label:has([value=page])'); if (await one.evaluate(() => getComputedStyle(document.querySelector('.ground label:has(:checked)')).outlineStyle) !== 'none') tell('a press with the mouse shows the ring of the keyboard');
    }
    if (engine !== 'webkit') for (const colorScheme of ['light', 'dark']) {
      await one.emulateMedia({forcedColors: 'active', colorScheme}); await one.goto(address, {waitUntil: 'load'}); await one.focus('[name=ground]:checked'); await one.keyboard.press('ArrowRight'); await one.keyboard.press('ArrowLeft');
      const label = '.ground label:has(:checked)', on = await ring(`the ground in a ${colorScheme} theme with few colours`, label, label);
      await one.evaluate(() => document.activeElement.blur());
      if (on === await one.evaluate(q => { const s = getComputedStyle(document.querySelector(q)); return [s.outlineStyle, parseFloat(s.outlineWidth), s.outlineColor].join(); }, label)) tell(`a ${colorScheme} theme with few colours shows the same ring with the keyboard and without`);
    }
    await other.close();
  }
}

/* Two at a time, like the pages. */
export default async given => { await Promise.all([states(given), copying(given)]); await Promise.all([choices(given), pictures(given)]); await screens(given); };
