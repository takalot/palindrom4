"""Builds data/torah.js and data/nach.js.

Usage: python3 tools/build_data.py <MAM-simple dir> <hebcal aliyot.json.js>
Text: github.com/bdenckla/MAM-basics (MAM-simple). Portions: npm @hebcal/leyning.
The written form (ketiv) is used, because the app searches letters.
"""
import json, re, sys

MAM, ALIYOT = sys.argv[1:3]
TORAH = [('Gen', 'בראשית'), ('Exod', 'שמות'), ('Lev', 'ויקרא'), ('Num', 'במדבר'), ('Deut', 'דברים')]
NACH_FILES = ['Josh', 'Judg', '1Sam-2Sam', '1Kgs-2Kgs', 'Isa', 'Jer', 'Ezek', 'Hos-Mal', 'Ps', 'Prov',
              'Job', 'Song', 'Ruth', 'Lam', 'Eccl', 'Esth', 'Dan', 'Ezra-Neh', '1Chr-2Chr']
NAMES = {
    'Josh': 'יהושע', 'Judg': 'שופטים', '1Sam': 'שמואל א', '2Sam': 'שמואל ב', '1Kgs': 'מלכים א', '2Kgs': 'מלכים ב',
    'Isa': 'ישעיהו', 'Jer': 'ירמיהו', 'Ezek': 'יחזקאל', 'Hos': 'הושע', 'Joel': 'יואל', 'Amos': 'עמוס',
    'Obad': 'עובדיה', 'Jonah': 'יונה', 'Mic': 'מיכה', 'Nah': 'נחום', 'Hab': 'חבקוק', 'Zeph': 'צפניה', 'Hag': 'חגי',
    'Zech': 'זכריה', 'Mal': 'מלאכי', 'Ps': 'תהלים', 'Prov': 'משלי', 'Job': 'איוב', 'Song': 'שיר השירים',
    'Ruth': 'רות', 'Lam': 'איכה', 'Eccl': 'קהלת', 'Esth': 'אסתר', 'Dan': 'דניאל', 'Ezra': 'עזרא', 'Neh': 'נחמיה',
    '1Chr': 'דברי הימים א', '2Chr': 'דברי הימים ב'}
PARASHOT = ('בראשית,נח,לך לך,וירא,חיי שרה,תולדות,ויצא,וישלח,וישב,מקץ,ויגש,ויחי,'
            'שמות,וארא,בא,בשלח,יתרו,משפטים,תרומה,תצוה,כי תשא,ויקהל,פקודי,'
            'ויקרא,צו,שמיני,תזריע,מצורע,אחרי מות,קדושים,אמור,בהר,בחוקותי,'
            'במדבר,נשא,בהעלותך,שלח לך,קורח,חוקת,בלק,פינחס,מטות,מסעי,'
            'דברים,ואתחנן,עקב,ראה,שופטים,כי תצא,כי תבוא,נצבים,וילך,האזינו,וזאת הברכה').split(',')

JOIN = {'verse', 'slh-word', 'scrdfftar', 'sdt-target', 'kq-k', 'kq-trivial', 'cant-alef'}
LEAF = {'text', 'letter-large', 'letter-small', 'letter-hung', 'silluq-before-meteg', 'kq-k-velo-q'}
SPACE = {'spi-samekh2', 'spi-samekh3', 'spi-pe2', 'spi-pe3', 'shirah-space', 'spi-invnun'}
DROP = {'sdt-note', 'good-ending', 'kq-q-velo-k'}


def text(n):
    t = n['type']
    if t in DROP: return ''
    if t in SPACE: return ' '
    if t == 'lp-legarmeih': return '׀'
    if t == 'lp-paseq': return '׀ '
    if t in ('implicit-maqaf', 'kq-k-velo-q-maq'): return '־'
    if t == 'scrdfftar':  # the source notes the common Sephardi/Ashkenazi spelling where its base text differs
        note = next(c for c in n['contents'] if c['type'] == 'sdt-note').get('text', '')
        m = re.fullmatch(r'בספרי ספרד (?:ורוב ספרי |ו)אשכנז (\S+)', note)
        if m: return m[1]
    if t == 'kq': return ''.join(text(c) for c in n['contents'] if c['type'] == 'kq-k')
    if t == 'cant-all-three': return next(text(c) for c in n['contents'] if c['type'] == 'cant-alef')
    if t in JOIN or t in LEAF:
        return n['text'] if 'text' in n else ''.join(text(c) for c in n['contents'])
    raise ValueError('unknown element ' + t)


def clean(s):
    s = re.sub(r'[^֑-ׇׅא-ת ]', '', s)
    return re.sub(r' +', ' ', s).strip()


def books(name):
    for b in json.load(open(f'{MAM}/json-vtrad-mam/{name}.json', encoding='utf8'))['contents']:
        if b['type'] != 'book39': continue
        chapters = [[clean(text(v)) for v in c['contents'] if v['type'] == 'verse']
                    for c in b['contents'] if c['type'] == 'chapter']
        yield b['osisID'], chapters


FINALS = str.maketrans('ךםןףץ', 'כמנפצ')
ALEF22 = 'אבגדהוזחטיכלמנסעפצקרשת'
ASCII = {h: chr(97 + i) for i, h in enumerate(ALEF22)}
letters = lambda s: ''.join(ASCII[c] for c in s.translate(FINALS) if c in ASCII)

torah = [next(books(f))[1] for f, _ in TORAH]
src = open(ALIYOT, encoding='utf8').read()
src = src[src.index('{'):src.rindex('}') + 1]
import subprocess
ali = json.loads(subprocess.run(['node', '-e', f'console.log(JSON.stringify({src}))'], capture_output=True, text=True, check=True).stdout)
singles = sorted((a for a in ali.values() if isinstance(a.get('num'), int)), key=lambda a: a['num'])
assert len(singles) == 54 == len(PARASHOT)
cv = lambda s: [int(x) for x in s.split(':')]
parashot = [[n, a['book'] - 1, *cv(a['fullkriyah']['1'][0]), *cv(a['fullkriyah']['7'][1])] for n, a in zip(PARASHOT, singles)]

# A portion ends where the next one starts. Verse numbering of the Decalogue chapter (Exodus 20)
# differs between editions, so that is the only place where the source's own end may disagree.
order = [(b, c + 1, v + 1) for b, B in enumerate(torah) for c, C in enumerate(B) for v in range(len(C))]
pos = {k: i for i, k in enumerate(order)}
assert pos[tuple(parashot[0][1:4])] == 0
for i, p in enumerate(parashot):
    end = order[pos[tuple(parashot[i + 1][1:4])] - 1] if i < 53 else order[-1]
    if list(end[1:]) != p[4:]:
        assert end[:2] == (1, 20), (p, end)
        print('numbering differs:', p, '->', end)
    assert end[0] == p[1]
    p[4:] = end[1:]

dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))
NOTE = '// נוסח: ויקיטקסט, מקרא על פי המסורה, CC BY-SA 4.0. נוצר על ידי tools/build_data.py\n'
open('data/torah.js', 'w', encoding='utf8').write(
    NOTE + 'window.TORAH_DATA=' + dump({'books': [n for _, n in TORAH], 'text': torah, 'parashot': parashot}) + ';\n')
nach = [[NAMES[i], ';'.join(','.join(letters(v) for v in c) for c in ch)] for f in NACH_FILES for i, ch in books(f)]
assert len(nach) == 34
open('data/nach.js', 'w', encoding='utf8').write(NOTE + 'window.NACH_DATA=' + dump(nach) + ';\n')
for (f, n), B in zip(TORAH, torah):
    print(n, 'chapters', len(B), 'verses', sum(map(len, B)), 'letters', sum(len(letters(v)) for c in B for v in c))
assert sum(len(letters(v)) for B in torah for c in B for v in c) == 304805  # the traditional count
print('total verses', len(order), 'letters', sum(len(letters(v)) for B in torah for c in B for v in c))
print('empty', sum(not letters(v) for B in torah for c in B for v in c), sum(not v for _, t in nach for c in t.split(';') for v in c.split(',')))
