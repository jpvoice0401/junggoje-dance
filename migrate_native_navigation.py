from pathlib import Path
import json
import re

root=Path(__file__).parent
dist=root/'dist'
for name in ['archive.html','performance.html']:
    path=dist/name
    text=path.read_text(encoding='utf-8').replace('href="library.html"','href="index.html#junggoje"').replace('자료집 전문','중고제')
    path.write_text(text,encoding='utf-8')
p=dist/'archive-index.js'
s=p.read_text(encoding='utf-8').replace('자료집 전문 · 사진','춤과 전승 · 사진')
p.write_text(s,encoding='utf-8')
p=dist/'performance.js'
s=p.read_text(encoding='utf-8')
s=s.replace('href="${safeAsset(source.url)}">자료집 전문 읽기','href="index.html#artists">춤과 예인')
s=s.replace('href="${safeAsset(source.url)}#page-${Number(w.sourcePage)}">자료집에서 작품 전문 읽기','href="index.html#${safe(w.storyAnchor||\'artists\')}">춤의 역사와 전승 읽기')
links='<a href="index.html#junggoje"><span>JUNGGOJE</span><strong>중고제의 이야기</strong><small>충청이 길러낸 소리와 춤, 가무악의 세계</small></a><a href="index.html#artists"><span>ARTISTS & DANCE</span><strong>춤과 예인</strong><small>태평무·살풀이·승무의 역사와 미학</small></a><a href="index.html#heritage"><span>THE LINEAGE</span><strong>전승의 맥</strong><small>명인과 가문, 스승과 제자의 이어짐</small></a>'
if '${record.documents.map(d=>' in s:
    start=s.index('${record.documents.map(d=>')
    end=s.index('</div><p class="source-note">',start)
    s=s[:start]+links+s[end:]
s=s.replace('DOCUMENTS & CONNECTIONS','STORIES & CONNECTIONS').replace('이 공연에 연결된 자료','이 공연에 이어지는 이야기')
s=s.replace('춤의 역사와 전승 읽기','춤 이야기 이어읽기').replace('href="library.html#page-6"','href="index.html#heritage"')
p.write_text(s,encoding='utf-8')
p=dist/'performances.json'
archive=json.loads(p.read_text(encoding='utf-8'))
for record in archive['records']:
    for document in record['documents']:
        document['title']='중고제의 이야기와 춤의 전승'
        document['url']='index.html'
    for work in record['works']:
        work['storyAnchor']={'홍지영':'hong-story','염현주':'yeom-story','이애리':'lee-story'}.get(work['artist'],'artists')
p.write_text(json.dumps(archive,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
legacy='''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>중고제 춤을 읽다</title><link rel="stylesheet" href="styles.css"><link rel="stylesheet" href="museum.css"><script src="legacy-reader.js" defer></script></head><body><main style="padding:40px"><h1>중고제 춤을 읽다</h1><p>춤의 이야기는 사이트 본문에서 이어집니다.</p><a href="index.html">중고제 춤을 읽다로 이동</a></main></body></html>'''
(dist/'library.html').write_text(legacy,encoding='utf-8')
print('Removed reader navigation and PDF promotion. Existing page links redirect to thematic website sections.')
