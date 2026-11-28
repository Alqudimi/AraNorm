"""Example 13: The analyzer toolbox — one text, twelve lenses.

Demonstrates sentiment, emotions, readability, complexity, keywords,
entities, topics, summarization, idioms, pronoun clitics, the composite
quality score, and the one-pass profiler.
"""

from aranorm.analysis import (
    ArabicReadabilityAnalyzer,
    ArabicTextSummarizer,
    EmotionAnalyzer,
    EntityAnalyzer,
    IdiomAnalyzer,
    KeywordExtractor,
    PronounAnalyzer,
    SentimentAnalyzer,
    TopicClassifier,
    profile_text,
)
from aranorm.analysis.complexity_analyzer import ComplexityAnalyzer
from aranorm.analysis.quality_score import analyze_quality

TEXT = """
أعلن الدكتور أحمد المصري أن مستشفى الملك فيصل بالرياض حصل على تمويل قدره
5 مليون ريال يوم 15-03-2025. وقال إن الخطة الصحية الشاملة تهدف إلى تطوير
العلاج والرعاية للمرضى، وهذا نجاح كبير وفرحة حقيقية للجميع بإذن الله.
لكن التحديات ما زالت قائمة والقلق موجود، فما شاء الله على المجهود المبذول.
"""

# ── 1. Sentiment (polarity) ────────────────────────────────────────────────────
sentiment = SentimentAnalyzer().analyze(TEXT)
print(f"Sentiment:      {sentiment.label} ({sentiment.score:+.2f}, " f"confidence {sentiment.confidence:.0%})")

# ── 2. Emotions (eight Plutchik-style buckets) ────────────────────────────────
emotion = EmotionAnalyzer().analyze(TEXT)
print(f"Dominant emotion: {emotion.dominant_emotion} " f"(confidence {emotion.confidence:.0%})")

# ── 3. Readability ─────────────────────────────────────────────────────────────
readability = ArabicReadabilityAnalyzer().analyze(TEXT)
print(f"Readability:    {readability.score:.1f}/100 ({readability.readability_label})")

# ── 4. Morphological complexity ────────────────────────────────────────────────
complexity = ComplexityAnalyzer().analyze(TEXT)
print(
    f"Complexity:     {complexity.label} (avg word length "
    f"{complexity.avg_word_length:.1f}, fused forms {complexity.fused_ratio:.0%})"
)
print()

# ── 5. Keywords ────────────────────────────────────────────────────────────────
keywords = KeywordExtractor(top_n=5).extract(TEXT)
print("Top keywords:")
for word, score in keywords.keywords:
    print(f"  {word:12} {score:.4f}")
print()

# ── 6. Named entities (persons, money, dates …) ────────────────────────────────
entities = EntityAnalyzer().analyze(TEXT)
print(f"Entities ({entities.entity_count}):")
for span in entities.entities:
    print(f"  {span.entity_type:12} {span.text} [{span.start}:{span.end}]")
print()

# ── 7. Topic classification ────────────────────────────────────────────────────
topic = TopicClassifier().classify(TEXT)
print(f"Topic:          {topic.primary_topic} (confidence {topic.confidence:.0%})")
print(f"Top-3:          {topic.top_topics}")
print()

# ── 8. Extractive summarization ────────────────────────────────────────────────
summary = ArabicTextSummarizer(max_sentences=1).summarize(TEXT)
print(f"Summary:        {summary.summary_text.strip()}")
print(f"Compression:    {summary.compression_ratio:.0%}")
print()

# ── 9. Idiom detection ─────────────────────────────────────────────────────────
idioms = IdiomAnalyzer().analyze(TEXT)
print(f"Idioms ({idioms.idiom_count}):")
for span in idioms.idioms:
    print(f"  {span.text} → {span.canonical} ({span.category})")
print()

# ── 10. Pronoun / clitic decomposition ────────────────────────────────────────
pronouns = PronounAnalyzer()
print("Clitic decomposition:")
for token in ("وكتابهم", "بالمدرسة", "يكتبون"):
    decomposition = pronouns.analyze(token)
    print(
        f"  {token:10} = {'+'.join(decomposition.prefixes)} + "
        f"{decomposition.stem} + {'+'.join(decomposition.suffixes) or '-'}"
    )
print()

# ── 11. Composite quality score ────────────────────────────────────────────────
quality = analyze_quality(TEXT)
print(f"Quality score:  {quality.score:.1f}/100 ({quality.label})")

# ── 12. One-pass profiler (22 axes + insights) ─────────────────────────────────
profile = profile_text(TEXT)
print(f"Profiler axes:  {len(profile.axes)}")
for insight in profile.insights[:3]:
    print(f"  [{insight.rule}] {insight.message}")
