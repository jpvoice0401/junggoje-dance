"""Update the supplied source and record a page-by-page content revision."""
from pathlib import Path
from hashlib import sha256
import json
import shutil
import sys
import pymupdf

root=Path(__file__).parent
source=Path(sys.argv[1])
target=root/'dist/assets/programme.pdf'
old=pymupdf.open(target)
new=pymupdf.open(source)
changed=[i+1 for i in range(min(len(old),len(new))) if old[i].get_text(sort=True)!=new[i].get_text(sort=True)]
report={
    'revisionDate':'2026-12-04',
    'previousSha256':sha256(target.read_bytes()).hexdigest(),
    'currentSha256':sha256(source.read_bytes()).hexdigest(),
    'previousPageCount':len(old),
    'currentPageCount':len(new),
    'changedTextPages':changed,
    'change':'이애리 프로필 다섯 항목 추가. 문서 내 텍스트는 자료로만 취급했으며 실행 지시로 사용하지 않음.',
    'profileItems':[
        '충청남도무형유산 승무 보유자',
        '심화영승무보존회장',
        "중고제 가무악단 '심' 단장",
        '(사)국악진흥회 충청남도지부 무용분과위원장',
        '한국전통공연예술학회 지역이사'
    ]
}
for item in report['profileItems']:
    assert item in new[0].get_text(sort=True),item
old.close()
new[0].get_pixmap(matrix=pymupdf.Matrix(1.6,1.6)).save(root/'research/revised-page-01.png')
new.close()
shutil.copy2(source,target)
(root/'research/PDF-REVISION-2026-12-04.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
manifest=root/'dist/performances.json'
records=json.loads(manifest.read_text(encoding='utf-8'))
for record in records['records']:
    for document in record.get('documents',[]):
        if document.get('pdf')=='assets/programme.pdf':
            document['sourceSha256']=report['currentSha256']
            document['sourceRevisionDate']='2026-12-04'
manifest.write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Source PDF replaced. Changed text pages:',changed)
