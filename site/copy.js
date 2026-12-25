/* Copy buttons, on the page of an icon and in the panel. What happened stands under the button, to see and to hear. */
let press = null;     // only the last press counts
async function drawing(address, signal) {
  const answer = await fetch(address, {signal}), text = await answer.text();
  if (!answer.ok || !/^\s*<svg[\s>][^]*<\/svg>\s*$/.test(text)) throw new Error(`${address} does not bring a whole drawing`);
  return text;
}
function say(button, text, byHand) {
  const place = button.closest('.get,.snip');
  let line = place.nextElementSibling;
  if (!line?.matches('.said')) { line = document.createElement('div'); line.className = 'said'; line.append(Object.assign(document.createElement('p'), {role: 'status'})); place.after(line); }
  line.querySelector('textarea')?.remove();
  line.firstChild.textContent = text;
  if (byHand === undefined) return;
  const field = Object.assign(document.createElement('textarea'), {readOnly: true, value: byHand, rows: 3});
  field.setAttribute('aria-label', 'The text to copy'); line.append(field); field.focus(); field.select();
}
document.addEventListener('click', async e => {
  const b = e.target.closest('[data-copy]');
  if (!b) return;
  press?.abort();
  const mine = press = new AbortController(), from = b.dataset.copy, over = () => press !== mine || !b.isConnected, end = setTimeout(() => mine.abort(), 15000);
  let text = from;
  try {
    if (from.startsWith('/')) text = await drawing(from, mine.signal);
    if (over()) return;     // another copy was asked for, or the panel shows another icon
    try { await navigator.clipboard.writeText(text); if (!over()) say(b, 'Copied.'); } catch { if (!over()) say(b, 'The browser does not let this page copy. The text is selected here: copy it with Ctrl+C.', text); }
  } catch { if (!over()) say(b, 'The file could not be loaded, so nothing is copied. Try again.'); } finally { clearTimeout(end); }
});
