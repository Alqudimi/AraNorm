# الثنائيات والمتلازمات والفهرس السياقي بأمر واحد — `ngrams()` و`collocations()` و`concordance()`

> **الإصدار: 1.47.0** — الدوال الموثّقة هنا صدرت في 1.47.0 وهي واجهة عامة
> مستقرة. هذه الصفحة لا تحتوي إلا على قيم مُلتقطة من تنفيذات حقيقية على
> هذا الإصدار بالضبط.

لعلم اللغة الحاسوبي ثلاثة أسئلة كلاسيكية عن **البنية العبَرية** للنص:
أي العبارات تتكرر، وأي أزواج الكلمات تتلاقى أكثر مما يتوقعه الصدفة، وأين
تظهر كلمة مفتاحية بالضبط في سياقها. وقبل 1.47.0 كان الجواب عنها يتطلب
كتابة عدّاد رموز يدوي أو الاستعانة بإطار NLP ثقيل. ومنذ 1.47.0 صار كل
سؤال نداءً واحداً::

    from aranorm import ngrams, collocations, concordance

    top = ngrams(text, n=2)            # العبارات المحتوية المتكررة
    collos = collocations(text)        # الأزواج المتجاورة الدالة إحصائياً (PMI)
    kwic = concordance(text, "الطاقة") # أسطر الكلمة في سياقها

الأسطح تشغّل محرك `NGramAnalyzer` نفسه الذي تمرّ عبره أوامر
‏`ngrams`/`collocations`/`concordance` في سطر الأوامر — تنفيذ واحد، وكل
نقاط الدخول، ولا انحراف. وكل شيء قائم على القواعد ومحدَّد تماماً: بلا
نماذج، وبلا شبكة، وبلا عشوائية.

## المحتويات

- [1. لماذا سطح الثنائيات](#1-لماذا-سطح-الثنائيات)
- [2. البداية السريعة](#2-البداية-السريعة)
- [3. المفتاح القانوني (لماذا تبدو القيم مطوية)](#3-المفتاح-القانوني)
- [4. `ngrams()` بالتفصيل](#4-ngrams-بالتفصيل)
- [5. `collocations()` بالتفصيل](#5-collocations-بالتفصيل)
- [6. `concordance()` بالتفصيل](#6-concordance-بالتفصيل)
- [7. التحقق والإدخال الفارغ](#7-التحقق-والإدخال-الفارغ)
- [8. التسلسل وسطر الأوامر](#8-التسلسل-وسطر-الأوامر)
- [9. وصفات](#9-وصفات)
- [10. لوكلاء الذكاء الاصطناعي](#10-لوكلاء-الذكاء-الاصطناعي)
- [11. الأسئلة الشائعة](#11-الأسئلة-الشائعة)

## 1. لماذا سطح الثنائيات

العبارات المتكررة وأزواج الكلمات الدالة إحصائياً هي الطريقة لاستخراج
مفردات مجال ما دون أي بيانات تدريب: «الطاقة الشمسية» تظهر ثنائيةً
عُليا ومتلازمةً عُليا في نص عن الطاقة قبل أن يراها أي نموذج. وأسطر KWIC
هي الطريقة التي قرأ بها علماء اللغة الحاسوبي الفهارس السياقية منذ أمد
طويل — كل وقوع للكلمة مع سياقها المباشر، ليرى الباحث **كيف** تُستخدم
المصطلح لا فقط **أنه** مُستخدم.

وتضيف العربية تعقيدَين يعالجهما المحرك عنك: علامات الترقيم الملتصقة
(«صاحبه،») يجب ألا تلوّث العبارة، ومتغيرات الهمزة والتشكيل
(«الطاقة»/«الطاقَة»/«الطاقه») يجب أن تُحتسب كلمةً واحدة. المحرك يجرّد
الترقيم الطرفي من كل رمز (ويُسقط رموز الترقيم الصرفة) ثم يختزل كل رمز
إلى مفتاح قانوني قبل العد.

## 2. البداية السريعة

```python
from aranorm import ngrams, collocations, concordance

text = (
    "تعد الطاقة الشمسية من أهم مصادر الطاقة النظيفة في العالم. "
    "وتنمو مشاريع الطاقة الشمسية بسرعة كبيرة في الدول العربية، "
    "لأن الطاقة الشمسية متوفرة طول العام في تلك الدول. "
    "كما تدعم الحكومات أبحاث الطاقة المتجددة لتقليل الاعتماد على النفط."
)

top = ngrams(text, n=2)
(top.total_tokens, top.total_ngrams, top.unique_ngrams)
# (38, 19, 17)
for e in top.entries[:5]:
    print(e.rank, e.ngram, e.count, round(e.relative_frequency, 6), e.first_positions)
# 1 ['الطاقه', 'الشمسيه'] 3 0.157895 [1, 12, 20]
# 2 ['تعد', 'الطاقه'] 1 0.052632 [0]
# 3 ['اهم', 'مصادر'] 1 0.052632 [4]
# 4 ['مصادر', 'الطاقه'] 1 0.052632 [5]
# 5 ['الطاقه', 'النظيفه'] 1 0.052632 [6]

collos = collocations(text)
collos.pairs[0].pair
# ['الطاقه', 'الشمسيه']
collos.pairs[0].count
# 3
round(collos.pairs[0].pmi, 6)
# 2.721295

kwic = concordance(text, "الطاقة")
kwic.match_count
# 5
kwic.lines[0].left
# ['تعد']
kwic.lines[0].right
# ['الشمسية', 'من', 'أهم', 'مصادر', 'الطاقة']
text[kwic.lines[0].char_offset : kwic.lines[0].char_offset + 6]
# 'الطاقة'
```

## 3. المفتاح القانوني

كل رمز يُختزل إلى المفتاح القانوني نفسه الذي يستخدمه محلّل التكرار
اللفظي: إزالة التشكيل، وطي متغيرات الهمزة (أ إ آ ← ا، ؤ ← و، ئ ← ي)،
وتوحيد الألف، وطي التاء المربوطة (ة ← ه). والقيم المُصدرة في
‏`ngram`/`pair`/`matched_keyword` هي المفاتيح القانونية:

```python
top.entries[0].ngram
# ['الطاقه', 'الشمسيه']        # الطاقة الشمسية بعد الطي
kwic.matched_keyword
# 'الطاقه'
kwic.lines[0].keyword
# 'الطاقة'                      # صورة السطح المطابقة محفوظة هنا
```

هذه هوية عدّ لا فقدان: صورة سطح كل مطابقة في الفهرس السياقي محفوظة في
‏`ConcordanceLine.keyword`، وكل `char_offset` يعنون النص الأصلي بعنونة
دقيقة.

## 4. `ngrams()` بالتفصيل

```python
ngrams(text, n=2, *, top_n=20, ignore_stopwords=True) -> NGramResult
```

- `n` — حجم النافذة (1 = أحاديات، 2 = ثنائيات، 3 = ثلاثيات...). يجب أن
  يكون `>= 1`؛ وإذا تجاوز `n` عدد الرموز فالنتيجة فارغة.
- `top_n` — عدد العبارات العُليا المحفوظة (الافتراضي 20).
- `ignore_stopwords` — عند `True` (الافتراضي) تُبلَّغ الثنائية فقط إذا
  كان **كل** رموزها كلمات محتوية. تسلسل الرموز يبقى سليماً — لا تُصنَع
  عبارات تعبر الحدود. وعند `False` تُبلَّغ الثنائيات الخام.

مع الفلتر يحتفظ نص الطاقة بـ19 نافذة ثنائية من أصل 37؛ وبدونه تدخل
أزواج كلمات الوظيفة:

```python
raw = ngrams(text, n=2, ignore_stopwords=False)
(raw.total_ngrams, raw.unique_ngrams)
# (37, 35)
[e.ngram for e in raw.entries[:5]]
# [['الطاقه', 'الشمسيه'], ['تعد', 'الطاقه'], ['الشمسيه', 'من'], ['من', 'اهم'], ['اهم', 'مصادر']]
```

الثلاثيات والأحاديات:

```python
tri = ngrams(text, n=3)
(tri.total_ngrams, tri.unique_ngrams)
# (14, 14)
tri.entries[0].ngram
# ['تعد', 'الطاقه', 'الشمسيه']

uni = ngrams(text, n=1)
[(e.ngram, e.count) for e in uni.entries[:5]]
# [(['الطاقه'], 5), (['الشمسيه'], 3), (['الدول'], 2), (['تعد'], 1), (['اهم'], 1)]
```

حقول `NGramEntry`: ‏`ngram` (قائمة المفاتيح القانونية)، و`count`،
و`rank`، و`relative_frequency` (نصيب العبارة من النوافذ المحفوظة، مقرّب
إلى 6 منازل في `to_dict`) و`first_positions` (حتى 3 مواضع فهرس الرموز
للعبارة بترتيب النص).

## 5. `collocations()` بالتفصيل

```python
collocations(text, *, top_n=10, min_count=2, exclude_stopwords=True) -> CollocationResult
```

يُحفظ الزوج إذا ورد `min_count` مرات على الأقل (الافتراضي 2 — الزوج الذي
وُجد مرةً واحدة ضجيج لا متلازمة)، وعند تشغيل `exclude_stopwords`
(الافتراضي) إذا لم يكن يحوي رمز كلمة وظيفة. وPMI هي المعلومات المتبادلة
النقطية باللوغاريتم الطبيعي ‏`log(p(pair) / (p(w1) * p(w2)))`؛ والترتيب
‏PMI تنازلياً، وتُكسر التعادل بالعدد تنازلياً ثم بأول وقوع.

```python
collos = collocations(text)
(collos.total_tokens, collos.total_pairs, collos.unique_pairs)
# (38, 19, 17)
[(p.pair, p.count, round(p.pmi, 6)) for p in collos.pairs[:3]]
# [(['الطاقه', 'الشمسيه'], 3, 2.721295)]
```

و`min_count=1` تُظهر الأزواج المحتوية المتجاورة في نص قصير (كلها بعدد 1،
مرتبة بـPMI):

```python
loose = collocations(text, min_count=1)
[(p.pair, p.count, round(p.pmi, 6)) for p in loose.pairs[:5]]
# [(['اهم', 'مصادر'], 1, 4.330733), (['وتنمو', 'مشاريع'], 1, 4.330733),
#  (['بسرعه', 'كبيره'], 1, 4.330733), (['متوفره', 'طول'], 1, 4.330733),
#  (['تدعم', 'الحكومات'], 1, 4.330733)]
```

وعند `exclude_stopwords=False` تدخل أزواج كلمات الوظيفة مجمع المرشحين:

```python
rawpairs = collocations(text, min_count=1, exclude_stopwords=False)
[p.pair for p in rawpairs.pairs[:4]]
# [['من', 'اهم'], ['اهم', 'مصادر'], ['العالم', 'وتنمو'], ['وتنمو', 'مشاريع']]
```

## 6. `concordance()` بالتفصيل

```python
concordance(text, keyword, *, width=5, max_lines=20) -> ConcordanceResult
```

- المطابقة كلمة-كاملة على المفتاح القانوني: ‏`العِلْم` تجد `العلم`؛ ولا
  تجد داخل الكلمات الأطول (`علماء` كلمة مختلفة — لا اشتقاق).
- `width` — عدد كلمات السياق في كل جانب (الافتراضي 5).
- `max_lines` — أقصى عدد أسطر مُعاد، بترتيب النص (الافتراضي 20). ويبقى
  ‏`match_count` يبلّغ العدد الكامل للوقوعات.

```python
kwic = concordance(text, "الشمسية", width=2)
kwic.match_count
# 3
for ln in kwic.lines:
    print(ln.left, "|", ln.keyword, "|", ln.right, "@", ln.char_offset)
# ['تعد', 'الطاقة'] | الشمسية | ['من', 'أهم'] @ 11
# ['مشاريع', 'الطاقة'] | الشمسية | ['بسرعة', 'كبيرة'] @ 78
# ['لأن', 'الطاقة'] | الشمسية | ['متوفرة', 'طول'] @ 127
```

وكل `char_offset` يعنون النص الأصلي:

```python
for ln in kwic.lines:
    text[ln.char_offset : ln.char_offset + len("الشمسية")] == "الشمسية"
# True, True, True
```

دلالات كلمة-كاملة:

```python
conc = concordance("العلم نور وعلماء العلم يجتهدون", "العلم")
conc.match_count
# 2
```

بحث غير حساس للتشكيل:

```python
sci = "العلم يبني صاحبه، والعمل يرفع صاحبه. العلم نور والعمل حياة."
kd = concordance(sci, "العِلْم")
kd.match_count
# 2
kd.matched_keyword
# 'العلم'
```

والكلمة غير الموجودة نتيجة صفرية صالحة لا خطأ:

```python
nf = concordance(text, "الكمبيوتر")
(nf.match_count, nf.total_occurrences, nf.total_tokens)
# (0, 0, 38)
```

## 7. التحقق والإدخال الفارغ

المدخل غير `str` يرفع `InvalidTextError`؛ و`n < 1` يرفع `ValueError`
(العقد نفسه كما في `chunk()`). والنص الفارغ صالح:

```python
from aranorm import ngrams, collocations, concordance
ngrams("").total_tokens
# 0
collocations("").total_pairs
# 0
concordance("", "الطاقة").match_count
# 0
```

## 8. التسلسل وسطر الأوامر

النتائج الثلاث تحمل `to_dict()` / `to_json()` بمفاتيح `--json` نفسها
التي يُصدرها سطر الأوامر:

```python
import json
from aranorm import ngrams, collocations, concordance

top = ngrams(text, n=2)
json.dumps(top.entries[0].to_dict(), ensure_ascii=False)
# {"ngram": ["الطاقه", "الشمسيه"], "count": 3, "rank": 1,
#  "relative_frequency": 0.157895, "first_positions": [1, 12, 20]}

json.dumps(collos.pairs[0].to_dict(), ensure_ascii=False)
# {"pair": ["الطاقه", "الشمسيه"], "count": 3, "pmi": 2.721295, "rank": 1}

json.dumps(kwic.lines[0].to_dict(), ensure_ascii=False)
# {"keyword": "الطاقة", "left": ["تعد"], "right": ["الشمسية", "من", "أهم", "مصادر", "الطاقة"],
#  "token_index": 1, "char_offset": 4}
```

ثلاثة أوامر جديدة في سطر الأوامر (من 60 إلى 63) تمرّ عبر الأسطح نفسها:

```console
$ aranorm ngrams "تعد الطاقة الشمسية من أهم مصادر الطاقة النظيفة. وتنمو مشاريع الطاقة الشمسية بسرعة. لأن الطاقة الشمسية متوفرة طول العام."
Tokens           : 19
N-grams kept     : 13
Unique n-grams   : 11
Stop-word filter : on

Top n-grams:
  #1   الطاقه الشمسيه               x3    (23.08%)
  #2   تعد الطاقه                   x1    (7.69%)
  ...

$ aranorm collocations --file news.txt --top-n 10
$ aranorm concordance "نص عربي فيه الطاقة عدة مرات" الطاقة --width 2
  @N      … تعد ⟦الطاقة⟧ الشمسية …
```

الرايات: ‏`ngrams --n N --top-n N --raw` (الخام = إبقاء نوافذ كلمات
الوظيفة)، و`collocations --min-count N --keep-stopwords`،
و`concordance --width N --max-lines N`، و`--json` في الثلاثة جميعاً.

## 9. وصفات

**مفردات المجال من مجموعة وثائق.**

```python
from aranorm import ngrams

phrases = ngrams(" ".join(docs), n=2, top_n=50)
for entry in phrases.entries:
    if entry.count >= 3:
        print(" ".join(entry.ngram), entry.count)
```

**المتلازمات كبذور معجم مصطلحات.**

```python
from aranorm import collocations

collos = collocations(text, top_n=30)
glossary = [" ".join(p.pair) for p in collos.pairs if p.count >= 3]
```

**تقرير KWIC لمراجعة المصطلحات.**

```python
from aranorm import concordance

kwic = concordance(report, "الذكاء الاصطناعي".split()[0], width=6, max_lines=100)
for ln in kwic.lines:
    print(f"@{ln.char_offset}", " ".join(ln.left), "⟦" + ln.keyword + "⟧", " ".join(ln.right))
```

**تشغيل سطر الأوامر على ملف واستلام JSON.**

```python
import subprocess, json
out = subprocess.run(
    ["aranorm", "collocations", "--file", "corpus.txt", "--json"],
    capture_output=True, text=True, check=True,
).stdout
payload = json.loads(out)
payload["pairs"][0]["pair"]
# ['الطاقه', 'الشمسيه']  (لمجموعة نصوص عن الطاقة)
```

## 10. لوكلاء الذكاء الاصطناعي

- الدوال الثلاث قابلة للاستيراد من جذر الحزمة:
  ‏`from aranorm import ngrams, collocations, concordance`.
- ‏`ngrams(text, n=2)` تجيب «أي العبارات تتكرر؟» — اقرأ
  ‏`result.entries[i].ngram` (قائمة كلمات المفاتيح القانونية) و`.count`.
- ‏`collocations(text)` تجيب «أي أزواج الكلمات تتلاقى دالة؟» — اقرأ
  ‏`result.pairs[i].pair` / `.count` / `.pmi`. استخدم `min_count=2`
  (الافتراضي) للمتلازمات الحقيقية؛ و`min_count=1` لتعداد الأزواج المتجاورة.
- ‏`concordance(text, word)` تجيب «أين تظهر هذه الكلمة وفي أي سياق؟» —
  اقرأ `result.lines[i].left/right/char_offset`؛ وكل إزاحة عنوان
  ‏`text[offset:...]` حرفي.
- المطابقة غير حساسة للتشكيل والهمزة؛ لكنها ليست مشتقّة — ‏`علماء` ليست
  مطابقة لـ`العلم`.
- محدَّد: المدخل نفسه ← المخرج نفسه، آمن للتثبيت في الاختبارات.
- النص الفارغ والكلمة الغائبة نتائج صفرية صالحة لا استثناءات.

## 11. الأسئلة الشائعة

**لماذا تبدو الكلمات المُصدرة «مطوية» (الطاقه، الشمسيه)؟**
مفاتيح قانونية: التشكيل مُزال، ومتغيرات الهمزة مطوية، والتاء المربوطة ←
هاء. صورة واحدة لكل كلمة، تماماً كمحلّل التكرار اللفظي. وصور سطح كلمات
KWIC محفوظة لكل سطر.

**لماذا `total_ngrams` أصغر من `total_tokens` في الثنائيات؟**
مع `ignore_stopwords=True` تُسقط النوافذ التي تحوي كلمة وظيفة من المجموعة
المحفوظة (نص الطاقة: 38 رمزاً ← 37 نافذة ثنائية ← 19 محفوظة). ضع
‏`ignore_stopwords=False` للعرض الخام.

**لماذا تعيد `collocations()` لا شيء في نصي القصير؟**
‏`min_count=2` الافتراضية تشترط تكرار الزوج. مرّر `min_count=1` لتعداد
الأزواج المحتوية المتجاورة، أو حلّل نصاً أطول.

**هل تُشتق `concordance()` الكلمات؟**
لا — مطابقة كلمة-كاملة على المفتاح القانوني. استخدم `lemmatize`/`stem`
أولاً إن احتجت التوسع الصرفي، ثم شغّل KWIC لكل صورة.

**هل هذا محدَّد؟**
نعم — الترتيب بالعدد تنازلياً، ثم PMI (للمتلازمات)، ثم أول وقوع. المدخل
نفسه والمخرج نفسه في كل عملية.
