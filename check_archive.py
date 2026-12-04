"""Check that all source content lives in the native website, not a PDF reader."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote,urlsplit
from hashlib import sha256
import json
import re
import pymupdf
from content_edits import apply_content_edits

root=Path('dist')
doc=pymupdf.open(root/'assets/programme.pdf')
data=json.loads((root/'source-data.json').read_text(encoding='utf-8'))
mapping=json.loads(Path('research/NATIVE-CONTENT-MAP.json').read_text(encoding='utf-8'))
assert len(doc)==data['pageCount']==mapping['pageCount']==22
assert data['sourceSha256']==sha256((root/'assets/programme.pdf').read_bytes()).hexdigest()
norm=lambda text:re.sub(r'\s','',text)

class Site(HTMLParser):
    def __init__(self):
        super().__init__();self.refs=[];self.ids=[];self.pieces={};self.span_stack=[];self.current=None;self.profile_sizes=[];self.in_profile=False;self.profile_count=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        for key in ('src','href'):
            if key in a:self.refs.append(a[key])
        if tag=='span':
            self.span_stack.append(self.current)
            if 'data-content-id' in a:
                self.current=a['data-content-id']
                assert self.current not in self.pieces,'Content duplicated: '+self.current
                self.pieces[self.current]=''
        if tag=='ul' and a.get('class')=='profile-lines':self.in_profile=True;self.profile_count=0
        if tag=='li' and self.in_profile:self.profile_count+=1
    def handle_endtag(self,tag):
        if tag=='span':self.current=self.span_stack.pop()
        if tag=='ul' and self.in_profile:self.profile_sizes.append(self.profile_count);self.in_profile=False
    def handle_data(self,text):
        if self.current:self.pieces[self.current]+=text

home=(root/'index.html').read_text(encoding='utf-8')
site=Site();site.feed(home)
assert set(site.pieces)==set(mapping['pieces'])
for key,piece in mapping['pieces'].items():assert norm(site.pieces[key])==norm(piece['text']),key
for number,page in enumerate(doc,1):
    raw=page.get_text()
    raw='\n'.join(line for line in raw.splitlines() if not re.fullmatch(r'\s*-\s*\d+\s*-\s*',line))
    if number==1:raw=re.sub(r'(?m)^[*\-]\s*','',raw)
    actual=''.join(site.pieces[key] for key,piece in mapping['pieces'].items() if piece['page']==number)
    expected,rendered=Counter(norm(apply_content_edits(number,raw))),Counter(norm(actual))
    assert expected==rendered,{'page':number,'missing':dict(expected-rendered),'extra':dict(rendered-expected)}
figures=[figure['src'] for page in data['pages'] for figure in page['figures']]
assert len(figures)==13
for figure in figures:assert home.count('src="'+figure+'"')==1,figure
assert site.profile_sizes==[5,5,5,5],site.profile_sizes
assert home.count('<table>')==2,'Expected transmission table and combined dance comparison table'
assert len(site.ids)==len(set(site.ids))
assert '자료집 전문' not in home and 'library.html' not in home
assert 'source-page-select' not in home and '원본 지면' not in home
assert all(f'id="{key}"' in home for key in ['planning','junggoje','hong-story','yeom-story','lee-story','heritage','references'])
for file in ['index.html','archive.html','performance.html','library.html']:
    parsed=Site();parsed.feed((root/file).read_text(encoding='utf-8'))
    for ref in parsed.refs:
        if ref.startswith(('http:','https:','tel:','data:')):continue
        parts=urlsplit(ref);path=unquote(parts.path)
        target=root/path if path else root/file
        assert target.is_file(),f'{file}: missing {ref}'
        if parts.fragment and target.suffix=='.html':
            target_site=Site();target_site.feed(target.read_text(encoding='utf-8'))
            assert parts.fragment in target_site.ids,f'{file}: missing anchor {ref}'
records=json.loads((root/'performances.json').read_text(encoding='utf-8'))['records']
for record in records:
    assert len({r['id'] for r in records})==len(records)
    paths=[record['poster']]+[p['src'] for p in record['photos']]+[w['audio'] for w in record['works'] if w.get('audio')]+[d[k] for d in record['documents'] for k in ['url','pdf']]
    for path in paths:assert (root/path).is_file(),path
    for work in record['works']:assert work['storyAnchor'] in site.ids
assert (root/'assets/PretendardVariable.woff2').read_bytes()[:4]==b'wOF2'
assert not [p.name for p in root.rglob('*') if p.is_file() and p.stat().st_size>25*1024*1024]
print(f'PASS: content of all 22 PDF pages with explicit user wording edits is rendered in native website sections ({len(site.pieces)} verified text pieces); all 13 source pictures and 2 semantic tables; four profiles each have 5 separate list items; all site links resolve.')
