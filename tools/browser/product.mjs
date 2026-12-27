/* What only this website does: search, sizes, grounds and the panel, and every picture is the drawing it says it is. */
import {readFileSync} from 'node:fs';
import {join} from 'node:path';
import make from './make.mjs';
import panel from './panel.mjs';
export default async function ({browser, engine, address, say, shots}) {
  const context = await browser.newContext({viewport: {width: 1280, height: 900}}), page = await context.newPage();
  page.on('pageerror', e => say(`${engine}: ${e.message}`));
  await page.goto(address, {waitUntil: 'load'});
  const first = () => page.locator('#grid a').first().getAttribute('data-name'), many = () => page.locator('#grid a').count(), all = await many();
  // What a person types, and what has to stand first.
  for (const [asked, wanted] of Object.entries({folder: 'folder_closed', gear: 'settings', trash: 'recycle_bin_empty', email: 'mail', usb: 'drive_removable', 'task man': 'task_manager', xlsx: 'file_spreadsheet', pptx: 'file_presentation', sqlite: 'file_database', json: 'file_data', csv: 'file_csv', tsv: 'file_csv', '.tsv': 'file_csv', 'report.tsv': 'file_csv', '.csv': 'file_csv', 'report.csv': 'file_csv', '.json': 'file_data', html: 'file_web', svg: 'file_vector', epub: 'file_ebook', srt: 'file_subtitle', m3u: 'file_playlist', stl: 'file_3d', ico: 'file_icon', cur: 'file_cursor', ps1: 'file_script', ini: 'file_settings', log: 'file_log', crt: 'file_certificate', ppk: 'file_key', lnk: 'file_shortcut', torrent: 'file_torrent', pdf: 'file_pdf', music: 'music', 'this pc': 'computer', cmd: 'command'})) {
    await page.fill('#q', asked);
    if (await first() !== wanted) say(`${engine}: "${asked}" finds ${await first()} first, not ${wanted}`);
  }
  // Three words that a person types for each device and each folder of their own; a plus stands for a space.
  for (const [icon, asked] of Object.entries({device_phone: 'phone smartphone mobile', device_tablet: 'tablet pad touchscreen', device_laptop: 'laptop notebook portable', device_monitor: 'monitor external hdmi', device_headphones: 'headphones headset earphones', device_microphone: 'microphone mic podcast', device_gamepad: 'gamepad joystick game+controller', device_battery: 'battery charge energy', device_router: 'router wifi modem', device_media_server: 'nas dlna streaming', device_television: 'television tv telly', device_watch: 'watch smartwatch wearable', device_memory_card: 'memory sd microsd', device_phone_storage: 'android mtp phone+storage', device_bluetooth: 'bluetooth pair pairing', folder_projects: 'projects project timeline', folder_games: 'games saves games+folder', folder_code: 'repository development code+folder', folder_archives: 'archives backups zipped', folder_shared: 'public team others', folder_favorites: 'favorites favourites starred'}).flatMap(([icon, all]) => all.split(' ').map(w => [icon, w.replace('+', ' ')]))) {
    await page.fill('#q', asked);
    if (await first() !== icon) say(`${engine}: "${asked}" finds ${await first()} first, not ${icon}`);
  }
  // Each ending of a file that docs/icons.md names finds its kind first: with its dot, after the name of a file, and alone where no program has that name.
  const guide = readFileSync(new URL('../../docs/icons.md', import.meta.url), 'utf8');
  const kinds = [...guide.matchAll(/^\| [^|]+ \| `(file_\w+|text_file)\.svg` \| ([^|:]*)/gm)].flatMap(([, icon, text]) => [...text.matchAll(/`\.(\w+)`/g)].map(([, ending]) => [ending, icon]));
  if (kinds.length < 60) say(`${engine}: the guide names only ${kinds.length} endings`);
  for (const [ending, icon] of kinds) for (const asked of ['.' + ending, 'My notes.' + ending.toUpperCase(), ...['cmd', 'zip'].includes(ending) ? [] : [ending]]) {
    await page.fill('#q', asked);
    if (await first() !== icon) say(`${engine}: "${asked}" finds ${await first()} first, not ${icon}`);
  }
  await page.click('.chips [data-in=files]');     // among the files alone, the word of a program finds its kind of file too
  for (const [ending, icon] of kinds.filter(([e]) => ['cmd', 'zip'].includes(e))) {
    await page.fill('#q', ending);
    if (await first() !== icon) say(`${engine}: "${ending}" among the files finds ${await first()} first, not ${icon}`);
  }
  await page.click('.chips [data-in=""]');
  await page.fill('#q', 'zzz');
  if (await many() || !await page.isVisible('#none')) say(`${engine}: a search without a result does not say so`);
  await page.click('#clear');
  if (await many() !== all) say(`${engine}: the search does not clear`);
  await page.click('.chips [data-in=folders]');
  if (!await page.evaluate(() => [...document.querySelectorAll('#grid a')].every(a => a.dataset.category === 'folders'))) say(`${engine}: a category shows another`);
  await page.click('.chips [data-in=""]');
  // Every step of the slider shows the picture drawn for it.
  await page.focus('#size'); await page.keyboard.press('Home');
  await page.waitForFunction(() => { const i = document.querySelector('#grid img'); return i.complete && i.naturalWidth === 16 * (i.currentSrc.includes('/32/') ? 2 : 1) && i.clientWidth === 16; }, null, {timeout: 5000}).catch(() => say(`${engine}: 16 is not the drawing for 16`));
  await page.keyboard.press('End');
  await page.waitForFunction(() => document.querySelector('#grid img').naturalWidth === 256, null, {timeout: 5000}).catch(() => say(`${engine}: 256 is not the drawing for 256`));
  await page.click('.ground label:has([value=dark])');
  await page.waitForFunction(() => location.search.includes('size=256') && location.search.includes('on=dark'), null, {timeout: 5000}).catch(() => say(`${engine}: the address does not keep the view`));
  // A key held down: 150 changes in a moment. Safari refuses the hundredth change of the address within ten seconds.
  const writes = await page.evaluate(async () => {
    const real = history.replaceState, q = document.getElementById('q'); let n = 0;
    history.replaceState = function (...a) { n++; return real.apply(this, a); };
    for (let i = 1; i <= 150; i++) { q.value = 'a'.repeat(i); q.dispatchEvent(new Event('input')); if (i % 10 === 0) await new Promise(r => setTimeout(r, 1)); }
    q.value = 'folder'; q.dispatchEvent(new Event('input')); await new Promise(r => setTimeout(r, 400));
    delete history.replaceState; return n;
  });
  if (writes > 20 || !page.url().includes('q=folder')) say(`${engine}: 151 changes in a moment write the address ${writes} times and leave ${page.url()}`);
  await page.goto(address + '/?q=folder&size=32&on=silk#folder_music', {waitUntil: 'load'});
  await page.waitForSelector('#panel[open] .icon', {timeout: 5000}).catch(() => say(`${engine}: an address does not open its icon`));
  if (await page.textContent('#panel .name') !== 'Music Folder' || await page.inputValue('#q') !== 'folder') say(`${engine}: an address opens another view`);
  if (await page.evaluate(() => { const p = document.getElementById('panel'); return p.scrollWidth > p.clientWidth; })) say(`${engine}: the panel is wider than its frame`);
  if (!await page.evaluate(() => [...document.querySelectorAll('.near img')].every(i => Math.abs(i.clientWidth - i.clientHeight) < 2))) say(`${engine}: a close-up is squeezed`);
  if (shots && engine === 'chromium') { await page.waitForLoadState('networkidle'); await page.screenshot({path: join(shots, 'panel.png')}); }
  await page.keyboard.press('ArrowRight');
  await page.waitForFunction(() => document.querySelector('#panel .name').textContent !== 'Music Folder', null, {timeout: 5000}).catch(() => say(`${engine}: the next icon does not open`));
  await page.keyboard.press('Escape');
  await page.waitForFunction(() => !document.getElementById('panel').open && !location.hash, null, {timeout: 5000}).catch(() => say(`${engine}: the panel does not close`));
  // The panel and the page are one text; an ICO is one that Windows can read.
  const made = await page.evaluate(async () => {
    const data = new DataView(await (await fetch('/ico/mail.ico')).arrayBuffer()), sizes = [];
    for (let i = 0; i < data.getUint16(4, true); i++) sizes.push(data.getUint8(6 + 16 * i) || 256);
    const last = 6 + 16 * (sizes.length - 1);
    return {sizes, whole: data.getUint32(last + 8, true) + data.getUint32(last + 12, true) === data.byteLength, png: sizes.every((s, i) => (data.getUint32(data.getUint32(18 + 16 * i, true)) === 0x89504e47) === (s === 256))};
  });
  if (made.sizes.join() !== '16,20,24,32,40,48,64,128,256' || !made.whole || !made.png) say(`${engine}: a damaged ICO ${JSON.stringify(made)}`);
  await context.close();
  // Every archive on a phone and on a desk, by day and by night: one press, and what arrives is the file of the website.
  for (const width of [390, 1280]) for (const theme of ['light', 'dark']) {
    const other = await browser.newContext({viewport: {width, height: 900}, colorScheme: theme}), one = await other.newPage(), cards = one.locator('.cards a[download]');
    await one.goto(address, {waitUntil: 'load'});
    const names = await cards.evaluateAll(all => all.map(a => a.getAttribute('href')));
    if (names.join() !== ['-windows', '-mac', '-linux', '', '-svg', '-ico', '-contrast'].map(k => `/download/impossible-icons${k}.zip`).join()) say(`${engine}: the page offers ${names}`, other);
    for (const [i, name] of names.entries()) {
      const wanted = await (await one.request.get(address + name)).body();
      await cards.nth(i).focus();
      const [came] = await Promise.all([one.waitForEvent('download', {timeout: 8000}).catch(() => null), i ? cards.nth(i).click() : one.keyboard.press('Enter')]);
      if (!came || came.suggestedFilename() !== name.split('/').pop() || !readFileSync(await came.path()).equals(wanted)) say(`${engine}: a press on ${name} does not bring the archive`, other);
    }
    const list = one.locator('.cards a[href="/catalogue.json"]');
    await list.focus();
    const [answer] = await Promise.all([one.waitForResponse(r => r.url().endsWith('/catalogue.json'), {timeout: 8000}).catch(() => null), one.keyboard.press('Enter')]);
    if (!answer || !(await answer.json().catch(() => null))?.icons?.mail) say(`${engine}: the card of the catalogue does not lead to it`, other);
    await other.close();
  }
  // Every file of an icon, on its page on a phone and in the panel on a desk.
  const files = ['ico/mail.ico', 'svg/mail.svg', 'svg/mail.24.svg', 'svg/mail.20.svg', 'svg/mail.16.svg', ...[16, 20, 24, 32, 40, 48, 60, 64, 72, 80, 96, 128, 256].map(s => `png/${s}/mail.png`)];
  for (const [place, width] of [['/icons/mail/', 390], ['/#mail', 1280]]) {
    const other = await browser.newContext({viewport: {width, height: 900}}), one = await other.newPage(), links = one.locator('.icon .get a[download]');
    await one.goto(address + place, {waitUntil: 'load'}); await links.first().waitFor({timeout: 6000}).catch(() => {});
    if (await links.count() !== files.length) say(`${engine}: ${await links.count()} files to take and not ${files.length}`, other);
    else for (const [i, name] of files.entries()) {
      if (i % 8 === 7) await one.waitForTimeout(1100);     // Chromium takes ten downloads in a second and drops the next
      const wanted = await (await one.request.get(`${address}/${name}`)).body(), [came] = await Promise.all([one.waitForEvent('download', {timeout: 8000}).catch(() => null), links.nth(i).click()]);
      if (!came || came.suggestedFilename() !== name.split('/').pop() || !readFileSync(await came.path()).equals(wanted)) say(`${engine}: button ${i + 1} does not bring ${name}`, other);
    }
    await other.close();
  }
  await panel({browser, engine, address, say, shots});
  await make({browser, engine, address, say, shots});
}
