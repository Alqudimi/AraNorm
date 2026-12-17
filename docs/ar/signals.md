# الاستدعاء الأحادي للإشارات الملموسة — `dates()` و`numbers()` و`pronouns()` و`spelling()`

**AraNorm الإصدار 1.41.0** · `dates()` · `numbers()` · `pronouns()` · `spelling()` · `DateResult` · `DateSpan` · `NumericResult` · `NumericSpan` · `PronounTextResult` · `PronounMention` · `PronounAnalysisResult` · `CliticSegment` · `SpellingCorrection` · `analyze_dates()` · `analyze_numeric()` · `analyze_pronouns()` · `analyze_spelling()` · أوامر السطر `aranorm dates` + `aranorm numbers` + `aranorm pronouns` + `aranorm spelling`

أربعة أسئلة عمّا تحمله نصوص العربية من **إشارات ملموسة** — «ما التواريخ المذكورة، وبأي تقويم؟» و«كم عدداً ونسبة ومبلغاً يحويه النص؟» و«لمن تشير الضمائر المتصلة؟» و«ما الأخطاء الإملائية وكيف تُصحَّح؟» — أصبح لها جواب باستدعاء واحد. ثلاثة من المحركات موجودة في AraNorm منذ مجموعة التحليل (`DateAnalyzer` و`NumericAnalyzer` و`SpellingAnalyzer`/`SpellingProcessor` وأوامر السطر الأربعة)، ومفكك الزوائد (Clitics) موجود منذ البداية أيضاً (`PronounAnalyzer`) — لكن حتى الإصدار 1.41.0 لم يكن ثمة استيراد أحادي على المستوى الأعلى، ومحرك الضمائر لم يكن يفكك إلا كلمة واحدة في المرة. سطح الاستدعاء الأحادي للإشارات يسد الفجوتين معاً:

```python
from aranorm import dates, numbers, pronouns, spelling

found = dates(text)
found.date_count       # كل تاريخ تقويمي وجُد
found.hijri_count      # تواريخ بنمط 10 رمضان 1445هـ
found.gregorian_count  # تواريخ بنمط 15 مارس 2024
found.numeric_count    # ثلاثيات بنمط 2026/01/05
found.iso_dates        # كل تاريخ مطبَّعاً إلى سلسلة ISO ميلادية
found.dates            # سجلات DateSpan بإزاحات دقيقة

amounts = numbers(text)
amounts.percentage_count    # 25% / ٢٥٪
amounts.currency_count      # مبالغ بنمط مليون ريال
amounts.time_count          # الساعة ٣:٣٠ / اليوم / الأسبوع القادم
amounts.digit_system_mix    # أرقام غربية وهندية بالتزامن
amounts.spans               # سجلات NumericSpan بإزاحات دقيقة

mined = pronouns(text)
mined.attached_pronouns  # سجلات PronounMention بإزاحات قابلة للتخاطب
mined.pronoun_ratio      # كثافة الضمائر المتصلة من 0.0 إلى 1.0
mined.by_role            # الدور النحوي -> العدد
mined.label              # "pronoun-rich" / "moderate" / "sparse"
mined.tokens             # تفكيك كل كلمة في PronounAnalysisResult

report = spelling(text)
report.corrected_text        # النص بعد التصحيح القاعدي
report.corrections           # كلمة -> بديل مع الفئة والاقتراحات
report.correct_ratio         # نسبة الكلمات التي لم تُمسّ بالتصحيح
report.category_distribution # hamza / waw / alef / typo -> العدد
```

> **218 تصديراً عاماً مسمىً** · حتمي ومحلي بالكامل · بلا نماذج ولا شبكة
> ولا عشوائية · نفس الدخل → نفس الناتج · التكلفة النمطية أقل من 1 ميلي
> ثانية لنص بحجم شاشة

**تنفيذ واحد، ثلاث بوابات، صفر انجراف.** الإصدار 1.41.0 يوجّه معالجات أوامر
السطر `dates` و`numbers` و`spelling` عبر الأسطح الجديدة: نفس كائنات
المحركات، نفس عقد JSON في `to_dict()`، ومكان واحد للإصلاح. أمر `pronouns`
يحتفظ بدلالة السطر الواحد لكل كلمة على نفس المحرك المُصلَح.

**إصلاح حقيقي في المحرك يأتي مع السطح.** كان مفكك الزوائد يفحص فئة الحروف
العربية على الكلمة الخام، فأي كلمة مشكولة بالكامل (بالفتح والضم والكسر:
`كتابُهم`، `صفحاتِه`) كانت تُخفق في النمط `^[\u0621-\u064A...]+$` وتُعامَل
بصمت كنص غير عربي — فتنتج صفر تفكيك للنص المشكول، ويعيد أمر `pronouns`
عبارة «نص غير عربي أو فارغ» لكل كلمة محملة بالحركات. الآن الفحص يجري على
الصورة المنقّاة من التشكيل — وهي الصورة نفسها التي يعمل عليها التفكيك.

**ميزة حقيقية في المحرك تأتي مع السطح.** تعدين الضمائر المتصلة على مستوى
النص الكامل (`pronouns(text)` / `analyze_pronouns(text)`): المحرك سابقاً
كان يفكك كلمة واحدة فقط في المرة؛ النظرة الجديدة تُقطِّع الدخل، تفكك كل
كلمة عربية، وتعيد سجلات `PronounMention` بإزاحات قابلة للتخاطب مع إحصاءات
الأدوار النحوية وصنف كثافة.

## المحتويات

1. [لماذا سطح الإشارات](#1-لماذا-سطح-الإشارات)
2. [بداية سريعة](#2-بداية-سريعة)
3. [`dates()` — كل تاريخ تقويمي، بالتقوين](#3-dates--كل-تاريخ-تقويمي-بالتقوين)
4. [`numbers()` — كل تعبير عددي](#4-numbers--كل-تعبير-عددي)
5. [`pronouns()` — تعدين الضمائر المتصلة](#5-pronouns--تعدين-الضمائر-المتصلة)
6. [`spelling()` — التقرير المُصحَّح قواعدياً](#6-spelling--التقرير-المصحح-قواعديا)
7. [الصفوف والنطاقات](#7-الصفوف-والنطاقات)
8. [سجل النتيجة وJSON](#8-سجل-النتيجة-وjson)
9. [سطر الأوامر: الأوامر الأربعة](#9-سطر-الأوامر-الأوامر-الأربعة)
10. [الأخطاء الممكنة](#10-الأخطاء-الممكنة)
11. [وصفات مع بقية صندوق الأدوات](#11-وصفات-مع-بقية-صندوق-الأدوات)
12. [لوكلاء الذكاء الاصطناعي](#12-لوكلاء-الذكاء-الاصطناعي)
13. [أسئلة شائعة](#13-أسئلة-شائعة)

---

## 1. لماذا سطح الإشارات

الأدوات الكيانية تخبرك ماذا **يحوي** النص: أي الأيام يشير إليه، وكم مالاً
يتحرك فيه، ومن يملك ماذا داخل الكلمة الواحدة، وكم إملاءً خاطئاً فيه. وفّر
AraNorm ثلاثة من هذه المحركات منذ زمن كمُحلِّلات وأوامر سطر، ومفكك الزوائد
جزء من صندوق علم المورفولوجيا منذ البداية — لكن كل مستدعٍ كان مضطراً إلى
الاستيراد من `aranorm.analysis.*` وتذكّر أربعة مسارات وحدات مختلفة، وتعدين
الضمائر على **نص كامل** لم يكن موجوداً أصلاً. منذ 1.41.0 الأفعال الأربعة
استيرادات على المستوى الأعلى، كأي سطح استدعاء أحادي آخر في المكتبة:

```python
from aranorm import dates, numbers, pronouns, spelling
```

الأربعة كلها محركات قواعدية، حتمية بالكامل ومحلية — بلا نماذج ولا شبكة
ولا عشوائية. التكلفة النمطية أقل من ميلي ثانية لنص بحجم شاشة.

## 2. بداية سريعة

```python
from aranorm import dates, numbers, pronouns, spelling

# التواريخ — هجري وميلادي وثلاثيات رقمية، مطبَّعة إلى ISO:
found = dates("اجتمع الفريق يوم 15 مارس 2024 وسيقدم التقرير في 10 رمضان 1445هـ.")
found.date_count            # 2
found.hijri_count           # 1
found.gregorian_count       # 1
found.years                 # [1445, 2024]
found.iso_dates             # ['2024-03-15', '2024-03-20']
found.dates[0].gregorian_iso    # '2024-03-15'
found.dates[1].kind             # 'hijri'

# الأعداد — أرقام وكلمات عددية ونسب ومبالغ وأوقات:
amounts = numbers("حققنا نمواً بنسبة 25% أي ٢٥ بالمئة، والربح 1.5 مليون ريال في الساعة ٣:٣٠")
amounts.percentage_count    # 1
amounts.currency_count      # 1
amounts.digit_system_mix    # True
amounts.numeric_density     # 0.7
amounts.spans[-1].category  # 'time_expression'

# الضمائر — تعدين قابل للتخاطب بالإزاحات (ميزة 1.41.0):
mined = pronouns("كتب الطالبُ مقالته وهو يجتهد، وذكر كتابهم في هذا الباب، وقالوا إن كتبتَ فستفوز أنت وإننا نرى أهلَه")
mined.label                 # 'pronoun-rich'
mined.pronoun_count         # 4
mined.pronoun_ratio         # 0.2222
mined.attached_pronouns[0].text     # 'مقالته'
mined.attached_pronouns[0].pronoun  # 'ه'

# النص المشكول يعمل بعد إصلاح الاسترجاع في 1.41.0:
mined = pronouns("كتابُهم مفيدٌ وقرأتُ صفحاتِه كلِّها")
mined.pronoun_count         # 3  (قبل 1.41.0: 0)

# الإملاء — التقرير المُصحَّح:
report = spelling("مسئول الاعلان عن الحدث الاهمية")
report.spelling_issues_found    # 3
report.corrected_text           # 'مسؤول الإعلان عن الحدث الأهمية'
report.correct_ratio            # 0.4
report.category_distribution    # {'typo': 2, 'waw': 1}

# الدخل الفارغ صالح، وليس خطأ:
dates("").date_count        # 0
numbers("").digit_system_mix    # False
pronouns("").label          # 'sparse'
spelling("").spelling_issues_found  # 0
```

كل قيمة أعلاه ناتج تنفيذ حقيقي على 1.41.0، مُلتقطة قبل كتابتها هنا.

## 3. `dates()` — كل تاريخ تقويمي، بالتقوين

`dates(text)` تُعيد `DateResult` بسجلات `DateSpan` قابلة للتخاطب بالإزاحات،
تغطي أصطلاحات الكتابة الثلاثة الشائعة في المحتوى العربي الواقعي:

- **`hijri`** — يوم + اسم شهر هجري (`رمضان`، `شعبان`، `ذو الحجة` ...)
  مع سنة اختيارية وعلامة `هـ` / `هجري`.
- **`gregorian`** — يوم + اسم شهر ميلادي بالعربية (`يناير`/`كانون الثاني`،
  `مارس`/`آذار` ...) مع سنة اختيارية.
- **`numeric`** — ثلاثيات أرقام مثل `2026/12/09` و`09-12-2026` و`١٥/٣/٢٠٢٤`
  بترتيب سنة-شهر-يوم أو يوم-شهر-سنة (اليوم أولاً مفترض للثلاثيات الملتبسة
  ويُشار إلى ذلك في حقل الملاحظة).

كل تاريخ هجري يُحوَّل إلى تاريخ ISO ميلادي (والعكس) باستخدام التقويم
الهجري المدني الجدولي الحتمي (خوارزمية الكويتي) — بايثون صرف، بلا اعتماديات.
كل قيمة مُحوَّلة تحمل تحفظ الجدولية ±1 يوم في حقل `note`. نطاقات التحويل:
السنوات الهجرية 1300–1500هـ (≈ 1882–2127م) والميلادية 1900–2100؛ خارجها
يحتفظ المجال بأجزائه المُحلَّلة مع ملاحظة تفسيرية بدل التحويل.

```python
found = dates("بدأت الحملة في 2026/01/05 وانتهت في 09-12-2026.")
found.calendars             # ['numeric']
found.dates[0].gregorian_iso    # '2026-01-05'
found.dates[1].gregorian_iso    # '2026-12-09'
found.dates[0].hijri_iso    # '1447-07-16'
```

لكل مجال تحمل `text[span.start:span.end] == span.raw` — المجالات تقطع
النص المصدر الحقيقي.

## 4. `numbers()` — كل تعبير عددي

`numbers(text)` تُعيد `NumericResult` بسجلات `NumericSpan` قابلة للتخاطب
عبر سبع فئات من التعبيرات العددية:

| الفئة | إشارة الكشف |
| --- | --- |
| `western_digits` | `123`، `1,234.56` — أرقام لاتينية مع فواصل التجميع والكسر |
| `arabic_indic_digits` | `١٢٣`، `١٬٢٣٤٫٥٦` — الأرقام الهندية |
| `written_numbers` | `ألف`، `خمسمائة`، `مليون ونصف` — كلمات عددية عربية |
| `percentage` | `25%`، `٢٥٪` — أي نظام أرقام مع علامة النسبة |
| `currency` | مبالغ مالية مع كلمات العملات (ريال، درهم، دولار ...) |
| `time_expression` | أوقات الساعة (`الساعة ٣:٣٠`) وكلمات اليوم/الفترة (`اليوم`، `غداً`) والأطر النسبية (`الأسبوع القادم`) |
| `ordinal` | الأدوارد المكتوبة (`الأول`، `الثانية`، `العشرون`) والصيغ الرقمية الملوّنة |

`digit_system_mix` تصبح `True` عندما تختلط الأرقام الغربية والهندية جنباً
إلى جنب — إشارة أسلوب وجودة، وليست خطأ. `numeric_density` هي عدد التعبيرات
العددية لكل كلمة.

```python
amounts = numbers("حققنا نمواً بنسبة 25% أي ٢٥ بالمئة، والربح 1.5 مليون ريال في الساعة ٣:٣٠")
amounts.western_count       # 2  (25، 1.5)
amounts.arabic_indic_count  # 3  (٢٥، ٣، ٣٠)
amounts.spans[5]            # NumericSpan(text='25%', category='percentage', start=18, end=21)
amounts.spans[6]            # NumericSpan(text='مليون ريال', category='currency', start=47, end=57)
```

## 5. `pronouns()` — تعدين الضمائر المتصلة

`pronouns(text)` هي نظرة 1.41.0 على مستوى النص الكامل فوق محرك الزوائد.
الكلمات العربية تحمل الفاعل والمفعول والملكية داخل الكلمة الواحدة —
`كتابهم` = كتاب + هم، و`يكتبانه` = ي + كتب + ان + ه. السطح يُقطِّع الدخل،
يفكك كل كلمة عربية، ويُبلغ عن:

- **`attached_pronouns`** — سجلات `PronounMention` قابلة للتخاطب بالإزاحات:
  `text` (المقطع الحرفي للكلمة)، `pronoun` (اللاحقة المتصلة)، `role` (الدور
  النحوي من جرد اللواحق)، `stem`، `prefixes`، `suffixes`، `start`/`end`.
- **`tokens`** — تفكيك كل كلمة في سجلات `PronounAnalysisResult` (تشريح
  الزوائد الكامل: سوابق + جذع + لواحق).
- **`pronoun_ratio`** — الكلمات الحاملة لضمير متصل / الكلمات (0.0-1.0).
- **`by_role`** — الدور النحوي → العدد.
- **`label`** — `pronoun-rich` عند نسبة ≥ 0.15، و`moderate` عند ≥ 0.05،
  وإلا `sparse`.

```python
mined = pronouns("كتب الطالبُ مقالته وهو يجتهد، وذكر كتابهم في هذا الباب، وقالوا إن كتبتَ فستفوز أنت وإننا نرى أهلَه")
mined.attached_pronouns[0]
# PronounMention(text='مقالته', pronoun='ه', role='ضمير الغائب المفرد المتصل', stem='مقالت', prefixes=[], suffixes=['ه'], start=12, end=18)
mined.attached_pronouns[2]
# PronounMention(text='وإننا', pronoun='نا', role='ضمير المتكلمين الجمع المتصل', stem='إن', prefixes=['و'], suffixes=['نا'], start=83, end=88)
```

لكل إشارة تحمل `text[mention.start:mention.end] == mention.text` —
التشكيل مشمول. منذ 1.41.0 الكلمات المشكولة بالكامل تفكك كالنص العادي:

```python
mined = pronouns("كتابُهم مفيدٌ وقرأتُ صفحاتِه كلِّها")
mined.pronoun_count                     # 3
mined.attached_pronouns[0].pronoun      # 'هم'
mined.attached_pronouns[0].stem         # 'كتاب'
```

أمر `pronouns` في سطر الأوامر يحتفظ بدلالة السطر الواحد لكل كلمة على نفس
المحرك المُصلَح؛ و`pronouns()` هي نظرة النص الكامل.

## 6. `spelling()` — التقرير المُصحَّح قواعدياً

`spelling(text)` تُعيد `SpellingReport` يجمع النص المُصحَّح مع تشخيص لكل
مشكلة:

- **`corrected_text`** — النص بعد تطبيق قواعد الإملاء الحتمية.
- **`corrections`** — سجلات `SpellingCorrection`: `word`، `replacement`،
  `count`، `category` (`hamza` / `waw` / `alef` / `typo`) و`suggestions`
  (مع ثقة لكل اقتراح).
- **`correct_ratio`** — نسبة الكلمات التي لم تُمسّ بأي تصحيح.
- **`confidence`** — الثقة الاستدلالية في التقرير (مرتفعة دائماً عندما
  يطبّق المحرك القواعد الصريحة غير الملتبسة فقط).
- **`category_distribution`** — فئة التصحيح → العدد.

```python
report = spelling("مسئول الاعلان عن الحدث الاهمية")
report.corrections[2]
# SpellingCorrection(word='مسئول', replacement='مسؤول', count=1, category='waw', suggestions=[...])
report.summary()
# '3 spelling issue(s) in 5 words (40% correct): الاعلان->الإعلان (x1), الاهمية->الأهمية (x1), مسئول->مسؤول (x1).'
```

## 7. الصفوف والنطاقات

| الدالة | نطاق الصنف | المعنى |
| --- | --- | --- |
| `pronouns()` | `pronoun-rich` (نسبة ≥ 0.15) | نسيج ضمائر متصلة كثيف (حوار، نثر ملكي) |
| | `moderate` (نسبة ≥ 0.05) | كثافة ضمائر عادية |
| | `sparse` | قليلة أو معدومة (أيضاً: الدخل الفارغ) |
| `dates()` | — | قائمة على العدّ: `date_count` و`hijri_count` و`gregorian_count` و`numeric_count` |
| `numbers()` | — | قائمة على العدّ: عدّ كل فئة + `digit_system_mix` |
| `spelling()` | — | قائمة على العدّ: `spelling_issues_found` و`unique_issues` و`correct_ratio` |

الدوال `dates()` و`numbers()` و`spelling()` لا تحمل صنفاً عمداً — أحكامها
أعداد دقيقة وقيم مطبَّعة، لا نطاقات.

## 8. سجل النتيجة وJSON

كل نتيجة dataclass تحمل `to_dict()` و`to_json()`. مفاتيح القاموس هي عينها
مفاتيح `--json` في سطر الأوامر:

```python
import json
payload = json.loads(dates("اجتمع الفريق يوم 15 مارس 2024 وسيقدم التقرير في 10 رمضان 1445هـ.").to_json())
payload["dates"][1]
# {'raw': '10 رمضان 1445هـ', 'kind': 'hijri', 'day': 10, 'month': 9, 'year': 1445, 'month_name': 'رمضان', 'gregorian_iso': '2024-03-20', 'hijri_iso': '1445-09-10', 'note': 'tabular conversion ±1 day', 'start': 48, 'end': 63}
```

خصائص السجل تحتفظ بالدقة العائمة الكاملة؛ و`to_dict()` وJSON سطر الأوامر
يقرّبان إلى 4 خانات عشرية (`pronoun_ratio` 0.2222 و`numeric_density` 0.7
و`correct_ratio` 0.4 و`confidence` 0.91).

## 9. سطر الأوامر: الأوامر الأربعة

الأوامر الأربعة تقبل `[text?] [-f FILE] [--json]` (مع سقوط إلى stdin)؛
أوامر `dates` و`numbers` و`spelling` تمر عبر الأسطح الجديدة، وأمر `pronouns`
يحتفظ بدلالة السطر الواحد لكل كلمة:

```console
$ aranorm dates "اجتمع الفريق يوم 15 مارس 2024 وسيقدم التقرير في 10 رمضان 1445هـ."
Dates       : 2   (hijri=1  gregorian=1  numeric=0)
Words       : 12
Years       : 1445, 2024
  gregorian  '15 مارس 2024' → greg 2024-03-15 / hijri 1445-09-05  (tabular conversion ±1 day)
  hijri      '10 رمضان 1445هـ' → greg 2024-03-20 / hijri 1445-09-10  (tabular conversion ±1 day)

$ aranorm numbers "حققنا نمواً بنسبة 25% أي ٢٥ بالمئة، والربح 1.5 مليون ريال في الساعة ٣:٣٠"
Words       : 10
Western     : 2   Arabic-Indic : 3
Written     : 2   Percentages  : 1
Currency    : 1   Mix systems  : True
Density     : 0.7000
  western_digits   '25'
  western_digits   '1.5'
  arabic_indic_digits '٢٥'
  arabic_indic_digits '٣'
  arabic_indic_digits '٣٠'
  percentage       '25%'
  currency         'مليون ريال'
  time_expression  'الساعة ٣:٣٠'

$ aranorm spelling "مسئول الاعلان عن الحدث الاهمية"
Original   : مسئول الاعلان عن الحدث الاهمية
Corrected  : مسؤول الإعلان عن الحدث الأهمية
Words      : 5
Issues     : 3 (3 unique)
Correct    : 40%

Corrections:
  الاعلان -> الإعلان (x1, typo)
  الاهمية -> الأهمية (x1, typo)
  مسئول -> مسؤول (x1, waw)

Category distribution:
  typo: 2
  waw: 1

$ aranorm pronouns "كتابُهم"
كتابُهم -> stem='كتاب' [ضمير الغائبين الجمع المتصل]  prefix=[] suffix=['هم']
```

كل ناتج مُلتقَط أعلاه مطابق بايتاً ببايت لتنفيذ حقيقي على 1.41.0.

## 10. الأخطاء الممكنة

- دخل غير `str` يرفع `InvalidTextError` (`dates(12345)`).
- الدخل الفارغ أو الحروف البيضاء فقط **صالح** للأربع دوال — لا تواريخ /
  لا نشاط عددي / `sparse` / لا مشاكل.
- `--file` يشير إلى مسار مفقود يطبع
  `Error: file not found: <path>` ويعيد رمز الخروج 1.
- التواريخ خارج نطاقي التحويل (هجري 1300–1500، ميلادي 1900–2100) تحتفظ
  بأجزائها المُحلَّلة؛ وحقول ISO تبقى فارغة مع ملاحظة تفسيرية بدل رفع خطأ.

## 11. وصفات مع بقية صندوق الأدوات

```python
from aranorm import dates, numbers, pronouns, spelling, normalize, entities

# فهرسة أرشيف الأخبار: طبّع مرة، ثم عدّن طبقة التقويم
clean = normalize(article)
found = dates(clean)
if found.hijri_count:
    ...  # أرشف تحت تاريخ ISO واسم الشهر الهجري معاً

# التحقق من ملخص مالي: الأعداد والكيانات تحكي نصفين مختلفين
amounts = numbers(brief)
who = entities(brief)
if amounts.currency_count and not who.by_type.get("organization"):
    ...  # مال بلا جهة مسؤولة — علّمه للمراجعة

# بصمة السجل: النصوص الحوارية غنية بالضمائر المتصلة
mined = pronouns(post)
if mined.label == "pronoun-rich":
    ...  # سجل محادثي، حوار أو سرد غالباً

# نظافة ما قبل النشر: الإملاء والجودة معاً
report = spelling(draft)
if report.unique_issues > 2 and report.correct_ratio < 0.9:
    ...  # أعِد corrected_text إلى الكاتب
```

## 12. لوكلاء الذكاء الاصطناعي

- **استورد مرة، واستدعِ مباشرة**: `from aranorm import dates, numbers,
  pronouns, spelling` — بلا استيرادات عميقة ولا إعداد.
- **الإزاحات قابلة للتخاطب**: لـ `dates()` و`numbers()` و`pronouns()`،
  تحمل `text[span.start:span.end] == span.text` لكل سجل — آمنة للاقتباس
  في الواجهات والفروق والمُظلِّلات.
- **حتمية**: نفس الدخل → نفس الناتج، عبر العمليات؛ آمنة للتثبيت في الاختبارات.
- **عقد JSON**: مفاتيح `result.to_dict()` هي عينها مفاتيح `--json` في سطر
  الأوامر؛ و`result.to_json()` جاهزة للتضمين في ردود الوكيل.
- **تعادل سطر الأوامر**: `aranorm dates|numbers|spelling [text?] [-f FILE] [--json]`
  و`aranorm pronouns [token|-f FILE] [--json]` (كلمة واحدة لكل سطر).
- **الدخل الفارغ صالح**، وليس استثناءً أبداً: لا تواريخ / لا نشاط عددي /
  `sparse` / لا مشاكل.

## 13. أسئلة شائعة

**س: هل تحتاج الدوال الأربع إلى نماذج أو شبكة؟**
لا. الأربع كلها محركات قواعدية فوق التقاويم والمعاجم وجرود اللواحق
والسوابق، محلية وحتمية بالكامل.

**س: لماذا لم تتفكك كتابُهم قبل 1.41.0؟**
كان المفكك يفحص فئة الحروف العربية على الكلمة الخام؛ والفئة لا تحتوي
الحركات، فكل كلمة محملة بالتشكيل كانت تعامَل كنص غير عربي وتعيد عبارة
«نص غير عربي أو فارغ». الآن الفحص يجري على الصورة المنقّاة من التشكيل،
وهي الصورة نفسها التي يعمل عليها التفكيك.

**س: ما دقة التحويل الهجري؟**
إنه التقويم الهجري المدني الجدولي الحتمي (خوارزمية الكويتي) — قابل
للتكرار في كل مكان، لكن التقاويم القمرية المُلاحَظة (مثل أم القرى) قد
تنحرف ±1 يوم. كل مجال مُحوَّل يحمل هذا التحفظ في حقل `note`.

**س: ما الفرق بين `pronouns()` و`anaphora()`؟**
`pronouns()` هي نظرة مورفولوجية: أي الكلمات تحمل ضميراً متصلاً وما تشريح
الزوائد. `anaphora()` هي نظرة خطابية: إلى أين تشير الإحالات وكم تماسك
النص. استخدمهما معاً — الإشارة في `anaphora()` لأي كلمة هي عين الكلمة التي
يفككها `pronouns()`.

**س: هل تُصلح `spelling()` كل خطأ إملائي عربي؟**
لا — تطبّق جدول تصحيح صريحاً حتمياً (صور الهمزة الأولى، الهمزة على الواو،
الألف المقصورة، الأخطاء الشائعة). لا تخمّن أبداً: إذا لم تطابق أي قاعدة
فتمرّ الكلمة دون تغيير، وتبقى `confidence` مرتفعة تحديداً لأن القواعد
الملتبسة لا تنطلق أصلاً.

**س: الأعداد خام أم مقرَّبة؟**
خصائص السجل تحتفظ بالدقة العائمة الكاملة؛ و`to_dict()` وJSON سطر الأوامر
يقرّبان إلى 4 خانات عشرية.
