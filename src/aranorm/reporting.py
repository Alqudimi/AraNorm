"""The one-call reporting surface (since 1.44.0).

One function that answers "give me the whole picture of this text" in a
single call — the composite digest that previously required nine separate
calls::

    from aranorm import report

    r = report(article)
    r.word_count            # Arabic words (composite text statistics)
    r.estimated_complexity  # simple / moderate / complex
    r.sentiment_label       # positive / negative / neutral
    r.dominant_emotion      # joy / sadness / anger / fear / ...
    r.primary_topic         # sport / economy / legal / general / ...
    r.entity_count          # named entities found (six classes)
    r.keywords              # most salient content words
    r.readability_label     # very_easy ... very_complex
    r.style_label           # formal / semi_formal / informal / mixed / digital
    r.summary_text          # extractive summary of the leading sentences

:func:`report` does **not** reimplement anything: it composes the
established one-call surfaces — :func:`~aranorm.textanalysis.textanalysis`
(statistics), :func:`~aranorm.insights.sentiment`,
:func:`~aranorm.assessment.emotions`, :func:`~aranorm.understanding.entities`,
:func:`~aranorm.understanding.topics`, :func:`~aranorm.insights.keywords`,
:func:`~aranorm.assessment.readability`, :func:`~aranorm.style.style` and
:func:`~aranorm.summarize.summarize` — so every field is bit-identical to
calling that surface directly (one implementation, ten entry points, no
drift). Everything is rule-based and fully deterministic: no models, no
network, no randomness.

Validation contract: non-``str`` input raises
:class:`~aranorm.exceptions.InvalidTextError`; ``top_n < 1`` or
``max_sentences < 1`` raise :class:`~aranorm.exceptions.ConfigurationError`.
Empty or whitespace-only text is valid: every sub-verdict falls back to its
documented empty contract (neutral sentiment / neutral emotion /
``general`` topic / zero entities / no keywords / ``unknown`` readability /
``digital`` style / empty summary).

Examples
--------
>>> from aranorm import report
>>> r = report(
...     "فاز المنتخب الوطني بالمباراة النهائية في الرياض مساء أمس وسط فرحة "
...     "كبيرة جماهيره. وقال المدرب إن الفريق حقق إنجازاً رائعاً بعد عمل "
...     "طويل، وأشاد الجماهير باللاعبين."
... )
>>> (r.word_count, r.sentence_count)
(26, 2)
>>> r.estimated_complexity
'moderate'
>>> r.sentiment_label
'positive'
>>> round(r.sentiment_score, 4)
0.425
>>> r.dominant_emotion
'joy'
>>> r.primary_topic
'sport'
>>> r.entity_count
2
>>> r.entities_by_type
{'person': 1, 'location': 1}
>>> r.keywords[0]
'المنتخب'
>>> r.readability_label
'easy'
>>> r.style_label
'digital'
>>> r.summary_sentence_count
2
>>> report("").word_count
0
>>> report("").primary_topic
'general'
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List

from aranorm.analysis.entity_analyzer import ENTITY_TYPES
from aranorm.exceptions import ConfigurationError, InvalidTextError

__all__ = ["TextReport", "report"]


@dataclass(frozen=True)
class TextReport:
    """The composite full-picture digest of one Arabic text.

    Every field is copied verbatim from the corresponding engine result —
    ``report(text).sentiment_label == sentiment(text).label`` always.
    Serializes via ``to_dict()`` / ``to_json()``; ``overview`` is a
    deterministic one-line digest for quick inspection.
    """

    original_text: str
    word_count: int
    sentence_count: int
    avg_sentence_length: float
    lexical_diversity: float
    estimated_complexity: str
    dialect_hint: Any
    sentiment_label: str
    sentiment_score: float
    dominant_emotion: str
    emotion_confidence: float
    primary_topic: str
    topic_confidence: float
    top_topics: List[str]
    entity_count: int
    entities_by_type: Dict[str, int] = field(default_factory=dict)
    keywords: List[str] = field(default_factory=list)
    keyword_count: int = 0
    readability_score: float = 0.0
    readability_label: str = "unknown"
    style_label: str = "digital"
    summary_text: str = ""
    summary_sentence_count: int = 0

    @property
    def overview(self) -> str:
        """One-line human digest of the report (deterministic)."""
        kw = "، ".join(self.keywords[:3]) if self.keywords else ""
        entity_bits = ", ".join(f"{kind}:{count}" for kind, count in self.entities_by_type.items())
        return (
            f"words={self.word_count} sentences={self.sentence_count} "
            f"complexity={self.estimated_complexity} "
            f"sentiment={self.sentiment_label}({self.sentiment_score:.4f}) "
            f"emotion={self.dominant_emotion}({self.emotion_confidence:.4f}) "
            f"topic={self.primary_topic}({self.topic_confidence:.4f}) "
            f"entities={self.entity_count}[{entity_bits}] "
            f"keywords=[{kw}] readability={self.readability_label}({self.readability_score:.2f}) "
            f"style={self.style_label} summary_sentences={self.summary_sentence_count}"
        )

    def to_dict(self) -> Dict[str, Any]:
        """Return a JSON-serialisable dictionary."""
        payload: Dict[str, Any] = {
            "original_text": self.original_text,
            "word_count": self.word_count,
            "sentence_count": self.sentence_count,
            "avg_sentence_length": self.avg_sentence_length,
            "lexical_diversity": round(self.lexical_diversity, 4),
            "estimated_complexity": self.estimated_complexity,
            "dialect_hint": self.dialect_hint,
            "sentiment_label": self.sentiment_label,
            "sentiment_score": self.sentiment_score,
            "dominant_emotion": self.dominant_emotion,
            "emotion_confidence": self.emotion_confidence,
            "primary_topic": self.primary_topic,
            "topic_confidence": self.topic_confidence,
            "top_topics": list(self.top_topics),
            "entity_count": self.entity_count,
            "entities_by_type": dict(self.entities_by_type),
            "keywords": list(self.keywords),
            "keyword_count": self.keyword_count,
            "readability_score": round(self.readability_score, 2),
            "readability_label": self.readability_label,
            "style_label": self.style_label,
            "summary_text": self.summary_text,
            "summary_sentence_count": self.summary_sentence_count,
            "overview": self.overview,
        }
        return payload

    def to_json(self, indent: int = 2, ensure_ascii: bool = False) -> str:
        """Return the result as a ready-to-write JSON string."""
        import json

        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=ensure_ascii)


def report(text: str, *, top_n: int = 5, max_sentences: int = 2) -> TextReport:
    """Build the composite full-picture report of one Arabic text in one call.

    Parameters
    ----------
    text:
        The input Arabic text (one or more sentences).
    top_n:
        How many keywords to keep (default 5, mirrors
        :func:`~aranorm.insights.keywords`).
    max_sentences:
        Maximum sentences in the extractive summary (default 2, mirrors
        :func:`~aranorm.summarize.summarize`).

    Returns
    -------
    TextReport
        Frozen composite record with the statistics verdict
        (``word_count``/``sentence_count``/``avg_sentence_length``/
        ``lexical_diversity``/``estimated_complexity``/``dialect_hint``),
        the sentiment verdict (``sentiment_label``/``sentiment_score``),
        the emotion verdict (``dominant_emotion``/``emotion_confidence``),
        the topic verdict (``primary_topic``/``topic_confidence``/
        ``top_topics``), the entity verdict (``entity_count``/
        ``entities_by_type``), the keyword verdict (``keywords``/
        ``keyword_count``), the readability verdict
        (``readability_score``/``readability_label``), the style verdict
        (``style_label``) and the extractive summary
        (``summary_text``/``summary_sentence_count``). Carries
        ``to_dict()`` / ``to_json()`` and the ``overview`` digest.

    Raises
    ------
    InvalidTextError
        If *text* is not a ``str``.
    ConfigurationError
        If ``top_n`` or ``max_sentences`` is ``< 1``.

    Example
    -------
    >>> from aranorm import report
    >>> r = report("فاز المنتخب الوطني بالمباراة النهائية في الرياض مساء أمس.")
    >>> r.primary_topic
    'sport'
    >>> r.sentiment_label
    'positive'
    >>> report("", top_n=0)
    Traceback (most recent call last):
        ...
    aranorm.exceptions.ConfigurationError: report() top_n must be >= 1, got 0
    """
    if not isinstance(text, str):
        raise InvalidTextError("report() expects a str, got " + type(text).__name__)
    if top_n < 1:
        raise ConfigurationError(f"report() top_n must be >= 1, got {top_n!r}")
    if max_sentences < 1:
        raise ConfigurationError(f"report() max_sentences must be >= 1, got {max_sentences!r}")

    # Imported lazily to keep the package import graph acyclic.
    from aranorm.assessment import emotions as _emotions
    from aranorm.assessment import readability as _readability
    from aranorm.insights import keywords as _keywords
    from aranorm.insights import sentiment as _sentiment
    from aranorm.style import style as _style
    from aranorm.summarize import summarize as _summarize
    from aranorm.textanalysis import textanalysis as _textanalysis
    from aranorm.understanding import entities as _entities
    from aranorm.understanding import topics as _topics

    stats = _textanalysis(text)
    sent = _sentiment(text)
    emo = _emotions(text)
    ent = _entities(text)
    topic = _topics(text)
    kws = _keywords(text, top_n=top_n)
    read = _readability(text)
    sty = _style(text)
    summary = _summarize(text, max_sentences=max_sentences)

    entities_by_type = {kind: len(ent.by_type[kind]) for kind in ENTITY_TYPES if kind in ent.by_type}
    return TextReport(
        original_text=text,
        word_count=stats.total_words,
        sentence_count=stats.sentence_count,
        avg_sentence_length=stats.avg_sentence_length,
        lexical_diversity=stats.lexical_diversity,
        estimated_complexity=stats.estimated_complexity,
        dialect_hint=stats.dialect_hint,
        sentiment_label=sent.label,
        sentiment_score=sent.score,
        dominant_emotion=emo.dominant_emotion,
        emotion_confidence=emo.confidence,
        primary_topic=topic.primary_topic,
        topic_confidence=topic.confidence,
        top_topics=list(topic.top_topics),
        entity_count=ent.entity_count,
        entities_by_type=entities_by_type,
        keywords=list(kws.top_keywords),
        keyword_count=kws.keyword_count,
        readability_score=read.score,
        readability_label=read.readability_label,
        style_label=sty.label,
        summary_text=summary.summary_text,
        summary_sentence_count=summary.summary_sentence_count,
    )


def _manifest() -> Dict[str, Any]:  # pragma: no cover - informational helper
    return {
        "functions": ["report"],
        "composed_surfaces": [
            "textanalysis",
            "sentiment",
            "emotions",
            "entities",
            "topics",
            "keywords",
            "readability",
            "style",
            "summarize",
        ],
        "complexity_labels": ["simple", "moderate", "complex"],
        "sentiment_labels": ["positive", "negative", "neutral"],
        "topic_labels_source": "aranorm.understanding.ALL_TOPICS",
        "method": "rule_and_dictionary_composite_digest_over_established_one_call_surfaces",
        "deterministic": True,
        "empty_input": "zeroed statistics with each sub-verdict's documented empty contract",
    }
