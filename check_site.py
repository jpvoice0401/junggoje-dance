from pathlib import Path
from html.parser import HTMLParser
import re
import urllib.request
from urllib.parse import urlsplit

root=Path('dist')
html=(root/'index.html').read_text(encoding='utf-8')
js=(root/'app.js').read_text(encoding='utf-8')
css=(root/'styles.css').read_text(encoding='utf-8')
class CheckHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs=[]
        self.ids=[]
        self.anchors=[]
    def handle_starttag(self,tag,attrs):
        data=dict(attrs)
        if 'id' in data:self.ids.append(data['id'])
        for key in ['src','href']:
            if key in data:
                value=data[key]
                if value.startswith('#'):self.anchors.append(value[1:])
                elif not value.startswith(('http','tel:')):self.refs.append(value)
parser=CheckHTML()
parser.feed(html)
missing=[r for r in parser.refs if not (root/urlsplit(r).path).is_file()]
broken_anchors=[a for a in parser.anchors if a not in parser.ids]
oversized=[p.name for p in root.rglob('*') if p.is_file() and p.stat().st_size>25*1024*1024]
for name in re.findall(r"(?:image|audio):'([^']+)'",js):
    filename=name if name.endswith('.mp3') else name+'.webp'
    if not (root/'assets'/filename).is_file():missing.append(filename)
assert not missing, missing
assert not broken_anchors,broken_anchors
assert not oversized, oversized
assert len(parser.ids)==len(set(parser.ids)), 'Duplicate HTML IDs'
assert css.count('{')==css.count('}'), 'Unbalanced CSS'
assert 'DTSTART:20261214T100000Z' in (root/'assets/junggoje-seosan.ics').read_text(encoding='utf-8')
for track in ['taepyeong-web.mp3','salpuri-web.mp3','seungmu.mp3']:
    req=urllib.request.Request('http://127.0.0.1:4173/assets/'+track,headers={'Range':'bytes=0-1023'})
    with urllib.request.urlopen(req) as response:
        assert response.status==206
        assert len(response.read())==1024
print(f'PASS: {len(parser.refs)} static links, {len(parser.anchors)} section links, dynamic assets, unique IDs, asset sizes, CSS structure, calendar time and all 3 audio range responses.')
