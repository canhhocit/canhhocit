import json
from collections import Counter
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen


def load(page):
    url = f'https://api.github.com/users/canhhocit/repos?type=owner&per_page=100&page={page}'
    with urlopen(Request(url, headers={'User-Agent': 'canhhocit-profile'}), timeout=30) as r:
        return json.load(r)


repos = []
page = 1
while batch := load(page):
    repos.extend(r for r in batch if not r['fork'] and not r['private'])
    if len(batch) < 100:
        break
    page += 1
langs = Counter(r['language'] for r in repos if r['language'])
today = datetime.now(timezone.utc).date().isoformat()
svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="960" height="218" viewBox="0 0 960 218" role="img" aria-labelledby="title">
<title id="title">Public repositories excluding forks, grouped by primary language on {today}</title>
<style>
  text {{font-family:Arial,Helvetica,sans-serif;fill:#fff6e8}}
  .label {{fill:#c6c3e4}}
  .heading {{font-family:monospace;fill:#ffba92;letter-spacing:1.5px}}
</style>
<rect width="960" height="218" rx="18" fill="#141732"/>
<path stroke="#383958" d="M473 34V184"/>
"""]


def text(x, y, value, size, cls='', anchor='start'):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" class="{cls}" '
               f'text-anchor="{anchor}">{escape(str(value))}</text>')


text(45, 53, 'PUBLIC REPOS', 18, 'heading')
text(430, 53, today, 17, 'label', 'end')
metrics = [
    ('Non-forks', len(repos)),
    ('Languages', len(langs)),
    ('Stars', sum(r['stargazers_count'] for r in repos)),
]
for x, (label, value) in zip((45, 189, 350), metrics):
    text(x, 132, value, 48)
    text(x, 166, label, 20, 'label')

text(515, 53, 'TOP LANGUAGES BY REPO', 18, 'heading')
colors = ('#ffb486', '#f4809a', '#b39aef')
for i, (lang, count) in enumerate(langs.most_common(3)):
    y = 96 + i * 39
    text(515, y, lang if len(lang) <= 12 else lang[:11] + '…', 20)
    filled = max(1, round(18 * count / max(langs.values())))
    for j in range(18):
        color = colors[i] if j < filled else '#333654'
        svg.append(f'<rect x="{662+j*12}" y="{y-14}" width="9" height="14" fill="{color}"/>')
    text(914, y, count, 20, '', 'end')
if not langs:
    text(515, 125, 'No language data yet', 20, 'label')
svg.append('</svg>')
(Path(__file__).resolve().parents[1] / 'assets/activity.svg').write_text('\n'.join(svg) + '\n', encoding='utf-8')