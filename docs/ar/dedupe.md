# كشف التكرار بأمر واحد — `dedupe()`

> **الإصدار: 1.49.0** — الدالة الموثّقة هنا صدرت في 1.49.0 وهي واجهة عامة
> مستقرة. هذه الصفحة لا تحتوي إلا على قيم مُلتقطة من تنفيذات حقيقية على
> هذا الإصدار بالضبط.

قبل أن تدمج أي مجموعة نصوص عربية في مخزن متجهات، أو تفهرسها، أو تنظّف
نتائج زحف، لا بد من الجواب عن سؤال واحد يسبق كل شيء: **أي المستندات في
هذه المجموعة مكررّة — حرفياً أو شبه حرفي — وأي نسخة يجب أن تبقى؟** وقبل
1.49.0 كان بمقدورك مقارنة نصّين (`compare_texts`)، أو إسقاط المتكرر أثناء
التدفق (`deduplicate`)، أو فحص مصفوفة تشابه كاملة (`matrix`) — لكن لم
يكن هناك نداء واحد يأخذ المجموعة كلها ويعيد **حكماً كاملاً عن التكرار**:
كل زوج عند العتبة أو فوقها، كل عنقود مع ممثله الطبيعي، وتوصيات تنظيف
ملموسة. `dedupe()` هو ذلك الحكم.

السطح يعمل عبر المحرك الجديد بالكامل
(`DedupeAnalyzer` — أول محرك كشف تكرار مدمج في المكتبة، وليس إعادة كشف
لمحرك قائم): كل نص يُختزل إلى مفاتيح كانونية، وكل زوج مرشّح يُقيس بمشابهة
Jaccard الدقيقة فوق شينغلز الكلمات (اختصار للتسلسلات المتطابقة، وقصّ
طولي بلا خسارة، وتجميع union-find)، ويعيد التقرير أزواجاً وعناقيد
وإحصاءات تكرار وتوصيات قابلة للتنفيذ. لا نماذج، ولا شبكة، ولا عشوائية —
نفس المجموعة تعيد JSON متطابقاً بايت-بايت في كل العمليات. (الصدريّات
العامة منذ 1.49.0: 272 تصديراً عاماً و65 أمر CLI.)

## المحتويات

- [1. البداية السريعة](#1-البداية-السريعة)
- [2. قراءة التقرير](#2-قراءة-التقرير)
- [3. حرفي مقابل شبه حرفي والمفتاح الكانوني](#3-حرفي-مقابل-شبه-حرفي)
- [4. العتبات وحجم الشينغلز](#4-العتبات-وحجم-الشينغلز)
- [5. dedupe() مقابل deduplicate()](#5-dedupe-مقابل-deduplicate)
- [6. التحقق والإدخال الفارغ](#6-التحقق-والإدخال-الفارغ)
- [7. تسلسل JSON](#7-تسلسل-json)
- [8. جلسة CLI](#8-جلسة-cli)
- [9. وصفات](#9-وصفات)
- [10. ملاحظات لوكلاء الذكاء الاصطناعي](#10-ملاحظات-للوكلاء)
- [11. أسئلة شائعة](#11-أسئلة-شائعة)

## 1. البداية السريعة

```python
from aranorm import dedupe

texts = [
    "العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة",
    "العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة",
    "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته",
    "احتفلت المدينة بعيدها الوطني بحضور آلاف الزوار وفعاليات ثقافية متنوعة",
]

report = dedupe(texts)
```

منفَّذ على 1.49.0:

```python
>>> from aranorm import dedupe
>>> texts = [
...     "العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة",
...     "العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة",
...     "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته",
...     "احتفلت المدينة بعيدها الوطني بحضور آلاف الزوار وفعاليات ثقافية متنوعة",
... ]
>>> report = dedupe(texts)
>>> report.texts_count
4
>>> report.exact_duplicate_pairs
1
>>> report.near_duplicate_pairs
0
>>> [(pair.i, pair.j, pair.kind, pair.score) for pair in report.pairs]
[(0, 1, 'exact', 1.0)]
>>> [(c.representative, c.members, c.size) for c in report.clusters]
[(0, [0, 1], 2)]
>>> (report.duplicate_texts, report.unique_texts)
(2, 2)
>>> report.summary()
'Dedupe: 4 text(s), 1 exact + 0 near duplicate pair(s) at threshold 0.85, 1 cluster(s), 2 redundant text(s).'
```

## 2. قراءة التقرير

يعيد `dedupe(texts, *, threshold=0.85, ngram_size=3)` تقريراً من نوع
`DedupeReport` يحمل:

| الحقل | المعنى |
| --- | --- |
| `texts_count` | عدد النصوص المقارَنة |
| `threshold` | عتبة المشابهة التي قررت عضوية الأزواج |
| `shingle_size` | حجم شينغلز الكلمات *n* المستخدم في المقارنة |
| `pairs` | أزواج التكرار، الأقوى أولاً (`DuplicatePair`: `i`، `j`، `score`، `kind`، `shared_shingles`) |
| `clusters` | عناقيد union-find مرتبة بالممثل (`DedupeCluster`: `representative`، `members`، `size`) |
| `exact_duplicate_pairs` | الأزواج التي سجلت 1.0 — محتوى كانوني متطابق |
| `near_duplicate_pairs` | الأزواج التي حققت `threshold <= score < 1.0` |
| `duplicate_texts` | النصوص التي تنتمي إلى عنقود حجمه >= 2 |
| `unique_texts` | `texts_count - duplicate_texts` |
| `recommendations` | توصيات قابلة للتنفيذ بترتيب ثابت |
| `deterministic` | دائماً `True` — عقد موثّق |

ترتيب الأزواج كانوني (الدرجة تنازلياً، ثم `(i, j)` تصاعدياً عند التعادل)،
فـ`pairs[0]` هو دائماً أقوى تكرار. وممثل العنقود `representative` هو
أصغر فهرس عضو — المرشّح الطبيعي «هذا ما يبقى»؛ و`members` يسرد النسخ
الزائدة التي تُسقط.

```python
>>> report.recommendations
['Remove 1 exact duplicate pair(s) — keep one copy of each identical text.', '1 cluster(s) hold 2 of 4 texts — deduplicate before indexing to save embedding cost and retrieval noise.']
```

## 3. حرفي مقابل شبه حرفي والمفتاح الكانوني

كل كلمة تُختزل إلى المفتاح الكانوني نفسه الذي يستخدمه محلل تكرار الكلمات
ومحرك n-grams: إزالة التشكيل، وطي أشكال الهمزة (أ إ آ ← ا، ؤ ← و، ئ ← ي)،
وتوحيد الألف، وطي التاء المربوطة إلى هاء، وإسقاط علامات الترقيم. لذلك
النصان اللذان يتطابق تسلسلهما الكانوني يسجلان **1.0 (`exact`)** حتى لو
اختلفت صورهما السطحية بالتشكيل فقط:

```python
>>> from aranorm import dedupe
>>> report = dedupe([
...     "العلم نور والجهل ظلام في المدرسة",
...     "العِلْم نُور والجَهْل ظُلام في المَدرسة",
...     "المدينة احتفلت بعيدها الوطني",
... ])
>>> [(pair.i, pair.j, pair.kind, pair.score) for pair in report.pairs]
[(0, 1, 'exact', 1.0)]
```

والأزواج التي تحقق العتبة دون أن تصل إلى 1.0 هي `near` — إعادة ترميز،
ونسخ منشورة من جديد، وإعادة صياغة خفيفة. تبديل كلمة واحدة قرب نهاية
مستند من 18 كلمة يغيّر فقط الشينغلز التي تشارك تلك الكلمة فيها:

```python
>>> a = "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته إلى المتجر الكبير في وسط المدينة القديمة"
>>> b = "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته إلى المتجر الكبير في وسط المدينة الحديثة"
>>> [(p.i, p.j, p.kind, round(p.score, 4), p.shared_shingles) for p in dedupe([a, b]).pairs]
[(0, 1, 'near', 0.8824, 15)]
```

والتجميع **متعدٍّ** عبر union-find: إذا تشابه A مع B وB مع C سقطا معاً في
عنقود واحد حتى لو كانت درجة A مع C دون العتبة — العائلة كلها تُبلَّغ
كوحدة إزالة تكرار واحدة بممثل واحد.

## 4. العتبات وحجم الشينغلز

- `threshold=0.85` (الافتراضي) — النسخ شبه الحرفية وإعادة الترميز
  تتجمّع معاً، والنصوص المختلفة فعلاً حول الموضوع نفسه تبقى منفصلة.
- `threshold=1.0` — التكرارات الحرفية فقط (اختصار التسلسل الكانوني).
  الزوج شبه الحرفي أعلاه لا يُبلَّغ:

```python
>>> dedupe([a, b], threshold=1.0).pairs
[]
```

- اخفضها (مثلاً `0.7`) لتُظهر المتغيرات المعاد صياغتها بعمق — الزوج نفسه
  لا يزال يسجل 0.8824:

```python
>>> [(p.i, p.j, round(p.score, 4)) for p in dedupe([a, b], threshold=0.7).pairs]
[(0, 1, 0.8824)]
```

- `ngram_size` (الافتراضي `3`) هو طول شينغلز الكلمات. النصوص التي
  عدد مفاتيحها الكانونية أقل من *n* تُقارن عبر تسلسلها الكانوني الكامل
  كشينغل واحد، فالعناوين القصيرة تبقى قابلة للمقارنة. وعند
  `ngram_size=1` تصبح المقارنة على حقائب الكلمات الكانونية — يصبح ترتيب
  الكلمات غير مهم، وأي نصين يحملان المفردات نفسها يسجلان 1.0:

```python
>>> bag = dedupe(
...     ["العلم نور والجهل ظلام", "نور العلم والجهل ظلام", "المدرسة باب التعليم الكبير"],
...     ngram_size=1,
... )
>>> [(p.i, p.j, p.kind, p.score) for p in bag.pairs]
[(0, 1, 'exact', 1.0)]
```

## 5. dedupe() مقابل deduplicate()

كلاهما في المكتبة، وكل منهما يجيب عن سؤال مختلف:

| | `dedupe()` (1.49.0) | `deduplicate()` (منذ 1.26.0 في `aranorm.similarity`) |
| --- | --- | --- |
| السؤال | «أي المستندات مكررّ أيها، وبأي درجة؟» | «أعطني نسخة نظيفة واحدة من كل نص» |
| المخرج | تقرير كامل: كل الأزواج، العناقيد، الممثلون، الإحصاءات، التوصيات | `DeduplicationResult` بالنصوص المحفوظة + سجلات المسقَط |
| المقارنة | Jaccard دقيق فوق شينغلز الكلمات الكانونية | مشابهة مركّبة عبر محرك التشابه |
| التجميع | union-find مع ممثلين | ترشيح تدفقي «الأول يفوز» |
| استخدمه لـ | التدقيق، مراجعة العناقيد، ضبط العتبة، لوحات المتابعة | تنظيف المجموعة دفعة واحدة قبل الاستيعاب |

نادِ `dedupe()` عندما تحتاج أن **ترى وتبرّر** التكرارات؛ ونادِ
`deduplicate()` عندما تحتاجها **راحلة** فقط.

## 6. التحقق والإدخال الفارغ

العقد يطابق `batch()` و`corpus()`: السلسلة الواحدة تُرفض (مرّر قائمة
بعنصر واحد)، والأعضاء غير السلسلية يرفعون `InvalidTextError`، و`threshold`
يجب أن يكون داخل `(0, 1]`. والمكرر الفارغ صالح ويعيد تقريراً فارغاً.
والنصوص بلا مفاتيح كانونية (ترقيم ومسافات فقط) لا تطابق شيئاً أبداً.

```python
>>> dedupe("نص واحد")
Traceback (most recent call last):
    ...
aranorm.exceptions.errors.InvalidTextError: dedupe() expects an iterable of str documents, got a single str
>>> dedupe(["نص", 42])
Traceback (most recent call last):
    ...
aranorm.exceptions.errors.InvalidTextError: dedupe() expects str documents, got int
>>> dedupe(["نص", "نص آخر"], threshold=1.5)
Traceback (most recent call last):
    ...
aranorm.exceptions.errors.InvalidTextError: dedupe() threshold must be inside (0, 1], got 1.5
>>> empty = dedupe([])
>>> (empty.texts_count, empty.summary(), empty.pairs, empty.clusters, empty.recommendations)
(0, 'Empty corpus.', [], [], [])
>>> punct = dedupe(["نص عربي واضح.", "   !!! ،،،   "])
>>> (punct.pairs, punct.duplicate_texts, punct.unique_texts)
([], 0, 2)
```

## 7. تسلسل JSON

`DedupeReport.to_dict()` / `to_json()` يدوران بنظافة ومستقران عبر
العمليات:

```python
>>> import json
>>> texts3 = [
...     "العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة",
...     "العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة",
...     "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته",
... ]
>>> payload = dedupe(texts3).to_dict()
>>> payload["pairs"]
[{'i': 0, 'j': 1, 'score': 1.0, 'kind': 'exact', 'shared_shingles': 11}]
>>> payload["clusters"]
[{'representative': 0, 'members': [0, 1], 'size': 2}]
>>> (payload["exact_duplicate_pairs"], payload["near_duplicate_pairs"], payload["duplicate_texts"], payload["unique_texts"])
(1, 0, 2, 1)
>>> payload["deterministic"]
True
>>> json.loads(dedupe(texts3).to_json()) == dedupe(texts3).to_dict()
True
```

## 8. جلسة CLI

أمر `dedupe` يقرأ مستنداً في كل سطر (`-f/--file`) مع `--threshold/-t`
و`--shingles/-n` و`--json`:

```console
$ cat docs.txt
العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة
العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة
ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته

$ python -m aranorm.cli dedupe -f docs.txt
Documents        : 3
Threshold        : 0.85 (word 3-shingles)
Duplicate pairs  : 1 exact + 0 near
Pairs            :
  #0 <-> #1 : score 1.0000 (exact)
Clusters         :
  keep #0 — members: #0, #1
Redundant texts  : 2 of 3
Recommendations  :
  - Remove 1 exact duplicate pair(s) — keep one copy of each identical text.
  - 1 cluster(s) hold 2 of 3 texts — deduplicate before indexing to save embedding cost and retrieval noise.
Summary          : Dedupe: 3 text(s), 1 exact + 0 near duplicate pair(s) at threshold 0.85, 1 cluster(s), 2 redundant text(s).

$ python -m aranorm.cli dedupe -f docs.txt -t 1.0
Documents        : 3
Threshold        : 1.0 (word 3-shingles)
Duplicate pairs  : 1 exact + 0 near
Pairs            :
  #0 <-> #1 : score 1.0000 (exact)
Clusters         :
  keep #0 — members: #0, #1
Redundant texts  : 2 of 3
Recommendations  :
  - Remove 1 exact duplicate pair(s) — keep one copy of each identical text.
  - 1 cluster(s) hold 2 of 3 texts — deduplicate before indexing to save embedding cost and retrieval noise.
Summary          : Dedupe: 3 text(s), 1 exact + 0 near duplicate pair(s) at threshold 1.0, 1 cluster(s), 2 redundant text(s).
```

الأسطر الفارغة تُتخطى؛ والملف المفقود أو العتبة خارج النطاق يخرجان برمز 1
والسبب على stderr. و`--json` يطبع التقرير كاملاً مع صدى `texts` حتى تكون
كل جلسة قابلة لإعادة الإنتاج:

```console
$ python -m aranorm.cli dedupe -f docs.txt --json | python -c "import json,sys; p=json.load(sys.stdin); print(p['texts_count'], p['pairs'][0]['kind'], p['clusters'][0]['members'])"
3 exact [0, 1]
```

## 9. وصفات

**حارس استيعاب RAG** — أزل التكرار قبل التقطيع والتمثيل المتجهي حتى
يحمل المخزن نسخة واحدة لكل عائلة مستندات:

```python
from aranorm import dedupe, chunk

report = dedupe(docs, threshold=0.85)
drop = {m for c in report.clusters for m in c.members} - {c.representative for c in report.clusters}
clean_docs = [d for i, d in enumerate(docs) if i not in drop]
chunks = [chunk(d) for d in clean_docs]
```

**كنس إعادة الترميز في الزحف** — الصفحات المعاد ترميزها عبر مواقع
مختلفة تنطبق على التسلسل الكانوني نفسه؛ اصطد النسخ الحرفية فقط بـ
`threshold=1.0`، ثم جولة ثانية عند `0.85` للنسخ شبه الحرفية.

**لوحة متابعة / تدقيق** — `pairs[0]` هو دائماً أقوى تكرار؛ ومرّر
`report.to_dict()` مباشرة إلى أدوات JSON. وعلامة `deterministic: true`
تعني أن المجموعة نفسها ترسم اللوحة نفسها دائماً.

## 10. ملاحظات للوكلاء

- نداء واحد يجيب عن سؤال التكرار كله: `dedupe(texts)` — لا مصفوفة
  تفسّرها، ولا تجميعاً تبنيه.
- `report.clusters[0].representative` هو الفهرس الذي يبقى؛ وبقية
  الأعضاء هم النسخ الزائدة.
- `kind` يفرّق بين `exact` (تسلسلات كانونية متطابقة — سقوط آلي آمن)
  و`near` (راجع قبل الدمج).
- الدرجات قيم Jaccard النسبية الدقيقة، لا مخرجات نماذج — المدخلات
  المتطابقة تعطي درجات متطابقة في كل عملية.
- `capabilities` (CLI أو `aranorm.capabilities`) يعرض قسماً باسم
  `dedupe` مع الافتراضات (`threshold 0.85` و`ngram_size 3`) للاكتشاف
  الآلي.
- الإدخال الفارغ تقرير فارغ صالح، لا خطأ — افحص `texts_count == 0`
  قبل أن تُعلن «لا تكرارات».

## 11. أسئلة شائعة

**لماذا النسخة المشكّلة «حرفية»؟** لأن المفتاح الكانوني يطوي التشكيل
وأشكال الهمزة، فـ`العِلْم` و`العلم` كلمة واحدة — والاختلاف بالتشكيل فقط
لا يحمل محتوى، والتقرير يقول ذلك بصدق عبر `kind: exact`.

**هل الدرجة تقريبية (MinHash/simhash)؟** لا — Jaccard دقيق فوق مجموعات
الشينغلز. والقصّ الطولي لا يتخطى إلا الأزواج التي لا يمكن لمجموعاتها
بلوغ العتبة إثباتاً (`min/max < threshold`)، فالنتائج تطابق القوة
الغاشمة.

**لماذا سجل مستندان طويلان حول الموضوع نفسه دون العتبة؟** لأن مشابهة
الموضوع ليست تطابق اللفظ. ارفع التغطية بخفض `threshold` (مثلاً 0.7)
أو انتقل إلى `compare_texts()` / `matrix()` للتشابه المتدرج.

**هل أستطيع إزالة التكرار من زحف بمئة ألف مستند؟** نعم — الاختصار
الحرفي والقصّ الطولي بلا خسارة يجعلان المقارنة رخيصة على المجموعات
المائلة؛ وقياس الزوج نفسه دقيق. وللمجموعات الضخمة قسّم الجولة دفعات
(CLI يقرأ مستنداً في كل سطر، فدَفِّق الأسطر عبره).

**هل يعمل على Arabizi أو النص اللاتيني؟** المفاتيح الكانونية تطوي
الإملاء العربي؛ ومستندات Arabizi اللاتينية تُقارن بالطريقة نفسها
(شينغلز كلمات فوق النص المقطَّع)، فالنسخ الحرفية تتطابق كما هي.
