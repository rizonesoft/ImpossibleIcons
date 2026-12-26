/* The panel and the copy buttons when the line is slow, breaks or answers with something else, and what a visitor is told. */
import {createHash} from 'node:crypto';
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
      for (const on of ['light', 'dark', 'silk', 'page']) { await one.click(`.ground label:has([value=${on}])`); grounds.add(await one.evaluate(() => { const s = getComputedStyle(document.getElementById('grid')); return s.backgroundColor + s.backgroundImage; })); await one.waitForFunction(g => new URLSearchParams(location.search).get('on') === g, on === 'page' ? null : on, {timeout: 5000}).catch(() => tell(`${engine}: the address does not name the ground ${on}`)); }
      if (grounds.size !== 4) tell(`${engine}: there are ${grounds.size} grounds and not four`);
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
  const files = (await (await still.request.get(address + '/site.json')).json()).files, wanted = Object.keys(files).filter(f => /^(ico|svg|png\/\d+)\/mail\.(.*)$/.test(f)).map(f => `${address}/${f}`).sort();
  const led = (await still.locator('.get a[download]').evaluateAll(all => all.map(a => a.href))).sort();     // where a press leads, as the browser sees it
  if (wanted.length < 18 || wanted.join() !== led.join()) tell(`${engine}: without scripts the page of an icon leads to ${led} and not to ${wanted}`);
  for (const file of led) {
    const answer = await still.request.get(file);
    if (!answer.ok() || createHash('sha256').update(await answer.body()).digest('hex') !== files[new URL(file).pathname.slice(1)]) tell(`${engine}: without scripts ${file} is not there or is another file`);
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

/* Every step of the slider on a screen that is not plain: the drawing with just its pixels where there is one, else the next larger one. */
async function screens({browser, engine, address, say}) {
  for (const [ratio, start, files] of [
    [1.25, 80, [20, 32, 32, 40, 60, 60, 80, 80, 96, 128, 128, 256, 256]], [1.5, 96, [24, 32, 40, 48, 60, 72, 96, 96, 128, 128, 256, 256, 256]],
    [2, 128, [32, 40, 48, 64, 80, 96, 128, 128, 256, 256, 256, 256, 256]], [2.5, 256, [40, 60, 60, 80, 128, 128, 256, 256, 256, 256, 256, 256, 256]]]) {
    const other = await browser.newContext({viewport: {width: 1280, height: 900}, deviceScaleFactor: ratio}), one = await other.newPage();
    await one.goto(address, {waitUntil: 'load'});     // nobody has touched the slider yet
    const before = await one.evaluate(() => +new URL(document.querySelector('#grid img').currentSrc).pathname.split('/')[2]);
    if (before !== start) say(`${engine}: at ${ratio} pixels for one the page starts with the file for ${before} and not for ${start}`, other);
    await one.focus('#size'); await one.keyboard.press('Home'); const got = [];
    for (const _ of files) { got.push(await one.evaluate(() => +document.querySelector('#grid img').getAttribute('src').split('/')[2])); await one.keyboard.press('ArrowRight'); }
    if (got.join() !== files.join()) say(`${engine}: at ${ratio} pixels for one the slider shows ${got}`, other);
    await other.close();
  }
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
    window.matchMedia = query => { if (!query.includes('dppx')) return real(query); const heard = new EventTarget(); window.moved = to => { ratio = to; heard.dispatchEvent(new Event('change')); }; return heard; };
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

/* Two at a time, like the pages. */
export default async given => { await Promise.all([states(given), copying(given)]); await Promise.all([choices(given), pictures(given)]); await screens(given); };
