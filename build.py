#!/usr/bin/env python3
"""Build a dependency-free static prompt library from prompts/**/*.md."""
from pathlib import Path
from html import escape
import re
import shutil
import unicodedata
from urllib.parse import quote

REPO = 'https://github.com/lionellmisquitta/prompt-library'
ROOT = Path(__file__).resolve().parent


def slug(value):
    value = unicodedata.normalize('NFKD', value).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', value).strip('-')


def display_name(value):
    return value.replace('-', ' ').replace('_', ' ').title()


def collect(source):
    prompts, seen = [], set()
    for path in sorted(source.rglob('*.md')):
        if not path.is_file() or any(p.startswith('.') for p in path.relative_to(source).parts):
            continue
        parts = path.relative_to(source).with_suffix('').parts
        route = tuple(slug(part) for part in parts)
        if not all(route):
            raise ValueError(f'Cannot make a URL from {path.relative_to(source)}')
        if route in seen:
            raise ValueError(f'Duplicate prompt URL: {"/".join(route)}')
        seen.add(route)
        raw = path.read_text(encoding='utf-8')
        title_match = re.search(r'^#\s+(.+?)\s*$', raw, re.M)
        title = title_match.group(1) if title_match else display_name(parts[-1])
        title = title.strip()
        category = ' / '.join(display_name(p) for p in parts[:-1]) or 'General'
        remainder = raw[title_match.end():].strip() if title_match else raw.strip()
        summary = re.sub(r'\s+', ' ', remainder).strip()
        if len(summary) > 165:
            summary = summary[:162].rsplit(' ', 1)[0] + '…'
        prompts.append(dict(route=route, title=title, category=category, summary=summary, raw=raw, source=path.relative_to(source).as_posix()))
    return sorted(prompts, key=lambda p: (p['category'].casefold(), p['title'].casefold()))


def layout(title, description, prefix, main):
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(description, quote=True)}">
<meta property="og:title" content="{escape(title, quote=True)}"><meta property="og:description" content="{escape(description, quote=True)}"><meta property="og:type" content="website">
<link rel="stylesheet" href="{prefix}assets/style.css"><script src="{prefix}assets/app.js" defer></script>
</head><body><header class="site-header"><div class="shell nav"><a class="wordmark" href="{prefix}index.html">Prompt<span> Library</span></a><a class="github" href="{REPO}">GitHub ↗</a></div></header>
<main class="shell">{main}</main><footer class="shell footer"><span>Curated by Lionell Misquitta</span><a href="{REPO}">Browse source on GitHub</a></footer></body></html>'''


def build(root=ROOT, output=None):
    output = Path(output) if output is not None else root / '_site'
    prompts = collect(root / 'prompts')
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True)
    shutil.copytree(root / 'assets', output / 'assets')
    (output / '.nojekyll').touch()
    categories = sorted({p['category'] for p in prompts}, key=str.casefold)
    options = ''.join(f'<option value="{escape(c, quote=True)}">{escape(c)}</option>' for c in categories)
    cards = []
    for p in prompts:
        path = 'prompts/' + '/'.join(p['route'])
        dest = output / path
        dest.mkdir(parents=True, exist_ok=True)
        prefix = '../' * (1 + len(p['route']))
        source_href = REPO + '/blob/main/prompts/' + '/'.join(quote(part, safe='') for part in p['source'].split('/'))
        card = f'''<a class="prompt-card" href="{path}/" data-category="{escape(p['category'], quote=True)}" data-search="{escape(' '.join((p['title'],p['category'],p['summary'],p['raw'])), quote=True)}"><span class="category">{escape(p['category'])}</span><h2>{escape(p['title'])}</h2><p>{escape(p['summary'])}</p><span class="view">Open prompt <span aria-hidden="true">↗</span></span></a>'''
        cards.append(card)
        page = f'''<a class="back" href="{prefix}index.html">← All prompts</a><div class="detail-header"><span class="category">{escape(p['category'])}</span><h1>{escape(p['title'])}</h1><div class="actions"><button class="primary" type="button" data-copy="prompt-text">Copy prompt</button><button type="button" data-share>Copy page link</button><a class="button" href="prompt.md" download="{escape(p['route'][-1], quote=True)}.md">Download .md</a><a class="source" href="{escape(source_href, quote=True)}">View source ↗</a></div><p class="status" role="status" aria-live="polite"></p></div><section class="prompt-panel" aria-label="Prompt text"><pre id="prompt-text"><span>{escape(p['raw'])}</span></pre></section>'''
        (dest / 'index.html').write_text(layout(p['title'] + ' | Prompt Library', p['summary'] or p['title'], prefix, page), encoding='utf-8')
        (dest / 'prompt.md').write_bytes((root / 'prompts' / p['source']).read_bytes())
    plural = 'prompt' if len(prompts) == 1 else 'prompts'
    main = f'''<section class="hero"><h1>Prompts for thinking<br> and building.</h1><p>Reusable instructions and frameworks for working with AI.</p></section><section aria-label="Prompt catalogue"><div class="filters"><label class="search-label"><span>Search prompts</span><input id="search" type="search" placeholder="Search by topic or content…" autocomplete="off"></label><label><span>Category</span><select id="category"><option value="">All categories</option>{options}</select></label></div><p class="count" id="count" aria-live="polite">{len(prompts)} {plural}</p><div class="grid" id="catalogue">{''.join(cards)}</div><p id="empty" class="empty"{' hidden' if prompts else ''}>No prompts to display.</p></section>'''
    (output / 'index.html').write_text(layout('Prompt Library by Lionell Misquitta', 'Reusable instructions and frameworks for working with AI.', '', main), encoding='utf-8')
    print(f'Built {len(prompts)} {plural} into {output}')
    return prompts


if __name__ == '__main__':
    build()
