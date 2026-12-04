from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin
import urllib.request
import re

class Page(HTMLParser):
    def __init__(self):super().__init__();self.css=[];self.headings=[]
    def handle_starttag(self,t,a):
        a=dict(a)
        if t=='link' and a.get('rel')=='stylesheet':self.css.append(a.get('href'))
        if t in ('h1','h2','h3','header','nav'):self.headings.append((t,a.get('class',''),a.get('id','')))
for name,url in [('moma','https://www.moma.org/'),('leeum','https://www.leeumhoam.org/leeum')]:
    try:
        html=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=25).read().decode('utf-8')
        p=Page();p.feed(html)
        Path('research/'+name+'-reference.html').write_text(html,encoding='utf-8')
        css=''
        for href in p.css[:12]:
            try:css+=urllib.request.urlopen(urljoin(url,href),timeout=15).read().decode('utf-8')+'\n'
            except Exception:pass
        Path('research/'+name+'-reference.css').write_text(css,encoding='utf-8')
        print(name,'CSS resources',p.css,'Heading classes',p.headings[:30])
        for pattern in ['font-size','grid-template-columns','padding','font-weight']:
            values=re.findall(r'(?:^|[;{])'+pattern+r':([^;}]+)',css)
            print(pattern,list(dict.fromkeys(values))[:60])
    except Exception as e:print(name,str(e))
