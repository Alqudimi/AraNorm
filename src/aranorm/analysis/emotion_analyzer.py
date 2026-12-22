"""Arabic emotion detection across eight Plutchik-style buckets.

While :class:`SentimentAnalyzer` reduces a text to a single polarity number,
readers often want to know *which* emotion a text expresses. This module
tags words against an emotion lexicon organized into eight buckets and
reports the dominant emotion together with the full distribution.

**Prefix-aware matching (since 1.34.0):** real Arabic prose glues the
definite article ``ال``, the conjunction ``و`` and the prepositions
``ب ل ك ف`` directly onto words (``النجاح``، ``وفرحان``، ``بالخوف``،
``والقلق``). Before 1.34.0 only bare lexicon forms matched, so typical
prose matched almost nothing; now both lexicon entries and input tokens
are reduced to prefix-free candidate forms before lookup (exact forms
win over stripped ones, one clitic layer, stems of at least three
characters). Every bare form that matched before still matches.

+----------+---------------------------------------------------------------+
| Bucket   | Representative vocabulary                                     |
+----------+---------------------------------------------------------------+
| joy      | سعادة، فرح، بهجة، ابتسامة، رائع، ممتاز، جميل، حب، نجاح،       |
|          | تهنئة، ضحك                                                    |
+----------+---------------------------------------------------------------+
| sadness  | حزن، بكاء، دموع، ألم، فقد، وفاة، كآبة، أسي، شجن، فقدت،      |
|          | خسارة                                                         |
+----------+---------------------------------------------------------------+
| anger    | غضب، عصبية، غاضب، سخط، استياء، احتقان، صراخ، كراهية          |
+----------+---------------------------------------------------------------+
| fear     | خوف، رعب، رهبة، وجل، فزع، ذعر، قلق، هلع، مرعب، مخيف          |
+----------+---------------------------------------------------------------+
| surprise | مفاجأة، الدهشة، استغراب، مستغرب، مفاجئ، صدمة، غير متوقع      |
+----------+---------------------------------------------------------------+
| disgust  | اشمئزاز، مقرف، بغيض، تقزز، مقزز، كريه، منفور                  |
+----------+---------------------------------------------------------------+
| trust    | ثقة، أمان، طمأنينة، اطمئنان، موثوق، صادق، أمانة، مخلص         |
+----------+---------------------------------------------------------------+
| hope     | أمل، تمني، توقع، تفاؤل، متفائل، أمنية، رجاء، منتظر            |
+----------+---------------------------------------------------------------+

The dominant emotion is the bucket with the highest match count; if several
buckets tie, the first one in lexical order wins. An empty result returns
``"neutral"`` with a zeroed distribution.

Example
-------
>>> from aranorm.analysis.emotion_analyzer import analyze_emotions
>>> result = analyze_emotions("هذا نجاح رائع وممتاز")
>>> result.dominant_emotion
'joy'
"""

from __future__ import annotations
import re
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Tuple

from aranorm.exceptions import InvalidTextError

_DIA_RE = re.compile(r"[\u064B-\u0652\u0670\u0640]")
_ARABIC_WORD = re.compile(r"[\u0621-\u064A\u0671-\u06D3]{2,}")

# Each bucket maps canonical tokens to their normalized forms.
_EMOTION_LEXICON: Dict[str, Tuple[str, ...]] = {
    "joy": (
        "سعادة",
        "سعادته",
        "سعادتها",
        "فرح",
        "فرحة",
        "فرحان",
        "بهجة",
        "مبهج",
        "ابتسامة",
        "يبتسم",
        "رائع",
        "رائعة",
        "ممتاز",
        "ممتازة",
        "جميل",
        "جميلة",
        "حب",
        "محبة",
        "يحب",
        "نجاح",
        "ينجح",
        "تهنئة",
        "مبارك",
        "الضحك",
        "ضاحك",
        "مغبوط",
    ),
    "sadness": (
        "حزن",
        "حزين",
        "يحتزن",
        "بكاء",
        "دموع",
        "دمعه",
        "ألم",
        "الم",
        "فقد",
        "فقدت",
        "وفاة",
        "كآبة",
        "اكتئاب",
        "أسى",
        "شجن",
        "كرب",
        "خسارة",
        "كسر",
    ),
    "anger": (
        "غضب",
        "غاضب",
        "عصبية",
        "عصبي",
        "سخط",
        "استياء",
        "احتقان",
        "صراخ",
        "كراهية",
        "بغيض",
        "مقزز",
        "حقد",
        "ضيق",
        "انزعاج",
        "منزعج",
    ),
    "fear": (
        "خوف",
        "خائف",
        "رعب",
        "مرعوب",
        "وجل",
        "رهبة",
        "المرعب",
        "فزع",
        "فزعان",
        "ذعر",
        "قلق",
        "قلقان",
        "هلع",
        "مرعب",
        "مخيف",
        "توتر",
        "متوتر",
        "جزع",
    ),
    "surprise": (
        "مفاجأة",
        "المفاجأة",
        "مفاجئ",
        "مفاجئة",
        "دهشة",
        "مندهش",
        "استغراب",
        "مستغرب",
        "صدمة",
        "مصعوق",
        "غير",
        "متوقع",
    ),
    "disgust": (
        "اشمئزاز",
        "مقرف",
        "مقيت",
        "بغيض",
        "تقزز",
        "مقزز",
        "كريه",
        "منفور",
        "شنيع",
        "فظيع",
        "نتن",
    ),
    "trust": (
        "ثقة",
        "ثقة",
        "أمان",
        "امان",
        "اطمئنان",
        "طمأنينة",
        "موثوق",
        "صادق",
        "صديق",
        "أمانة",
        "امانة",
        "مخلص",
        "إخلاص",
        "اخلاص",
        "وفاء",
        "مصدوق",
    ),
    "hope": (
        "أمل",
        "امل",
        "آمال",
        "تمني",
        "توقع",
        "يتوقع",
        "تفاؤل",
        "متفائل",
        "أمنية",
        "امنية",
        "رجاء",
        "مرجو",
        "منتظر",
        "يرجو",
    ),
}

# Canonical normalized forms per bucket for fast lookup.
#
# Since 1.34.0 the lookup is **prefix-aware**: real Arabic prose glues the
# definite article (ال), the conjunction و and prepositions (ب ل ك ف) onto
# words (النجاح، وفرحان، بالخوف، والقلق), so both the lexicon and the input
# tokens are reduced to prefix-free candidates before matching. Every bare
# form that matched before 1.34.0 still matches (the candidate set is a
# strict superset of the old one).

# Clitic prefixes stripped from lexicon entries and input tokens, longest first.
_PREFIXES: Tuple[str, ...] = ("وال", "بال", "كال", "فال", "لل", "ال", "و", "ب", "ل", "ك", "ف")

# Minimum length of a token AFTER stripping (guards against degenerate 1-2 char remains).
_MIN_STEM_LEN = 3


def _strip_prefixes(token: str) -> Tuple[str, ...]:
    """Return deterministic prefix-free candidate forms of *token*.

    The full token always comes first; then each single clitic removal that
    leaves a stem of at least ``_MIN_STEM_LEN`` characters. Only one prefix
    layer is removed (real clitics do not stack deeper than that in this
    lexicon's vocabulary).
    """
    forms: List[str] = [token]
    for prefix in _PREFIXES:
        if token.startswith(prefix) and len(token) - len(prefix) >= _MIN_STEM_LEN:
            stripped = token[len(prefix) :]
            if stripped not in forms:
                forms.append(stripped)
    return tuple(forms)


def _normalize_tokens(tokens: Tuple[str, ...]) -> List[str]:
    """Strip diacritics and normalize hamza-bearing alef forms."""
    out: List[str] = []
    for token in tokens:
        cleaned = _DIA_RE.sub("", token)
        out.append(cleaned.translate(str.maketrans("أإآ", "ااا")))
    return out


_NORMALIZED_LEXICON: Dict[str, frozenset] = {}
for _bucket, _tokens in _EMOTION_LEXICON.items():
    _forms: set = set()
    for _tok in _normalize_tokens(_tokens):
        for _form in _strip_prefixes(_tok):
            _forms.add(_form)
    _NORMALIZED_LEXICON[_bucket] = frozenset(_forms)


@dataclass
class EmotionCounts:
    """Per-bucket match counts found in the analyzed text."""

    joy: int = 0
    sadness: int = 0
    anger: int = 0
    fear: int = 0
    surprise: int = 0
    disgust: int = 0
    trust: int = 0
    hope: int = 0

    def to_dict(self) -> Dict[str, int]:
        return {
            "joy": self.joy,
            "sadness": self.sadness,
            "anger": self.anger,
            "fear": self.fear,
            "surprise": self.surprise,
            "disgust": self.disgust,
            "trust": self.trust,
            "hope": self.hope,
        }

    def total(self) -> int:
        return self.joy + self.sadness + self.anger + self.fear + self.surprise + self.disgust + self.trust + self.hope


@dataclass
class EmotionAnalysisResult:
    """Result of an emotion analysis over Arabic text."""

    text: str
    dominant_emotion: str
    counts: EmotionCounts
    matched_words: Dict[str, List[str]]

    @property
    def confidence(self) -> float:
        """Share of dominant emotion matches among all emotion matches."""
        total = self.counts.total()
        if total == 0:
            return 0.0
        dominant = getattr(self.counts, self.dominant_emotion, 0)
        return dominant / total

    def to_dict(self) -> Dict[str, Any]:
        return {
            "text": self.text,
            "dominant_emotion": self.dominant_emotion,
            "confidence": self.confidence,
            "counts": self.counts.to_dict(),
            "matched_words": self.matched_words,
        }

    def to_json(self, indent: Optional[int] = 2, ensure_ascii: bool = False) -> str:
        import json

        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=ensure_ascii)


def _bucket_for(normalized: str) -> Optional[str]:
    """Return the first bucket whose lexicon contains any prefix-free form of *normalized*.

    Exact (unstripped) forms are tried before clitic-stripped variants, so an
    exact lexicon hit always wins over a stripped one — deterministic order.
    """
    for form in _strip_prefixes(normalized):
        for bucket, forms in _NORMALIZED_LEXICON.items():
            if form in forms:
                return bucket
    return None


class EmotionAnalyzer:
    """Plutchik-style emotion detection for Arabic text.

    Example
    -------
    >>> analyzer = EmotionAnalyzer()
    >>> result = analyzer.analyze("خوف وذعر مع رغبة في النجاة")
    >>> result.dominant_emotion in ("fear", "anger", "surprise")
    True
    """

    def __init__(self) -> None:
        self._word_re = _ARABIC_WORD
        self._dia_re = _DIA_RE

    # ── Internals ────────────────────────────────────────────────────────────

    def _normalize_word(self, word: str) -> str:
        cleaned = self._dia_re.sub("", word)
        return cleaned.translate(str.maketrans("أإآ", "ااا"))

    # ── Public API ───────────────────────────────────────────────────────────

    def analyze(self, text: str) -> EmotionAnalysisResult:
        """Detect the emotion distribution of *text*."""
        counts = EmotionCounts()
        matched_words: Dict[str, List[str]] = {bucket: [] for bucket in counts.to_dict()}
        for word in self._word_re.findall(text):
            bucket = _bucket_for(self._normalize_word(word))
            if bucket is None:
                continue
            current = getattr(counts, bucket)
            setattr(counts, bucket, current + 1)
            if word not in matched_words[bucket]:
                matched_words[bucket].append(word)
        total = counts.total()
        dominant = "neutral"
        if total > 0:
            dominant = max(
                (bucket for bucket in counts.to_dict() if getattr(counts, bucket) > 0),
                key=lambda bucket: (getattr(counts, bucket), bucket),
            )
        return EmotionAnalysisResult(
            text=text,
            dominant_emotion=dominant,
            counts=counts,
            matched_words=matched_words,
        )

    def analyze_batch(self, texts: List[str]) -> List[EmotionAnalysisResult]:
        """Analyze a list of texts independently."""
        return [self.analyze(text) for text in texts]


def analyze_emotions(text: str) -> EmotionAnalysisResult:
    """Module-level convenience wrapper over :class:`EmotionAnalyzer`."""
    return EmotionAnalyzer().analyze(text)


# ── Corpus-wide emotions (since 1.55.0) ──────────────────────────────────────


@dataclass
class EmotionDoc:
    """Per-document emotion verdict inside an :class:`EmotionCorpusReport`.

    Field-identical to :meth:`EmotionAnalysisResult.to_dict` (zero drift
    with :func:`analyze_emotions`) minus the echoed ``text`` plus the
    document position and the derived ``total_matches`` helper.
    """

    index: int  # position of the document in the input
    dominant_emotion: str
    confidence: float
    counts: Dict[str, int]
    matched_words: Dict[str, List[str]]
    total_matches: int

    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "dominant_emotion": self.dominant_emotion,
            "confidence": self.confidence,
            "counts": dict(self.counts),
            "matched_words": {bucket: list(words) for bucket, words in self.matched_words.items()},
            "total_matches": self.total_matches,
        }


@dataclass
class EmotionCorpusReport:
    """Corpus-wide emotion report (since 1.55.0).

    Attributes
    ----------
    texts_count:
        Number of documents in the input.
    documents:
        One :class:`EmotionDoc` per input document, in input order
        (dominant emotion, confidence, per-bucket ``counts``, the
        ``matched_words`` evidence chain and ``total_matches`` —
        field-identical to ``analyze_emotions(t)`` apart from the echoed
        ``text``).
    emotion_counts:
        Corpus-wide per-bucket totals — the sum of every document's
        bucket counts, in the canonical bucket order (``joy``, ``sadness``,
        ``anger``, ``fear``, ``surprise``, ``disgust``, ``trust``, ``hope``).
    verdict_counts:
        ``dominant emotion -> document count`` over the documents; keys
        follow first-occurrence order so the report is deterministic.
    dominant_emotion:
        The most frequent per-document verdict (``None`` for an empty
        corpus); ties resolve to the earlier first occurrence.
    dominant_count:
        How many documents carry the dominant verdict.
    most_emotional:
        Index of the document with the highest ``total_matches`` among
        documents that carry emotion evidence (``None`` when no document
        carries evidence); ties resolve to the earlier index.
    emotional:
        Documents with at least one emotion-lexicon match.
    unevidenced:
        Documents with zero emotion matches — reported as *without
        emotion evidence*, never invented (their ``neutral`` verdict is
        the honest absence of evidence, not a confident one).
    recommendations:
        Deterministic, actionable next steps.
    """

    texts_count: int
    documents: List[EmotionDoc] = field(default_factory=list)
    emotion_counts: Dict[str, int] = field(default_factory=dict)
    verdict_counts: Dict[str, int] = field(default_factory=dict)
    dominant_emotion: Optional[str] = None
    dominant_count: int = 0
    most_emotional: Optional[int] = None
    emotional: int = 0
    unevidenced: int = 0
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "texts_count": self.texts_count,
            "documents": [d.to_dict() for d in self.documents],
            "emotion_counts": dict(self.emotion_counts),
            "verdict_counts": dict(self.verdict_counts),
            "dominant_emotion": self.dominant_emotion,
            "dominant_count": self.dominant_count,
            "most_emotional": self.most_emotional,
            "emotional": self.emotional,
            "unevidenced": self.unevidenced,
            "recommendations": list(self.recommendations),
        }

    def to_json(self, *, indent: Optional[int] = 2) -> str:
        import json

        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)

    def summary(self) -> str:
        if self.texts_count == 0:
            return "Empty corpus."
        return (
            f'Emotions: {self.texts_count} text(s) — dominant "{self.dominant_emotion}" '
            f"({self.dominant_count} doc(s)); "
            f"{self.emotional} emotional + {self.unevidenced} without emotion evidence."
        )


class EmotionCorpusAnalyzer:
    """Corpus-wide emotions over :class:`EmotionAnalyzer` (since 1.55.0).

    Classifies every document with the exact default
    :class:`EmotionAnalyzer` engine (zero drift with
    :func:`analyze_emotions`), then aggregates the per-document verdicts
    into a corpus report: the corpus-wide per-bucket totals in canonical
    bucket order, the dominant-verdict distribution in first-occurrence
    order with the earlier-first-occurrence tie rule, the most emotional
    document with the earlier-index tie rule, and the honest emotional /
    unevidenced split — a document with zero emotion matches is reported
    as *without emotion evidence*, never as a confident "neutral"
    verdict.  Fully deterministic: the same corpus produces
    byte-identical JSON in every process.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.
    """

    def analyze(self, texts: Iterable[str]) -> EmotionCorpusReport:
        if isinstance(texts, str):
            raise InvalidTextError(
                "EmotionCorpusAnalyzer.analyze() expects an iterable of str documents, got a single str"
            )
        corpus = list(texts)
        for i, text in enumerate(corpus):
            if not isinstance(text, str):
                raise InvalidTextError(f"document at index {i} is {type(text).__name__}, expected str")

        results = EmotionAnalyzer().analyze_batch(corpus)

        documents = [
            EmotionDoc(
                index=i,
                dominant_emotion=r.dominant_emotion,
                confidence=r.confidence,
                counts=r.counts.to_dict(),
                matched_words={bucket: list(words) for bucket, words in r.matched_words.items()},
                total_matches=r.counts.total(),
            )
            for i, r in enumerate(results)
        ]

        emotion_counts: Dict[str, int] = {}
        for bucket in (documents[0].counts if documents else EmotionCounts().to_dict()):
            emotion_counts[bucket] = sum(doc.counts.get(bucket, 0) for doc in documents)

        verdict_counts: Dict[str, int] = {}
        for doc in documents:
            verdict_counts[doc.dominant_emotion] = verdict_counts.get(doc.dominant_emotion, 0) + 1

        dominant_emotion: Optional[str] = None
        dominant_count = 0
        for verdict, count in verdict_counts.items():  # first-occurrence order
            if count > dominant_count:
                dominant_emotion = verdict
                dominant_count = count

        evidential_indices = [d.index for d in documents if d.total_matches > 0]
        emotional = len(evidential_indices)
        unevidenced = len(documents) - emotional

        most_emotional: Optional[int] = None
        if evidential_indices:
            best = -1
            for idx in evidential_indices:  # input order → earlier index wins ties
                total = documents[idx].total_matches
                if total > best:
                    best, most_emotional = total, idx

        recommendations: List[str] = []
        if corpus and emotional == 0:
            recommendations.append(
                "No emotion-bearing words found in any document — the texts may be "
                "factual content or use vocabulary outside the built-in emotion lexicon; "
                "verify with analyze_emotions() on individual documents."
            )
        elif unevidenced > 0:
            recommendations.append(
                f"{unevidenced} document(s) carry no emotion evidence — review them "
                "individually with analyze_emotions()."
            )
        if dominant_count == len(documents) and len(documents) > 1 and emotional > 0:
            recommendations.append(
                f'The whole corpus leans "{dominant_emotion}" — route it as a '
                "uniform-emotion collection or check the tone with analyze_sentiment()."
            )
        if len(verdict_counts) > 1 and unevidenced < len(documents):
            recommendations.append(
                "Mixed-emotion corpus — route documents by their verdict from verdict_counts, "
                "group same-emotion documents with cluster(), or rank matches with search()."
            )
        if emotional > 0 and dominant_emotion in ("sadness", "anger", "fear", "disgust"):
            recommendations.append(
                f'The corpus leans toward a negative-valence emotion ("{dominant_emotion}") — '
                "check the polarity with corpus_sentiment() before triage."
            )

        return EmotionCorpusReport(
            texts_count=len(corpus),
            documents=documents,
            emotion_counts=emotion_counts,
            verdict_counts=verdict_counts,
            dominant_emotion=dominant_emotion,
            dominant_count=dominant_count,
            most_emotional=most_emotional,
            emotional=emotional,
            unevidenced=unevidenced,
            recommendations=recommendations,
        )


def analyze_corpus_emotions(texts: Iterable[str]) -> EmotionCorpusReport:
    """One-call corpus emotions — thin wrapper over :class:`EmotionCorpusAnalyzer`.

    Example
    -------
    >>> report = analyze_corpus_emotions(["نجاح رائع وممتاز", "حزن ودموع"])
    >>> report.dominant_emotion in ("joy", "sadness", "neutral")
    True
    >>> report.unevidenced
    0
    """
    return EmotionCorpusAnalyzer().analyze(texts)
