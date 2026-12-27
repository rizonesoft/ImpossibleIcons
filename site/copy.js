/* Copy buttons, on the page of an icon and in the panel. What happened stands under the button, to see and to hear. */
let press = null;     // only the last press counts
const BY_HAND = matchMedia('(pointer: coarse)').matches ? 'hold it and choose Copy.' : 'copy it with Ctrl+C, or Cmd+C on a Mac.';
/* The page names the SHA-256 of its drawing: half of one, another icon's and a page that asks to sign in are not it. */
async function drawing(address, is, signal) {
  const answer = await fetch(address, {signal, cache: 'no-cache'}), bytes = await answer.arrayBuffer(), sum = await crypto.subtle.digest('SHA-256', bytes);
  if ([...new Uint8Array(sum)].map(b => b.toString(16).padStart(2, '0')).join('') !== is) throw new Error(`${address} is not the drawing of this page`);
  return new TextDecoder().decode(bytes);
}
document.addEventListener('leave', () => { press?.abort(); press = null; });     // icons.js: another icon is asked for, or the panel is closed
function say(button, text, byHand) {
  const place = button.closest('.get,.snip') ?? document.getElementById(button.dataset.at);     // the one button of the list has its words at the foot of the window
  let line = place.nextElementSibling;
  if (!line?.matches('.said')) { line = document.createElement('div'); line.className = 'said'; line.append(Object.assign(document.createElement('p'), {role: 'status'})); place.after(line); }
  line.querySelector('textarea')?.remove();
  line.firstChild.textContent = text;
  if (byHand === undefined) return;
  const field = Object.assign(document.createElement('textarea'), {readOnly: true, value: byHand, rows: 3});
  field.setAttribute('aria-label', 'The text to copy'); line.append(field); field.focus(); field.select();
}
addEventListener('keydown', e => { if (e.key === 'Escape') document.querySelectorAll('#copied+.said').forEach(old => old.remove()); });
document.addEventListener('click', async e => {
  if (!e.target.closest('.said')) document.querySelectorAll('#copied+.said').forEach(old => old.remove());
  const b = e.target.closest('[data-copy]');
  if (!b) return;
  press?.abort(); document.querySelectorAll('.said').forEach(old => old.remove());     // what an earlier press did is no longer so
  const mine = press = new AbortController(), from = b.dataset.copy, done = b.dataset.done ?? 'Copied.', over = () => press !== mine;
  const end = setTimeout(() => mine.abort(), 15000), slow = setTimeout(() => { if (!over()) say(b, 'The drawing is loading.'); }, 200);
  let text = from;
  try {
    if (from.startsWith('/')) text = await drawing(from, b.dataset.is, mine.signal);
    clearTimeout(slow);
    if (over()) return;     // another copy was asked for, or the panel shows another icon
    try { await navigator.clipboard.writeText(text); if (!over()) say(b, done); } catch { if (!over()) say(b, 'The browser does not let this page copy. The text is selected here: ' + BY_HAND, text); }
  } catch { if (!over()) say(b, 'The file could not be loaded, so nothing is copied. Try again.'); } finally { clearTimeout(end); clearTimeout(slow); }
});
