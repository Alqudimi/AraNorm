"""Example 17: Utility toolbox.

Demonstrates language detection, keyboard-layout repair, fuzzy matching,
tokenization, light stemming, root extraction, text statistics, and the
input validators.
"""

from aranorm.utils import (
    compare_stats,
    compute_stats,
    stem,
    stem_sentence,
    word_tokenize,
)
from aranorm.utils.fuzzy_matcher import FuzzyArabicMatcher
from aranorm.utils.keyboard_fixer import ArabicKeyboardFixer
from aranorm.utils.language_detector import LanguageDetector
from aranorm.utils.root_extractor import extract_root
from aranorm.utils.tokenizer import ArabicTokenizer
from aranorm.utils.validators import validate_text

# ── 1. Language detection: Arabic / Arabizi / Latin / mixed ────────────────────
detector = LanguageDetector()
samples = [
    "أنا أحب اللغة العربية",  # arabic
    "ana a7ib al 3arabiyya",  # arabizi
    "The quick brown fox",  # latin
    "أنا 7abibi good",  # mixed
]
print("Language detection:")
for text in samples:
    detail = detector.detect_detailed(text)
    print(
        f"  {detail.label:8} (ar {detail.arabic_ratio:.0%} / la "
        f"{detail.latin_ratio:.0%}, conf {detail.confidence:.0%})  {text}"
    )
print()

# ── 2. Keyboard-layout repair (QWERTY typing with Arabic in mind) ──────────────
fixer = ArabicKeyboardFixer(preserve_numbers=False)
print("Keyboard fixer:")
for typed in ("a;v", "hgsbl 6gd;l", ";d4 hg9hg"):
    print(f"  {typed!r:16} → {fixer.fix_text(typed)!r}")
reverse = ArabicKeyboardFixer()
print(f"  Arabic layout → English: {'مرحبا'!r} → " f"{reverse.fix_arabic_layout_text('مرحبا')!r}")
report = fixer.fix_report("a;v")
print(f"  fix_report: {report.fixed_count}/{len(report.words)} words repaired")
print()

# ── 3. Fuzzy matching with stem/root boosting ──────────────────────────────────
matcher = FuzzyArabicMatcher(["كتابٌ", "مكتبة", "كُتّب", "سيارة", "مكتبة"])
print("Fuzzy search for 'كتب':")
for match in matcher.search("كتب", threshold=0.5, limit=3):
    print(f"  {match.candidate:8} score={match.score:.2f} " f"stem={match.stemmed} root={match.root}")
print()

# ── 4. Tokenization: sentences, words, offsets ─────────────────────────────────
tokenizer = ArabicTokenizer()
text = "أهلاً بكم في المؤتمر. كيف حالكم اليوم؟"
sentences = tokenizer.split_sentences(text)
print(f"Sentences ({len(sentences)}): {[s.text for s in sentences]}")
detailed = tokenizer.tokenize_detailed(text)
first = detailed[0]
print(
    f"First token: {first.text!r} at [{first.start}:{first.end}] "
    f"(arabic={first.is_arabic}, punct={first.is_punctuation})"
)
print(f"word_tokenize helper: {word_tokenize(text)}")
print()

# ── 5. Light stemming and trilateral roots ─────────────────────────────────────
print("Stemming and roots:")
for word in ("المدارس", "يكتبون", "مكتبة", "واستخرج"):
    print(f"  {word:10} stem={stem(word):8} root={extract_root(word)}")
print(f"  Sentence: {stem_sentence('يكتبون الدروس بانتظام')}")
print()

# ── 6. Text statistics and side-by-side comparison ─────────────────────────────
stats = compute_stats("أنا أحب اللغة العربية وأدرسها كل يوم")
print("TextStats:")
print(f"  words={stats.word_count} sentences={stats.sentence_count} " f"vocabulary={stats.vocabulary_size}")
print(f"  readability={stats.readability_score:.0f}/100 " f"({stats.readability_label}) top={stats.top_words[:2]}")
comparison = compare_stats("نص قصير", "نص عربي أطول بكثير يحتوي على كلمات عديدة متتابعة")
print(f"compare_stats delta word_count: {comparison['delta']['word_count']:+d}")
print()

# ── 7. Input validators ────────────────────────────────────────────────────────
print("Validators:")
print(f"  valid:  {validate_text('نص سليم', max_length=100)!r}")
for bad, kwargs in ((123, {}), ("نص طويل جداً" * 10, {"max_length": 20})):
    try:
        validate_text(bad, **kwargs)
    except Exception as error:  # AraNormError subclasses ValueError here
        print(f"  rejected: {type(error).__name__}: {error}")
