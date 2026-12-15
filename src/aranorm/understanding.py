"""The one-call understanding surface (since 1.36.0).

Two functions that answer the two most-asked "who/what/where is this text
talking about, and what is it about" questions in one call::

    from aranorm import entities, topics

    result = entities(text)
    result.entities           # offset-addressable EntitySpan records
    result.by_type["person"]  # grouped views
    result.person_count       # per-class counters

    topic = topics(text)
    topic.primary_topic       # "sport" / "legal" / "economy" / ...
    topic.confidence          # normalised top-2 gap in [0.0, 1.0]
    topic.top_topics          # top-3 topic names

Both surfaces reuse the exact engines the ``entities`` / ``topics`` CLI
commands and the ``analyze_entities`` / ``analyze_topics`` one-shots have
always used — one implementation, three entry points, no drift.

:func:`entities` is **rule-based and fully deterministic**: no models, no
network, no randomness. It detects six entity classes in Arabic text —
``person`` (title markers + frequent names), ``location`` (seed dictionary
plus geo-prefix absorption), ``organization``, ``money`` (amounts with
optional currency words), ``date`` (Gregorian and Hijri patterns) and
``phone`` — every detection anchored with exact character offsets so
callers can highlight or redact spans directly. The output of the same
input is always identical.

:func:`topics` scores each built-in topic lexicon against the document's
words and ranks topics by accumulated evidence. Confidence is the
normalised gap between the best and the runner-up score: a text whose best
topic clearly outruns the rest yields high confidence, while a text with
several near-equal scores yields a low confidence. Deterministic as well.

Validation contract: non-``str`` input raises
:class:`~aranorm.exceptions.InvalidTextError`; unknown entity types or
topics, or out-of-range parameters, raise
:class:`~aranorm.exceptions.ConfigurationError`. Empty or whitespace-only
text is valid: ``entities("")`` yields a result with zero entities and
``topics("")`` yields the ``general`` verdict with confidence ``0.0``.
Typical cost: sub-millisecond for a screenful of text.

Examples
--------
>>> from aranorm import entities, topics
>>> news = ("زار الرئيس القاهرة صباح اليوم والتقى وزير الخارجية "
...         "لبحث استثمارات تتجاوز مليون دولار في مشروع شركة البترول")
>>> r = entities(news)
>>> r.location_count
1
>>> r.entities[0].text, r.entities[0].entity_type, r.entities[0].confidence
('القاهرة', 'location', 0.8)
>>> r.original_text[r.entities[0].start : r.entities[0].end]
'القاهرة'
>>> p = entities("أتصل بالدكتور أحمد محمود على الرقم ٠٩٦٦٥٠١٢٣٤٥٦٧ أو عبر البريد")
>>> p.person_count, p.phone_count
(1, 1)
>>> p.entities[0].text
'أحمد محمود'
>>> entities("").entity_count
0
>>> t = topics("فاز المنتخب بالمباراة النهائية بعد هدف رائع في الدقيقة الأخيرة")
>>> t.primary_topic
'sport'
>>> t.confidence
1.0
>>> topics("المحامي حضر جلسة المحكمة بعد الاطلاع على القانون والمرافعة أمام القاضي").primary_topic
'legal'
>>> topics("").primary_topic
'general'
"""

from __future__ import annotations

from typing import List, Optional, Sequence

from aranorm.analysis.entity_analyzer import (
    ENTITY_TYPES,
    EntityAnalysisResult,
    EntityAnalyzer,
    EntitySpan,
)
from aranorm.analysis.topic_classifier import (
    ALL_TOPICS,
    TopicClassificationResult,
    TopicClassifier,
    TopicScore,
)
from aranorm.exceptions import ConfigurationError, InvalidTextError

__all__ = [
    "ALL_TOPICS",
    "ENTITY_TYPES",
    "EntityAnalysisResult",
    "EntitySpan",
    "TopicClassificationResult",
    "TopicScore",
    "entities",
    "topics",
]


def entities(
    text: str,
    *,
    detect_types: Optional[Sequence[str]] = None,
    name_threshold: int = 1,
    location_override: Optional[Sequence[str]] = None,
    organization_override: Optional[Sequence[str]] = None,
) -> EntityAnalysisResult:
    """Extract Arabic named entities in one call — rule-based, deterministic.

    Detects six entity classes (``person``, ``location``, ``organization``,
    ``money``, ``date``, ``phone``) with exact character offsets into the
    original string: ``text[span.start : span.end] == span.text`` always.

    Parameters
    ----------
    text:
        The input Arabic text.
    detect_types:
        Optional restriction to a subset of the six entity classes
        (see :data:`ENTITY_TYPES`); defaults to all six.
    name_threshold:
        Minimum title-marker run length (in tokens) to accept a person
        span; default 1.
    location_override:
        Optional extra location names merged into the built-in dictionary.
    organization_override:
        Optional extra organization names merged into the built-in
        dictionary.

    Example
    -------
    >>> from aranorm import entities
    >>> r = entities("زار الرئيس القاهرة صباح اليوم")
    >>> r.location_count
    1
    >>> entities("").entity_count
    0
    """
    if not isinstance(text, str):
        raise InvalidTextError("entities() expects a str, got " + type(text).__name__)
    detected: Optional[List[str]] = None
    if detect_types is not None:
        detected = []
        for entry in detect_types:
            if not isinstance(entry, str):
                raise InvalidTextError("entities() detect_types entries must be str, got " + type(entry).__name__)
            if entry not in ENTITY_TYPES:
                raise ConfigurationError(f"entities() unknown detect_type {entry!r}; known: {list(ENTITY_TYPES)}")
            detected.append(entry)
        if not detected:
            raise ConfigurationError("entities() detect_types must not be empty")
    if name_threshold < 1:
        raise ConfigurationError(f"entities() name_threshold must be >= 1, got {name_threshold!r}")
    locations: Optional[List[str]] = None
    if location_override is not None:
        for entry in location_override:
            if not isinstance(entry, str):
                raise InvalidTextError("entities() location_override entries must be str, got " + type(entry).__name__)
        locations = list(location_override)
    organizations: Optional[List[str]] = None
    if organization_override is not None:
        for entry in organization_override:
            if not isinstance(entry, str):
                raise InvalidTextError(
                    "entities() organization_override entries must be str, got " + type(entry).__name__
                )
        organizations = list(organization_override)
    analyzer = EntityAnalyzer(
        detect_types=detected,
        name_threshold=name_threshold,
        location_override=locations,
        organization_override=organizations,
    )
    return analyzer.analyze(text)


def topics(
    text: str,
    *,
    topics: Optional[Sequence[str]] = None,
    min_word_length: int = 3,
) -> TopicClassificationResult:
    """Classify Arabic text into a topic in one call — lexicon-based, deterministic.

    Scores each built-in topic lexicon (see :data:`ALL_TOPICS` for the
    labels) against the document and ranks topics by accumulated evidence;
    a marker-free text falls back to the ``general`` verdict.

    Parameters
    ----------
    text:
        The input Arabic text.
    topics:
        Optional restriction to a subset of the built-in topics; defaults
        to all of them.
    min_word_length:
        Minimum word length to count as evidence (default 3, engine
        minimum 2).

    Example
    -------
    >>> from aranorm import topics
    >>> topics("المحامي حضر جلسة المحكمة بعد الاطلاع على القانون").primary_topic
    'legal'
    >>> topics("").primary_topic
    'general'
    """
    if not isinstance(text, str):
        raise InvalidTextError("topics() expects a str, got " + type(text).__name__)
    selected: Optional[List[str]] = None
    if topics is not None:
        selected = []
        for entry in topics:
            if not isinstance(entry, str):
                raise InvalidTextError("topics() topics entries must be str, got " + type(entry).__name__)
            if entry not in ALL_TOPICS:
                raise ConfigurationError(f"topics() unknown topic {entry!r}; known: {list(ALL_TOPICS)}")
            selected.append(entry)
        if not selected:
            raise ConfigurationError("topics() topics must not be empty")
    if min_word_length < 2:
        raise ConfigurationError(f"topics() min_word_length must be >= 2, got {min_word_length!r}")
    classifier = TopicClassifier(topics=selected, min_word_length=min_word_length)
    return classifier.classify(text)
