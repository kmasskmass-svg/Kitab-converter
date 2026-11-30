"""يبني معجم الألفاظ العربية المستعمل لفصل الكلمات الملتصقة وكشف الغريبة.

المصدر: بيانات wordfreq (CC BY-SA 4.0). الكلمات مجموعة حسب شيوعها (zipf × 4)،
ومضغوطة بترميز البادئة المشتركة: رقم (طول البادئة المشتركة مع الكلمة السابقة) ثم بقية الكلمة.

الاستعمال:
    pip install wordfreq
    python3 build_dict.py > ar_dict.txt
ثم يوضع الناتج داخل الوسم <script id="arDict" type="text/plain"> في index.html.
"""
import math, re, sys
from wordfreq import get_frequency_dict

MIN_ZIPF = 1.5

def key(s):
    s = re.sub('[ً-ْٰـ]', '', s)
    s = re.sub(r'[^\w]', '', s)
    return re.sub('[أإآٱ]', 'ا', s)

K = {}
for w, f in get_frequency_dict('ar', wordlist='best').items():
    if not re.fullmatch('[ء-يٱً-ْٰ]+', w):
        continue
    k, z = key(w), math.log10(f * 1e9)
    if k and z > K.get(k, 0):
        K[k] = z

by = {}
for k, z in K.items():
    if z >= MIN_ZIPF:
        by.setdefault(int(round(z * 4)), []).append(k)
out = []
for b, ws in sorted(by.items(), reverse=True):
    ws.sort(); prev = ''; enc = []
    for w in ws:
        n = 0
        while n < min(len(prev), len(w), 9) and prev[n] == w[n]:
            n += 1
        enc.append(str(n) + w[n:]); prev = w
    out.append(f"{b}|" + ''.join(enc))
sys.stdout.write('\n'.join(out))
