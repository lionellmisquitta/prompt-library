'use strict';
const search = document.querySelector('#search');
const category = document.querySelector('#category');
if (search && category) {
  const cards = Array.from(document.querySelectorAll('.prompt-card'));
  const update = () => {
    const words = search.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    let visible = 0;
    for (const card of cards) {
      const match = (!category.value || card.dataset.category === category.value) && words.every(word => card.dataset.search.toLowerCase().includes(word));
      card.hidden = !match;
      if (match) visible++;
    }
    document.querySelector('#count').textContent = `${visible} ${visible === 1 ? 'prompt' : 'prompts'}`;
    const empty = document.querySelector('#empty');
    empty.hidden = visible > 0;
    empty.textContent = cards.length ? 'No prompts match your search.' : 'No prompts to display.';
  };
  search.addEventListener('input', update);
  category.addEventListener('change', update);
  update();
}
async function copyText(value) {
  if (navigator.clipboard && window.isSecureContext) {
    try { await navigator.clipboard.writeText(value); return; } catch (_) {}
  }
  const el = document.createElement('textarea');
  el.value = value;
  el.style.position = 'fixed'; el.style.opacity = '0';
  const active = document.activeElement;
  document.body.append(el); el.select();
  let copied = false;
  try { copied = document.execCommand('copy'); } finally { el.remove(); active?.focus(); }
  if (!copied) throw new Error('Clipboard unavailable');
}
for (const button of document.querySelectorAll('[data-copy], [data-share]')) {
  button.addEventListener('click', async () => {
    const status = document.querySelector('.status');
    const share = button.hasAttribute('data-share');
    try {
      await copyText(share ? location.href.split('#')[0] : document.getElementById(button.dataset.copy).textContent);
      status.textContent = share ? 'Page link copied.' : 'Prompt copied.';
    } catch (_) { status.textContent = 'Copy unavailable. Select the text manually or download the Markdown file.'; }
  });
}
