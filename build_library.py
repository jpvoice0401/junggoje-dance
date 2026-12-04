"""Generate a complete, verifiable web edition from the supplied PDF."""
from pathlib import Path
from html import escape
import hashlib
import json
import re
import pymupdf
from PIL import Image
from io import BytesIO

ROOT=Path(__file__).parent
DIST=ROOT/'dist'
ASSETS=DIST/'assets'/'source'
ASSETS.mkdir(parents=True,exist_ok=True)
PDF=DIST/'assets'/'programme.pdf'
doc=pymupdf.open(PDF)
titles=['중고제예무회와 예인 소개','기획의 글','중고제 가무악, 충청이 길러낸 노래와 춤','네 권역의 소리와 세 가문의 춤','중고제 가무악의 전승 현황','한성준 가문의 예술 · 한성준','한성준의 후계자 · 한영숙','한영숙의 춤과 미학','심정순 가문의 예술 · 심정순','심정순의 예술과 심재덕','심재덕과 심상건','심화영의 생애와 승무','한영숙류 태평무 · 역사와 특징','한영숙류 태평무 · 미학과 박재희','한영숙류 태평무 · 홍지영','한영숙류 살풀이 · 역사와 미학','한영숙류 살풀이 · 정승희와 염현주','한영숙의 제자들','심화영류 승무 · 특징과 전승','심화영류 승무 · 전승의 현재','춤을 읽는 시간','참고자료']
sections=[('소개와 기획',1,2),('중고제 가무악',3,5),('한성준 가문',6,8),('심정순 가문',9,12),('한영숙류 태평무',13,15),('한영숙류 살풀이',16,18),('심화영류 승무',19,20),('맺음글과 참고자료',21,22)]
captions={6:['한성준'],7:['한성준'],8:['한영숙'],9:['심정순'],11:['심재덕','심상건'],12:['심화영'],13:['박재희'],14:['박재희와 홍지영'],16:['정승희'],17:['염현주'],18:['한영숙의 제자들: 왼쪽부터 박재희, 이애주, 정승희'],19:['심화영류 승무의 전승 현장']}
heading_lines={'중고제 춤을 읽다','기획의 글','중고제란','중고제 가무악의 세 갈래','중고제 춤의 가문','중고제 춤의 실제/오늘의 무대','<참고자료>','춤을 읽는 시간 - 중고제 춤의 현재를 만나다'}

def paragraphs(text):
    # Reflow only whitespace; preserve every non-whitespace source character.
    result=[]
    current=[]
    for line in text.splitlines():
        line=line.strip()
        if not line:continue
        heading=(line in heading_lines or bool(re.match(r'^(?:[1234]\. |[1234]\) |판소리:|춤:|기악:)',line)))
        footer=bool(re.match(r'^-\s*\d+\s*-$',line))
        if heading or footer:
            if current:result.append(' '.join(current));current=[]
            result.append(line)
        else:
            current.append(line)
            if line.endswith(('.', '다.', '다.”', '다.”)')) and len(' '.join(current))>130:
                result.append(' '.join(current));current=[]
    if current:result.append(' '.join(current))
    assert re.sub(r'\s','',''.join(result))==re.sub(r'\s','',text)
    return result

pages=[]
articles=[]
for index,page in enumerate(doc):
    number=index+1
    text=page.get_text('text',sort=True)
    pix=page.get_pixmap(matrix=pymupdf.Matrix(2.25,2.25),alpha=False)
    page_image=f'page-{number:02}.webp'
    Image.frombytes('RGB',[pix.width,pix.height],pix.samples).save(ASSETS/page_image,quality=91,method=6)
    figures=[]
    for j,block in enumerate(b for b in page.get_text('dict')['blocks'] if b['type']==1):
        name=f'figure-{number:02}-{j+1}.webp'
        im=Image.open(BytesIO(block['image'])).convert('RGB')
        im.thumbnail((1500,1500))
        im.save(ASSETS/name,quality=93,method=6)
        cap=captions.get(number,[])
        caption=cap[j] if j<len(cap) else f'자료집 {number}쪽 수록 사진'
        figures.append({'src':'assets/source/'+name,'caption':caption,'bbox':list(block['bbox'])})
    parts=paragraphs(text)
    pages.append({'number':number,'title':titles[index],'text':text,'paragraphs':parts,'facsimile':'assets/source/'+page_image,'figures':figures})
    paragraphs_html=''.join(f'<p>{escape(p)}</p>' for p in parts)
    figures_html=''.join(f'<figure><a href="{f["src"]}" target="_blank" rel="noopener"><img src="{f["src"]}" alt="{escape(f["caption"])}" loading="lazy"></a><figcaption>{escape(f["caption"])}</figcaption></figure>' for f in figures)
    table_note='<p class="source-table-note">이 쪽에는 표가 포함되어 있습니다. 원본 지면 보기에서 행·열과 원래 배치를 정확하게 확인할 수 있습니다.</p>' if number in (5,13,14) else ''
    note='<p class="source-table-note">원문에 포함된 미완성 약력 메모도 자료 기록으로 보존했습니다. 현재 인물 소개는 홈페이지의 예인 소개에서 확인할 수 있습니다.</p>' if '내용 아직 안줌' in text else ''
    articles.append(f'<article class="source-page" id="page-{number}" data-page="{number}" aria-labelledby="page-title-{number}"><div class="source-page-heading"><span>자료집 {number} / 22쪽</span><h2 id="page-title-{number}">{escape(titles[index])}</h2></div>{note}{table_note}<div class="source-readable"><div class="source-transcript">{paragraphs_html}</div>{f"<div class=\"source-figures\">{figures_html}</div>" if figures_html else ""}</div><figure class="source-facsimile"><a href="assets/source/{page_image}" target="_blank" rel="noopener"><img src="assets/source/{page_image}" alt="자료집 {number}쪽 원본 지면: {escape(titles[index])}" loading="lazy" width="1340" height="1895"></a><figcaption>자료집 {number}쪽 원본 · 사진을 선택하면 큰 지면이 열립니다.</figcaption></figure><a class="source-page-pdf" href="assets/programme.pdf#page={number}" target="_blank" rel="noopener">PDF에서 {number}쪽 열기</a></article>')

data={'id':'junggoje-dance-source','title':'중고제 춤을 읽다','pageCount':len(doc),'figureCount':sum(len(p['figures']) for p in pages),'sourceSha256':hashlib.sha256(PDF.read_bytes()).hexdigest(),'sections':[{'title':s,'start':a,'end':b} for s,a,b in sections],'pages':pages}
(DIST/'source-data.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'research/pdf-text.txt').write_text('\n\n'.join(f'===== PAGE {p["number"]} =====\n'+p['text'] for p in pages),encoding='utf-8')
nav=''.join(f'<details open><summary>{escape(s)}</summary>'+''.join(f'<a href="#page-{n}" data-source-page="{n}"><span>{n:02}</span>{escape(titles[n-1])}</a>' for n in range(a,b+1))+'</details>' for s,a,b in sections)
html='''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#0b1413"><title>자료집 전문 — 중고제 춤을 읽다 아카이브</title><meta name="description" content="자료집 22쪽 전체 텍스트와 수록 사진·표·캡션·각주·참고문헌. 원문 검색, 페이지별 읽기, 원본 지면 보기를 제공합니다."><link rel="icon" href="assets/favicon.svg"><link rel="stylesheet" href="styles.css"><link rel="stylesheet" href="archive.css"><script src="library.js" defer></script></head><body class="library-body"><a class="skip-link" href="#reader-main">본문 바로가기</a><header class="archive-header"><a class="brand" href="index.html"><span class="seal" aria-hidden="true">중고제<br>예무회</span><span>중고제 춤을 읽다<small>THE LIVING DANCE ARCHIVE</small></span></a><nav aria-label="자료실 메뉴"><a href="index.html#performances">공연 아카이브</a><a href="index.html#heritage">전승의 계보</a><a href="assets/programme.pdf" target="_blank" rel="noopener">PDF 원본</a></nav></header><div class="library-intro"><p class="eyebrow">THE COMPLETE SOURCE</p><h1>춤을 읽다,<br><em>기록의 모든 문장으로.</em></h1><p>『중고제 춤을 읽다』 자료집의 22쪽 전체를 담았습니다.<br>본문과 사진, 표와 캡션, 각주와 참고자료를 함께 읽어보세요.</p><span class="library-inventory">22쪽 전문 · FIGURE_COUNT점의 수록 사진 · 원본 지면 보존</span></div><div class="library-toolbar"><form id="source-search-form" role="search"><label for="source-search">자료집 전체 검색</label><div><input id="source-search" type="search" placeholder="예인·춤·장단·문헌을 검색하세요" autocomplete="off"><button type="submit">검색</button><button type="button" id="source-search-clear" hidden>지우기</button></div></form><div class="reader-options"><div role="group" aria-label="읽기 방식"><button id="view-text" aria-pressed="true">전문 읽기</button><button id="view-original" aria-pressed="false">원본 지면</button></div><label for="source-size">글자 크기<select id="source-size"><option value="16">기본</option><option value="18">크게</option><option value="20">더 크게</option></select></label></div></div><section class="source-search-results" id="source-search-results" aria-label="전체 검색 결과" hidden><h2 id="source-search-summary" role="status"></h2><div id="source-search-matches"></div></section><div class="reader-layout"><aside class="source-toc"><button id="toc-toggle" aria-expanded="false" aria-controls="toc-content">자료집 목차 · 22쪽</button><div id="toc-content"><p>자료집 목차</p>NAV</div></aside><main id="reader-main" class="reader-main" data-view="text"><div class="reader-controls"><label for="source-page-select">페이지<select id="source-page-select">OPTIONS</select></label><div><button id="read-single" aria-pressed="true">한 쪽씩</button><button id="read-all" aria-pressed="false">전체 이어 읽기</button></div></div><noscript><p>모든 원문이 아래에 표시됩니다. 목차를 선택해 원하는 쪽으로 이동할 수 있습니다.</p></noscript><div id="source-pages">ARTICLES</div><div class="page-navigation"><button id="source-prev">이전 쪽</button><span id="source-position" aria-live="polite">1 / 22</span><button id="source-next">다음 쪽</button></div><div class="source-preservation"><h3>원문을 보존하는 방식</h3><p>자료집의 전체 텍스트를 옮기고, 화면 읽기를 위해 줄바꿈과 공백을 조정했습니다. 원문의 오탈자·편집 메모·서로 다른 표기는 그대로 남겼습니다. 표의 구조와 사진 배치는 ‘원본 지면’에서 확인할 수 있으며, 원본 PDF도 함께 보존합니다.</p><a href="performance.html?id=seosan-2026">이 자료집이 연결된 서산편 공연 기록</a></div></main></div><footer class="archive-small-footer"><a href="index.html">중고제 춤을 읽다</a><p>기록을 읽고, 전통의 다음 시간을 잇습니다.</p><a href="index.html#performances">공연 아카이브</a></footer></body></html>'''
html=html.replace('FIGURE_COUNT',str(data['figureCount'])).replace('NAV',nav).replace('OPTIONS',''.join(f'<option value="{i+1}">{i+1}쪽 · {escape(t)}</option>' for i,t in enumerate(titles))).replace('ARTICLES',''.join(articles))
(DIST/'library.html').write_text(html,encoding='utf-8')
print(f'Generated full web edition: {len(pages)} pages, {data["figureCount"]} source figures, {sum(len(p["text"]) for p in pages):,} source text characters.')
