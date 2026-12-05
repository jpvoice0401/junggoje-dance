from pathlib import Path
from hashlib import sha256
import re
root=Path(__file__).parent/'dist'
music_version=sha256((root/'ambient.js').read_bytes()).hexdigest()[:12]
story_version=sha256((root/'story.css').read_bytes()).hexdigest()[:12]
old='<span class="seal" aria-hidden="true">중고제<br>예무회</span>'
new='<img class="real-seal" src="assets/seal.png" alt="중고제 예무회 도장">'
for name in ['index.html','library.html','performance.html','archive.html']:
    p=root/name
    html=p.read_text(encoding='utf-8').replace(old,new)
    html=html.replace('</head>','<link rel="stylesheet" href="ambient.css"><script src="ambient.js" defer></script></head>') if 'ambient.css' not in html else html
    html=re.sub(r'src="ambient\.js(?:\?[^\"]*)?"',f'src="ambient.js?v={music_version}"',html)
    html=html.replace('</head>','<link rel="stylesheet" href="museum.css"></head>') if 'museum.css' not in html else html
    if name=='index.html' and 'story.css' in html:
        html=re.sub(r'<link rel="stylesheet" href="story\.css(?:\?[^\"]*)?">','',html).replace('</head>',f'<link rel="stylesheet" href="story.css?v={story_version}"></head>')
    html=html.replace('index.html#performances','archive.html').replace('index.html#heritage','index.html#artists')
    p.write_text(html,encoding='utf-8')
p=root/'performance.js'
js=p.read_text(encoding='utf-8').replace('index.html#performances','archive.html').replace('index.html#heritage','library.html#page-6')
p.write_text(js,encoding='utf-8')
print('Updated all archive navigation, authentic seal, and shared music controls.')
