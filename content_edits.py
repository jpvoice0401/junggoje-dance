"""User-requested wording edits; the archived source PDF remains unchanged."""
import re

SOURCE_TEXT_EDITS={
    1:[('(중고제예무회 소개)','중고제예무회 소개')],
    3:[('전승되어 왔는데, 다음과 같다.','전승되어 왔다.')],
    5:[
        ('이애리가 보유자로 인정됨.','이애리가 보유자로 인정됨'),
        ('박재희가 보유자로 인정됨.','박재희가 보유자로 인정됨'),
        ('입춤에 최윤희가 인정됨.','입춤에 최윤희가 인정됨'),
    ],
    6:[('1) 그 내용은 다음과 같다.','')],
    16:[
        ('2. 한영숙류 살풀이','2. 한영숙류 살풀이춤'),
        ('1) 살풀이 춤의 역사와 의미','1) 살풀이춤의 역사와 의미'),
        ('2) 한영숙류 살풀이의 춤사위와 미학','2) 한영숙류 살풀이춤의 춤사위와 미학'),
    ],
}

def apply_content_edits(page,text):
    for old,new in SOURCE_TEXT_EDITS.get(page,[]):
        pattern=r'\s*'.join(re.escape(char) for char in old if not char.isspace())
        text=re.sub(pattern,new,text)
    return text
