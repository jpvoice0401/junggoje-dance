"""Append an actual performance record without replacing existing archive records."""
from pathlib import Path
from datetime import date
import json
import re
import sys

ROOT=Path(__file__).parent
DIST=ROOT/'dist'
if len(sys.argv)!=2:
    raise SystemExit('Usage: python add_archive_record.py <record.json>')
record=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
required=['id','title','edition','date','startTime','timezone','region','venue','organizer','supporters','participants','presenter','works','documents','photos','poster','summary','mediaNote','sourceNote']
missing=[key for key in required if key not in record]
if missing:raise SystemExit('Missing fields: '+', '.join(missing))
if not re.fullmatch(r'[a-z][a-z0-9]*(?:-[a-z0-9]+)*',record['id']):raise SystemExit('Use a stable lowercase ASCII record ID.')
date.fromisoformat(record['date'])
if not re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d',record['startTime']):raise SystemExit('Use HH:MM for startTime.')
if record['timezone']!='Asia/Seoul':raise SystemExit('This archive currently presents performances in Asia/Seoul.')
assets=[record['poster']]+[p['src'] for p in record['photos']]+[w['audio'] for w in record['works'] if w.get('audio')]
assets += [d[key] for d in record['documents'] for key in ['url','pdf']]
for asset in assets:
    resolved=(DIST/asset).resolve()
    if not resolved.is_relative_to(DIST.resolve()) or not resolved.is_file():raise SystemExit('Missing or unsafe archive asset: '+asset)
path=DIST/'performances.json'
archive=json.loads(path.read_text(encoding='utf-8'))
if any(r['id']==record['id'] for r in archive['records']):raise SystemExit('This ID already exists. Existing records were preserved.')
archive['records'].append(record)
temporary=path.with_suffix('.json.tmp')
temporary.write_text(json.dumps(archive,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
temporary.replace(path)
print('Added record: '+record['id'])
print('Permanent page: performance.html?id='+record['id'])
