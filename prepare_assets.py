from pathlib import Path
import pymupdf
from PIL import Image, ImageOps, ImageDraw
import shutil
import sys

if len(sys.argv) != 2:
    raise SystemExit('Usage: python prepare_assets.py <original-assets-directory>')
src = Path(sys.argv[1])
out = Path(__file__).parent
research = out / 'research'
assets = out / 'dist/assets'
doc = pymupdf.open(src / '중고제 춤을 읽다 최종.pdf')
text = '\n\n'.join(f'===== PAGE {i+1} =====\n' + page.get_text(sort=True) for i, page in enumerate(doc))
(research / 'pdf-text.txt').write_text(text, encoding='utf-8')
for i, page in enumerate(doc):
    page.get_pixmap(matrix=pymupdf.Matrix(1.3, 1.3)).save(research / f'page-{i+1:02}.png')
mapping = {'1.jpg':'hero', '태평무 1.jpg':'taepyeong', '태평무 5.jpg':'taepyeong-portrait', '태평무 6.jpg':'taepyeong-6', '살풀이 1.jpg':'salpuri', '살풀이 3.jpg':'salpuri-3', '살풀이 6.jpg':'salpuri-6', '승무 1.jpg':'seungmu', '승무 2.jpg':'seungmu-2', '염현주.jpg':'yeom', '이애리.jpg':'lee', '최혜진.jpg':'choi', '황지영.jpg':'hong-source', '무용가 단체사진.jpg':'dancers', '단체사진(이론가).jpg':'group', '염현주 홍지영 이애리 최혜진.jpg':'people', '중고제 포스터 인쇄-01.jpg':'poster-mono', '중고제 포스터 인쇄(최종)-02.jpg':'poster-final'}
for original, name in mapping.items():
    im = ImageOps.exif_transpose(Image.open(src / original)).convert('RGB')
    im.thumbnail((1920, 2400))
    im.save(assets / f'{name}.webp', quality=88, method=6)
shutil.copy2(src / '중고제 춤을 읽다 최종.pdf', assets / 'programme.pdf')
for original,name in [('TalkAudio_살풀이춤(한영숙류).mp3','salpuri.mp3'),('태평무공연용.mp3','taepyeong.mp3'),('짧은승무.wav','seungmu.wav')]:
    shutil.copy2(src/original, assets/name)
thumbs=[]
for i in range(len(doc)):
    im=Image.open(research/f'page-{i+1:02}.png').convert('RGB')
    im.thumbnail((390,540))
    tile=Image.new('RGB',(420,580),'#dddddd')
    tile.paste(im,((420-im.width)//2,20))
    ImageDraw.Draw(tile).text((12,555),f'PDF PAGE {i+1}',fill='black')
    thumbs.append(tile)
cols=3
sheet=Image.new('RGB',(cols*420,((len(thumbs)+cols-1)//cols)*580),'white')
for i,tile in enumerate(thumbs):sheet.paste(tile,((i%cols)*420,(i//cols)*580))
sheet.save(research/'pdf-contact.jpg')
print(f'Prepared {len(doc)} PDF pages and {len(mapping)} photographs.')
