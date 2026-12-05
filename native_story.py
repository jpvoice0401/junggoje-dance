"""Compose the PDF's complete contents as native, thematic website sections."""
from collections import Counter
from html import escape
from pathlib import Path
import json
import re
import pymupdf
from content_edits import SOURCE_TEXT_EDITS, apply_content_edits

ROOT=Path(__file__).parent
DIST=ROOT/'dist'

def normalize(text):return re.sub(r'\s','',text)

class Story:
    def __init__(self):
        self.pdf=pymupdf.open(DIST/'assets/programme.pdf')
        self.source=json.loads((DIST/'source-data.json').read_text(encoding='utf-8'))
        self.pieces={}
        self.expected={}
        self.tables={}
        self.lines={}
        self.captions={}
        self.figure_count=0
        self.serial=0
        self.first_page()
        for number in range(2,len(self.pdf)+1):self.extract_page(number)

    def piece(self,page,text,kind='text'):
        text=apply_content_edits(page,text)
        self.serial+=1
        key=f'content-{page}-{self.serial}'
        self.pieces[key]={'page':page,'text':text,'kind':kind}
        return f'<span data-content-id="{key}">{escape(text)}</span>'

    def first_page(self):
        raw=[s.strip() for s in self.pdf[0].get_text().splitlines() if s.strip() and not re.fullmatch(r'-\s*1\s*-',s.strip())]
        names=['홍지영','염현주','최혜진','이애리']
        indexes=[raw.index(name) for name in names]
        self.book_title=self.piece(1,raw[0])
        self.association_heading=self.piece(1,raw[1])
        self.association_text=self.piece(1,' '.join(raw[2:indexes[0]]).replace('단아하 고','단아하고'))
        self.profiles={}
        for i,name in enumerate(names):
            start=indexes[i]
            end=indexes[i+1] if i+1<len(names) else len(raw)
            items=[re.sub(r'^[*\-]\s*','',s) for s in raw[start+1:end]]
            assert len(items)==5,(name,items)
            self.profiles[name]={'name':self.piece(1,name,'profile-name'),'items':[self.piece(1,item,'profile-item') for item in items]}
        self.expected[1]=''.join(re.sub(r'^[*\-]\s*','',s) for s in raw)

    def extract_page(self,number):
        page=self.pdf[number-1]
        lines=[]
        for block in page.get_text('dict')['blocks']:
            if block['type']!=0:continue
            for line in block['lines']:
                text=''.join(s['text'] for s in line['spans'])
                if not text.strip() or re.fullmatch(r'-\s*\d+\s*-',text.strip()):continue
                lines.append({'text':text,'box':line['bbox'],'size':max(s['size'] for s in line['spans']),'page':number})
        self.expected[number]=''.join(l['text'] for l in lines)
        tables=[]
        if number in (5,13,14):
            for table in page.find_tables().tables:
                tables.append({'box':table.bbox,'rows':table.extract(),'page':number})
        self.tables[number]=tables
        kept=[]
        for line in lines:
            rect=pymupdf.Rect(line['box']);center=pymupdf.Point((rect.x0+rect.x1)/2,(rect.y0+rect.y1)/2)
            if any(pymupdf.Rect(t['box']).contains(center) for t in tables):continue
            caption=None
            for figure in self.source['pages'][number-1]['figures']:
                if normalize(line['text']).replace('：',':')==normalize(figure['caption']).replace('：',':'):
                    caption=figure['src'];break
            if caption:
                self.captions[caption]=(number,line['text'])
            else:kept.append(line)
        self.lines[number]=sorted(kept,key=lambda l:(round(l['box'][1]/3),l['box'][0]))

    def profile(self,name):
        return '<ul class="profile-lines">'+''.join('<li>'+item+'</li>' for item in self.profiles[name]['items'])+'</ul>'

    def figures(self,numbers):
        output=[]
        for number in numbers:
            for figure in self.source['pages'][number-1]['figures']:
                self.figure_count+=1
                caption=figure['caption']
                if figure['src'] in self.captions:
                    page,text=self.captions[figure['src']]
                    caption=self.piece(page,text,'caption')
                else:caption=escape(caption)
                output.append(f'<figure><img src="{figure["src"]}" alt="{escape(figure["caption"])}" loading="lazy"><figcaption>{caption}</figcaption></figure>')
        return '<div class="story-figures">'+''.join(output)+'</div>' if output else ''

    def table(self,tables):
        rows=[]
        for table in tables:
            for row in table['rows']:
                rows.append((table['page'],row))
        header=rows[0][1]
        # The second portion of the Taepyeongmu comparison has no repeated header.
        output='<div class="native-table" role="region" aria-label="전승 및 춤의 비교" tabindex="0"><table><thead><tr>'
        clean_cell=lambda cell:(cell or '').replace('시도\n중','시도 중').replace('\n','')
        output+=''.join('<th scope="col">'+self.piece(rows[0][0],clean_cell(cell),'table-cell')+'</th>' for cell in header)
        output+='</tr></thead><tbody>'
        for page,row in rows[1:]:
            output+='<tr>'+''.join(f'<td data-label="{escape(header[i] or "")}">'+self.piece(page,clean_cell(cell),'table-cell')+'</td>' for i,cell in enumerate(row))+'</tr>'
        return output+'</tbody></table></div>'

    def reading(self,numbers):
        output=[];footnotes=[];pending=[];pending_heading=[];previous=None
        def flush():
            if pending:
                paragraph=''.join(pending)
                class_attr=' class="historical-dance-list"' if numbers==[6,7,8] and '왕의춤, 영의정춤' in paragraph else ''
                output.append('<p'+class_attr+'>'+paragraph+'</p>');pending.clear()
        def flush_heading():
            if pending_heading:
                output.append('<h3>'+''.join(pending_heading)+'</h3>');pending_heading.clear()
        for number in numbers:
            events=list(self.lines[number])
            for table in self.tables[number]:
                if number==14 and 13 in numbers:continue
                table_list=[table]
                if number==13 and 14 in numbers:table_list+=self.tables[14]
                events.append({'table':table_list,'box':table['box'],'page':number})
            events.sort(key=lambda e:(round(e['box'][1]/3),e['box'][0]))
            for line in events:
                if 'table' in line:
                    flush();flush_heading();output.append(self.table(line['table']));previous=None;continue
                text=line['text']
                heading_continuation=number==19 and text.strip()=='로 이어지는 전승 계보'
                heading=heading_continuation or line['size']>=11.8 or bool(re.match(r'^(?:\d+[.)]\s|판소리:|춤:|기악:|중고제란\s*$|중고제 가무악의 세 갈래)',text.strip()))
                is_footnote=line['size']<9.5
                if heading:
                    text=re.sub(r'^(판소리|춤|기악)\s*:\s*',r'\1 : ',text)
                value=self.piece(number,text,'footnote' if is_footnote else 'heading' if heading else 'paragraph')
                if is_footnote:
                    footnotes.append(value);continue
                if heading:
                    flush()
                    if not heading_continuation and previous and (previous['page']!=number or abs(line['box'][1]-previous['box'][1])>24 or previous.get('size',0)<11.8):flush_heading()
                    pending_heading.append(value)
                else:
                    flush_heading()
                    if previous and previous['page']==number and line['box'][1]-previous['box'][1]>24:flush()
                    pending.append(value)
                    if re.search(r'[.。!?][’”\"]?\s*$',text):flush()
                previous=line
        flush();flush_heading()
        if footnotes:output.append('<aside class="story-footnotes">'+''.join(footnotes)+'</aside>')
        return '<div class="story-reading">'+''.join(output)+'</div>'

    def section(self,numbers):
        content=self.figures(numbers)+self.reading(numbers)
        if numbers==[3]:
            for old,new in [('되던 판소리','되던<br> 판소리'),('그래서 한 가문의','그래서 한<br> 가문의'),('갈라져 나왔다.','갈라져 나왔다.<br>')]:
                content=content.replace(old,new,1)
        if numbers==[4]:
            for boundary in ('한 소리다.','중심으로 한다.','명창을 길렀다.','승무를 정립하였다.','이름을 날렸다.','등을 남겼다.','춤으로 이어졌다.','명인이었다.','이끌었다.'):
                content=content.replace(boundary,boundary+'<br>',1)
        if numbers==[19,20]:
            content=content.replace('하는데 이','하는데<br class="seungmu-desktop-break"> 이',1)
            for phrase in ('전수자, 보존회원','이애리는 심화영으로부터'):
                content=content.replace(phrase,'<span class="seungmu-mobile-group">'+phrase+'</span>',1)
            content=content.replace('보존회원</span>으로','보존회원</span><wbr class="seungmu-mobile-word-break">으로',1)
        if numbers==[16,17,18]:
            content=content.replace('싶어라」,','싶어라」,<br>',1)
        return content

    def verify(self):
        for number in range(1,23):
            actual=''.join(p['text'] for p in self.pieces.values() if p['page']==number)
            expected=Counter(normalize(apply_content_edits(number,self.expected[number])));rendered=Counter(normalize(actual))
            assert expected==rendered,{'page':number,'missing':dict(expected-rendered),'extra':dict(rendered-expected)}
        assert self.figure_count==13,self.figure_count
        (ROOT/'research/NATIVE-CONTENT-MAP.json').write_text(json.dumps({'pageCount':22,'sourceFigureCount':self.figure_count,'editorialCorrections':SOURCE_TEXT_EDITS,'pieces':self.pieces},ensure_ascii=False,indent=2),encoding='utf-8')

def compose_home(html,artists):
    story=Story()
    html=html.replace('PDF 자료집 전문과 공연 아카이브를 함께 보존합니다.','중고제의 역사와 춤, 예인의 삶과 전승을 한자리에서 읽습니다.')
    html=html.replace('<h1 id="poster-title">중고제<br>춤을 읽다</h1>',f'<h1 id="poster-title">{story.book_title}</h1>')
    html=html.replace('<a href="library.html">자료집 전문</a>','<a href="#junggoje">중고제</a><a href="#heritage">전승의 맥</a>')
    html=re.sub(r'<nav id="home-nav".*?</nav>','<nav id="home-nav" aria-label="주 메뉴"><a href="#junggoje">중고제</a><a href="#artists">예인</a><a href="#heritage">전승의 맥</a><a href="#visit">공연 안내</a><a href="archive.html">공연 기록</a></nav>',html,flags=re.S)
    planning_text=story.section([2]).replace('</h3>','</h3><p class="story-author">최혜진 교수</p>',1)
    planning_text=planning_text.replace('전승의 계보</span>','전승의 계보</span><br>',1)
    planning_text=planning_text.replace('예술이 아니다.','예술이 아니다.<br>',1)
    presenter=f'<aside class="planning-presenter" aria-label="진행과 해설 최혜진"><img src="assets/choi.webp" alt="최혜진 교수" width="125" height="175" loading="lazy"><p class="presenter-role">진행 · 해설</p><h3>{story.profiles["최혜진"]["name"]}</h3>{story.profile("최혜진")}</aside>'
    planning=f'<section class="story-introduction" id="planning"><p class="story-kicker">춤을 읽는 시작</p>{presenter}{planning_text}</section>'
    roots=f'''<section class="story-roots" id="junggoje"><div class="story-section-heading"><p class="story-kicker">CHUNGCHEONG · SONG, DANCE & MUSIC</p><h2>중고제, 충청이 길러낸 예술</h2><p>노래와 춤, 장단과 풍류.<br>서로의 숨결을 나누며 이어진 예술의 세계입니다.</p></div><div class="story-topic-list"><details><summary>중고제와 가무악</summary>{story.section([3])}</details><details><summary>네 권역의 소리, 세 가문의 춤</summary>{story.section([4])}</details><details><summary>오늘로 이어지는 전승의 현황</summary>{story.section([5])}</details></div></section>'''
    html=re.sub(r'<section class="home-opening".*?</section>',planning+roots,html,flags=re.S)
    chapters=[]
    ranges={'hong':[13,14,15],'yeom':[16,17,18],'lee':[19,20]}
    for artist in artists:
        key=artist['id'];name=artist['name'];work=artist['work']
        profile_name=story.profiles[name]['name']
        chapters.append(f'''<section class="artist-chapter" id="{key}" aria-labelledby="{key}-name"><figure class="chapter-portrait"><img src="assets/{artist['image']}.webp" alt="{work} 공연 복식의 {name}" width="1614" height="2400" loading="lazy"><figcaption>{work} · {name}</figcaption></figure><div class="chapter-story"><p class="chapter-role">{work}</p><h2 id="{key}-name">{profile_name}</h2><h3>{artist['title']}</h3><p>{artist['intro']}</p><div class="chapter-lineage"><span>이어지는 춤의 맥</span><p>{artist['lineage']}</p></div><details><summary>춤을 보는 시선</summary><p>{artist['point']}</p></details><div class="artist-profile"><h3>예인 소개</h3>{story.profile(name)}</div></div><details class="artist-work-story" id="{key}-story"><summary>{work} · 춤 이야기 이어읽기</summary>{story.section(ranges[key])}</details></section>''')
    html=html.replace('CHAPTERS',''.join(chapters))
    heritage=f'''<section class="story-heritage" id="heritage"><div class="story-section-heading"><p class="story-kicker">BODIES, PEOPLE & LINEAGES</p><h2>춤을 이어 온 사람들</h2><p>한 시대를 살아낸 몸의 기억이<br>다음 사람의 춤으로 이어집니다.</p></div><div class="story-topic-list"><details id="han-family"><summary>한성준 가문의 예술 · 한성준과 한영숙</summary>{story.section([6,7,8])}</details><details id="sim-family"><summary>심정순 가문의 예술 · 서산의 가무악과 심화영</summary>{story.section([9,10,11,12])}</details></div></section>'''
    html=html.replace('<section class="home-visit"',heritage+'<section class="home-visit"',1)
    closing_text=story.section([21])
    for boundary in ('한국춤의','명인들의','관객의','다시 살아난다.'):
        closing_text=closing_text.replace(boundary,boundary+'<br>',1)
    closing_text=closing_text.replace('예인 가문의 전통을','예인 가문의 전통을<br class="closing-desktop-break">',1)
    closing_text=closing_text.replace('춤이다.','춤이다.<br class="closing-mobile-break">',1)
    closing=f'<section class="story-closing" id="closing">{closing_text}</section>'
    association=f'<section class="story-association" id="association"><img src="assets/seal.png" alt="중고제 예무회 도장" width="75" height="72"><div><h2>{story.association_heading}</h2><p>{story.association_text}</p></div></section>'
    references=f'<section class="story-references"><details id="references"><summary>참고문헌</summary>{story.section([22])}</details></section>'
    html=re.sub(r'<section class="home-preservation".*?</section>',closing+association+references,html,flags=re.S)
    html=html.replace('<a href="library.html">원문 자료실</a>','<a href="#references">참고문헌</a>')
    html=html.replace('<link rel="stylesheet" href="ambient.css">','<link rel="stylesheet" href="ambient.css"><link rel="stylesheet" href="story.css">')
    html=html.replace('<a href="#artists">예인</a>','<a href="#artists">춤과 예인</a>')
    story.verify()
    return html
