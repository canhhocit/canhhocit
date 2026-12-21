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
svg = ['''<svg xmlns="http://www.w3.org/2000/svg" width="800" height="318" viewBox="0 0 800 318" role="img" aria-labelledby="title"><title id="title">Public repository snapshot and most common primary languages</title><style>text{font-family:monospace;fill:#d7eee0}.muted{fill:#adc3b7}.bg{fill:#101c17}.on{fill:#64d994}.off{fill:#293d32}@media(prefers-color-scheme:light){text{fill:#112e20}.muted{fill:#375843}.bg{fill:#edf6ef}.on{fill:#137443}.off{fill:#c5d9cb}}@keyframes rise{from{opacity:0}to{opacity:1}}@media(prefers-reduced-motion:no-preference){.on{animation:rise .65s backwards}}</style><rect class="bg" width="800" height="318" rx="16"/>''']


def text(x, y, value, size=20, cls=''):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" class="{cls}">{escape(str(value))}</text>')


text(28, 38, 'PUBLIC REPOSITORIES  /  FIELD NOTES', 20)
text(610, 38, today, 18, 'muted')
for i, (label, value) in enumerate([('Original repos', len(repos)), ('Primary languages', len(langs)), ('Stars received', sum(r['stargazers_count'] for r in repos))]):
    x = 28 + i * 260
    text(x, 106, value, 50)
    text(x, 137, label, 19, 'muted')
text(28, 188, 'MOST USED  /  by repository count', 19)
for i, (lang, count) in enumerate(langs.most_common(3)):
    y = 206 + i * 34
    text(28, y + 18, lang)
    for j in range(24):
        cls = 'on' if j < max(1, round(24 * count / max(langs.values()))) else 'off'
        svg.append(f'<rect class="{cls}" style="animation-delay:{j * 18}ms" x="{224+j*20}" y="{y}" width="16" height="16" rx="3"/>')
    text(726, y + 16, count, 18)
svg.append('</svg>')
(Path(__file__).resolve().parents[1] / 'assets/activity.svg').write_text('\n'.join(svg), encoding='utf-8')
