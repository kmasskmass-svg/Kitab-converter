"""يحوّل نص المصحف العثماني (quran-json) إلى الرسم الإملائي المشكول المستعمل في index.html.

الاستعمال:
    npm i quran-json@3.1.2
    python3 build_quran.py node_modules/quran-json/dist/quran.json > quran_imlai.txt
ثم يوضع الناتج داخل الوسم <script id="quranText" type="text/plain"> في index.html.
"""
import json, re, sys, unicodedata
H = 'ً-ْ'
EXC = ('هذ', 'ذلك', 'اولئك', 'لكن', 'رحمن', 'اله', 'هؤلاء', 'هاتين', 'هذان')


def skel(w):
    w = w.replace('ٱ', 'ا').replace('أ', 'ا').replace('إ', 'ا')
    return re.sub('[^ء-غف-ي]', '', w)


def conv_word(w):
    # علامات الوقف والضبط الخاصة بالرسم العثماني
    w = re.sub('[ۖ-ۜ۞۩ۭٜ۬ۢ۠ۘۨ ]', '', w)
    w = w.replace('ۡ', 'ْ').replace('ٱ', 'ا')
    # التنوين المفتوح: ٗ فتحتان، ٞ ضمتان، ٖ كسرتان
    w = w.replace('ٗ', 'ً').replace('ٞ', 'ٌ').replace('ٖ', 'ٍ')
    # الهمزة على التطويل ← ياء الهمزة
    w = re.sub('ـ([' + H + ']*)ٔ', r'ئ\1', w)
    w = re.sub('ـ?ۧ', 'ي', w)
    w = w.replace('ـٰ', 'ٰ')
    # الياء والواو الصغيرتان: صلة الهاء تُحذف، وغيرها ياء
    w = re.sub('(?<=[^هـً-ْ])([' + H + ']*)ۦ', r'\1ي', w)
    w = w.replace('ۦ', '').replace('ۥ', '').replace('ۤ', '')
    # يا النداء تُفصل
    w = re.sub('^(و?)يَٰٓ?(?=.)', r'\1يَا ', w)
    # المدّ
    w = w.replace('أَٓ', 'آ').replace('أٓ', 'آ')
    w = re.sub('(?<![ء-ي])ءَ?ا', 'آ', w)
    w = re.sub('(?<=ْ)ءَا', 'آ', w)
    exc = any(e in skel(w) for e in EXC)
    w = w.replace('وٰ', 'ا')       # صلوٰة ← صلاة
    if exc:
        w = w.replace('ٰ', '')
    w = re.sub('ىٰ', 'ى', w)
    w = w.replace('ٰ', 'ا')
    w = w.replace('ٓ', '').replace('ٔ', '')
    w = re.sub('اْ', 'ا', w)            # ألف الجماعة
    w = re.sub('(?<=ُ)وْ(?=ل)', 'و', w)  # أولئك
    w = w.replace('ـ', '')
    w = re.sub('^(و?)الَّيْل', r'\1اللَّيْل', w)
    w = re.sub('اا+', 'ا', w)
    return w


MADD_OK = set('اىةآ')
def add_sukun(w):
    out = []
    ch = list(w)
    for i, c in enumerate(ch):
        out.append(c)
        if not ('\u0621' <= c <= '\u064A') or c in MADD_OK or c == '\u0640': continue
        nxt = ch[i + 1] if i + 1 < len(ch) else ''
        if '\u064B' <= nxt <= '\u0652' or nxt == '\u0670': continue
        prev = ch[i - 1] if i else ''
        if c == 'و' and prev == '\u064F': continue
        if c == 'ي' and prev == '\u0650': continue
        if c == 'ل' and i >= 1 and ch[i - 1] == 'ا' and (i == 1 or ch[i - 2] in 'وفبكل\u064E\u0650'):
            # لام «ال» قبل حرف شمسي مشدّد لا تُسكَّن
            j = i + 1
            if j < len(ch) and j + 1 < len(ch) and ch[j + 1] == '\u0651': continue
            if j < len(ch) and j + 2 < len(ch) and ch[j + 2] == '\u0651': continue
        if c == 'ل' and i + 2 < len(ch) and '\u0621' <= ch[i + 1] <= '\u064A' and '\u0651' in ch[i + 2:i + 4]: continue  # لام شمسية
        if c == 'ء' and i == len(ch) - 1: continue
        if c == 'ي' and i == len(ch) - 1 and prev == '\u0650': continue
        out.append('\u0652')
    return ''.join(out)

def conv(t):
    ws = [conv_word(x) for x in t.split(' ')]
    ws = ' '.join(ws).split(' ')
    res = []
    for w in ws:
        if not w: continue
        w = re.sub('^(.)\u0651', r'\1', w)            # لا شدّة على أول الكلمة في الإملائي
        w = re.sub('^(.)([\u064B-\u0650])\u0651', r'\1\2', w)
        w = re.sub('^ئَا', 'آ', w)
        w = add_sukun(w)
        import unicodedata
        w = unicodedata.normalize('NFC', w)
        w = re.sub('^(و?)ال([\u064E\u0651]{2})يْل', '\\1الل\\2يْل', w)
        res.append(w)
    return ' '.join(res)


if __name__ == '__main__':
    d = json.load(open(sys.argv[1], encoding='utf-8'))
    sys.stdout.write('\n'.join(f"{su['id']}:{v['id']}|{conv(v['text'])}" for su in d for v in su['verses']))
