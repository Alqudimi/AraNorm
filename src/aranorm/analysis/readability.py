"""Arabic text readability analysis.

Provides :class:`ArabicReadabilityAnalyzer` which computes multiple
readability metrics specifically calibrated for Arabic text, including:

* **Sentence complexity** (average sentence length, max sentence length)
* **Vocabulary richness** (type-token ratio, hapax legomena ratio)
* **Morphological density** (average word length in characters, diacritic ratio)
* **Structural complexity** (subordinate clause indicators, sentence variance)
* **Flesch-inspired Arabic Readability Score (FARS)** — a 0–100 score where
  higher is easier to read.

All metrics are heuristic approximations; no morphological analyser is required.

Example
-------
>>> from aranorm.analysis.readability import ArabicReadabilityAnalyzer
>>>
>>> analyzer = ArabicReadabilityAnalyzer()
>>> result = analyzer.analyze("أعلن الرئيس عن خطة اقتصادية شاملة تستهدف تحقيق نمو مستدام")
>>> print(result.readability_label)
easy
>>> print(result.score)
70.0
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Tuple

from aranorm.exceptions import InvalidTextError

# ── Patterns ──────────────────────────────────────────────────────────────────

_ARABIC_WORD = re.compile(r"[\u0621-\u064A\u0671-\u06D3]+")
_DIACRITICS = re.compile(r"[\u064B-\u0652\u0670]")
_SENTENCE_SPLIT = re.compile(r"[.!?؟؛…\n]+")
_TATWEEL = re.compile(r"\u0640+")

# Complexity indicator words (subordinating conjunctions, relative pronouns)
_COMPLEXITY_MARKERS = frozenset(
    {
        "الذي",
        "التي",
        "الذين",
        "اللواتي",
        "اللتان",
        "اللذان",
        "حيث",
        "عندما",
        "بينما",
        "لأن",
        "لأنه",
        "لكي",
        "حتى",
        "إذا",
        "إذ",
        "إذن",
        "لو",
        "لولا",
        "أن",
        "أنه",
        "أنها",
        "مما",
        "مما",
        "كلما",
        "طالما",
        "بما",
        "فيما",
    }
)

# Connectors / discourse markers (medium complexity)
_CONNECTORS = frozenset(
    {
        "لذلك",
        "بالتالي",
        "وبالتالي",
        "وإن",
        "ومع ذلك",
        "بالإضافة",
        "علاوة على ذلك",
        "من جهة",
        "من جهة أخرى",
        "في حين",
        "في ضوء",
        "استناداً",
        "تبعاً",
    }
)


# ── Result dataclass ──────────────────────────────────────────────────────────


@dataclass
class ReadabilityResult:
    """Readability analysis for one Arabic text.

    Attributes
    ----------
    text_preview:
        First 80 characters of the original text.
    score:
        Composite readability score (0–100); higher = easier to read.
    readability_label:
        ``"very_easy"``, ``"easy"``, ``"moderate"``, ``"complex"``,
        ``"very_complex"``.
    sentence_count:
        Number of detected sentences.
    word_count:
        Total Arabic words.
    unique_words:
        Vocabulary size (unique Arabic words).
    avg_sentence_length:
        Mean words per sentence.
    max_sentence_length:
        Longest sentence (in words).
    sentence_length_variance:
        Variance of sentence lengths.
    avg_word_length:
        Mean Arabic characters per word.
    long_word_ratio:
        Fraction of words longer than the configured easy-word threshold.
    type_token_ratio:
        ``unique_words / word_count`` — vocabulary diversity.
    hapax_ratio:
        Fraction of words appearing exactly once.
    diacritic_ratio:
        Fraction of Arabic characters that are diacritics.
    complexity_marker_count:
        Count of subordinate-clause markers found.
    connector_count:
        Count of discourse connectors found.
    detail:
        Raw sub-score breakdown for each metric component.
    """

    text_preview: str
    score: float
    readability_label: str

    # Sentence metrics
    sentence_count: int
    word_count: int
    unique_words: int
    avg_sentence_length: float
    max_sentence_length: int
    sentence_length_variance: float

    # Word metrics
    avg_word_length: float
    long_word_ratio: float
    type_token_ratio: float
    hapax_ratio: float
    diacritic_ratio: float

    # Complexity
    complexity_marker_count: int
    connector_count: int

    # Raw component scores
    detail: Dict[str, float] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Return a JSON-serialisable dictionary."""
        return {
            "score": self.score,
            "readability_label": self.readability_label,
            "sentence_count": self.sentence_count,
            "word_count": self.word_count,
            "unique_words": self.unique_words,
            "avg_sentence_length": self.avg_sentence_length,
            "max_sentence_length": self.max_sentence_length,
            "sentence_length_variance": self.sentence_length_variance,
            "avg_word_length": self.avg_word_length,
            "long_word_ratio": self.long_word_ratio,
            "type_token_ratio": self.type_token_ratio,
            "hapax_ratio": self.hapax_ratio,
            "diacritic_ratio": self.diacritic_ratio,
            "complexity_marker_count": self.complexity_marker_count,
            "connector_count": self.connector_count,
            "detail": self.detail,
        }

    def to_json(self, indent: int = 2, ensure_ascii: bool = False) -> str:
        """Return the result as a ready-to-write JSON string."""
        import json

        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=ensure_ascii)


# ── Analyzer ──────────────────────────────────────────────────────────────────


class ArabicReadabilityAnalyzer:
    """Compute multi-metric readability scores for Arabic text.

    The composite score is a weighted average of five component scores,
    each normalised to [0, 100]:

    +-----------------------+--------+--------------------------------------------+
    | Component             | Weight | Rationale                                  |
    +=======================+========+============================================+
    | Sentence length       |   30%  | Shorter sentences → easier to read         |
    +-----------------------+--------+--------------------------------------------+
    | Word length           |   20%  | Shorter words → easier to parse            |
    +-----------------------+--------+--------------------------------------------+
    | Vocabulary richness   |   20%  | Lower TTR → more repetitive → easier       |
    +-----------------------+--------+--------------------------------------------+
    | Complexity markers    |   20%  | Fewer embedded clauses → clearer structure |
    +-----------------------+--------+--------------------------------------------+
    | Diacritic density     |   10%  | Voweled text → easier to read aloud        |
    +-----------------------+--------+--------------------------------------------+

    Parameters
    ----------
    max_easy_sentence:
        Sentences at or below this length (in words) receive the maximum
        sentence-length score (default 10).
    max_easy_word:
        Words at or below this length (in characters) receive the maximum
        word-length score (default 5).

    Example
    -------
    >>> analyzer = ArabicReadabilityAnalyzer()
    >>> result = analyzer.analyze("الكتابُ الكتابُ الكتابُ الكتابُ الكتابُ الكتابُ")
    >>> result.readability_label
    'very_easy'
    """

    def __init__(
        self,
        max_easy_sentence: int = 10,
        max_easy_word: int = 5,
    ) -> None:
        self.max_easy_sentence = max_easy_sentence
        self.max_easy_word = max_easy_word

    # ── Public ────────────────────────────────────────────────────────────

    def analyze(self, text: str) -> ReadabilityResult:
        """Compute readability metrics for *text*.

        Parameters
        ----------
        text:
            Arabic (or mixed) input string.
        """
        if not text or not text.strip():
            return self._empty(text)

        sentences = [s.strip() for s in _SENTENCE_SPLIT.split(text) if s.strip()]
        sentence_count = max(len(sentences), 1)

        all_words: List[str] = []
        for sent in sentences:
            all_words.extend(w for w in _ARABIC_WORD.findall(sent))

        word_count = len(all_words)
        if word_count == 0:
            return self._empty(text)

        sent_lengths = [len(_ARABIC_WORD.findall(s)) for s in sentences]
        avg_sent_len = sum(sent_lengths) / sentence_count
        max_sent_len = max(sent_lengths) if sent_lengths else 0

        # Variance of sentence lengths
        mean = avg_sent_len
        variance = sum((length - mean) ** 2 for length in sent_lengths) / sentence_count if sentence_count > 1 else 0.0

        # Word metrics
        word_lengths = [len(w) for w in all_words]
        avg_word_len = sum(word_lengths) / word_count
        long_word_ratio = sum(1 for length in word_lengths if length > self.max_easy_word) / word_count

        freq: Counter = Counter(all_words)
        unique = len(freq)
        ttr = unique / word_count
        hapax = sum(1 for c in freq.values() if c == 1) / unique if unique else 0.0

        # Diacritic ratio
        total_arabic_chars = sum(1 for c in text if "\u0621" <= c <= "\u064a" or "\u0671" <= c <= "\u06d3")
        diacritic_chars = len(_DIACRITICS.findall(text))
        diacritic_ratio = diacritic_chars / total_arabic_chars if total_arabic_chars else 0.0

        # Complexity markers
        lower_words = set(w for w in all_words)
        complexity_count = sum(1 for m in _COMPLEXITY_MARKERS if m in lower_words)
        connector_count = sum(1 for c in _CONNECTORS if c in text)

        # Component scores (0–100, higher = easier)
        sent_score = max(0.0, 100.0 - max(0.0, avg_sent_len - self.max_easy_sentence) * 5.0)
        word_score = max(0.0, 100.0 - max(0.0, avg_word_len - self.max_easy_word) * 10.0)
        vocab_score = max(0.0, 100.0 - ttr * 100.0)  # lower TTR → easier
        complexity_score = max(0.0, 100.0 - (complexity_count / sentence_count) * 50.0)
        diacritic_score = diacritic_ratio * 100.0  # more diacritics → easier to read

        composite = (
            sent_score * 0.30
            + word_score * 0.20
            + vocab_score * 0.20
            + complexity_score * 0.20
            + diacritic_score * 0.10
        )
        composite = round(max(0.0, min(100.0, composite)), 2)
        label = self._label(composite)

        return ReadabilityResult(
            text_preview=text[:80],
            score=composite,
            readability_label=label,
            sentence_count=sentence_count,
            word_count=word_count,
            unique_words=unique,
            avg_sentence_length=round(avg_sent_len, 2),
            max_sentence_length=max_sent_len,
            sentence_length_variance=round(variance, 2),
            avg_word_length=round(avg_word_len, 2),
            long_word_ratio=round(long_word_ratio, 4),
            type_token_ratio=round(ttr, 4),
            hapax_ratio=round(hapax, 4),
            diacritic_ratio=round(diacritic_ratio, 4),
            complexity_marker_count=complexity_count,
            connector_count=connector_count,
            detail={
                "sentence_length_score": round(sent_score, 2),
                "word_length_score": round(word_score, 2),
                "vocabulary_score": round(vocab_score, 2),
                "complexity_score": round(complexity_score, 2),
                "diacritic_score": round(diacritic_score, 2),
            },
        )

    def analyze_batch(self, texts: List[str]) -> List[ReadabilityResult]:
        """Analyze multiple texts and return results in input order.

        Parameters
        ----------
        texts:
            List of Arabic strings.
        """
        return [self.analyze(t) for t in texts]

    def corpus_summary(
        self,
        texts: List[str],
    ) -> Dict[str, Any]:
        """Compute corpus-level readability statistics across *texts*.

        Aggregates the per-text :class:`ReadabilityResult` scores into a
        single summary dictionary containing the mean and standard
        deviation of the composite score, the distribution of labels,
        and the easiest/hardest texts by index.

        Parameters
        ----------
        texts:
            List of Arabic strings to summarise.

        Returns
        -------
        dict
            Keys: ``text_count``, ``mean_score``, ``score_std``,
            ``label_distribution`` (mapping label → count),
            ``easiest_index``, ``hardest_index``,
            ``mean_sentence_length``, ``mean_type_token_ratio``.

        Example
        -------
        >>> analyzer = ArabicReadabilityAnalyzer()
        >>> summary = analyzer.corpus_summary(["الكتاب جيد.", "مدرسة"])
        >>> summary["text_count"]
        2
        """
        if not texts:
            return {
                "text_count": 0,
                "mean_score": 0.0,
                "score_std": 0.0,
                "label_distribution": {},
                "easiest_index": None,
                "hardest_index": None,
                "mean_sentence_length": 0.0,
                "mean_type_token_ratio": 0.0,
            }

        results = self.analyze_batch(texts)
        scores = [r.score for r in results]
        mean = sum(scores) / len(scores)
        variance = sum((score - mean) ** 2 for score in scores) / len(scores) if len(scores) > 1 else 0.0
        std = variance**0.5

        distribution: Dict[str, int] = {}
        for result in results:
            distribution[result.readability_label] = distribution.get(result.readability_label, 0) + 1

        max_idx = max(range(len(scores)), key=lambda i: scores[i])
        min_idx = min(range(len(scores)), key=lambda i: scores[i])

        avg_sentence = sum(r.avg_sentence_length for r in results) / len(results)
        avg_ttr = sum(r.type_token_ratio for r in results) / len(results)

        return {
            "text_count": len(results),
            "mean_score": round(mean, 2),
            "score_std": round(std, 2),
            "label_distribution": distribution,
            "easiest_index": max_idx,
            "hardest_index": min_idx,
            "mean_sentence_length": round(avg_sentence, 2),
            "mean_type_token_ratio": round(avg_ttr, 4),
        }

    def compare(self, texts: List[str], sort_by: str = "score") -> List[Tuple[str, ReadabilityResult]]:
        """Rank *texts* by readability.

        Parameters
        ----------
        texts:
            Texts to rank.
        sort_by:
            ``"score"`` (easiest first), ``"score_desc"`` (hardest first).

        Returns
        -------
        List of ``(text, ReadabilityResult)`` sorted by the chosen criterion.
        """
        results = [(t, self.analyze(t)) for t in texts]
        reverse = sort_by == "score_desc"
        results.sort(key=lambda x: x[1].score, reverse=reverse)
        return results

    # ── Private ───────────────────────────────────────────────────────────

    @staticmethod
    def _label(score: float) -> str:
        if score >= 80:
            return "very_easy"
        if score >= 60:
            return "easy"
        if score >= 40:
            return "moderate"
        if score >= 20:
            return "complex"
        return "very_complex"

    def _empty(self, text: str) -> ReadabilityResult:
        return ReadabilityResult(
            text_preview=text[:80],
            score=0.0,
            readability_label="unknown",
            sentence_count=0,
            word_count=0,
            unique_words=0,
            avg_sentence_length=0.0,
            max_sentence_length=0,
            sentence_length_variance=0.0,
            avg_word_length=0.0,
            long_word_ratio=0.0,
            type_token_ratio=0.0,
            hapax_ratio=0.0,
            diacritic_ratio=0.0,
            complexity_marker_count=0,
            connector_count=0,
        )


def analyze_readability(text: str) -> ReadabilityResult:
    """One-shot readability scoring — module-level wrapper over :class:`ArabicReadabilityAnalyzer`.

    Example
    -------
    >>> result = analyze_readability("ذهب الطالب إلى المدرسة ورجع إلى البيت قبل الظهر.")
    >>> result.score, result.readability_label
    (72.22, 'easy')
    """
    return ArabicReadabilityAnalyzer().analyze(text)


# ── Corpus-wide readability (since 1.57.0) ───────────────────────────────────

# The canonical label order — the shape of ``label_counts`` never depends
# on the input; it always carries all five buckets in this order.
READABILITY_LABELS: Tuple[str, ...] = ("very_easy", "easy", "moderate", "complex", "very_complex")


@dataclass
class ReadabilityDoc:
    """Per-document readability verdict inside a :class:`ReadabilityCorpusReport`.

    Field-identical to :meth:`ReadabilityResult.to_dict` (zero drift with
    :func:`analyze_readability`) plus the document position.  The echoed
    ``text_preview`` is deliberately not carried — the report is
    position-addressed, not text-addressed.
    """

    index: int  # position of the document in the input
    score: float
    readability_label: str
    sentence_count: int
    word_count: int
    unique_words: int
    avg_sentence_length: float
    max_sentence_length: int
    sentence_length_variance: float
    avg_word_length: float
    long_word_ratio: float
    type_token_ratio: float
    hapax_ratio: float
    diacritic_ratio: float
    complexity_marker_count: int
    connector_count: int
    detail: Dict[str, float] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "score": self.score,
            "readability_label": self.readability_label,
            "sentence_count": self.sentence_count,
            "word_count": self.word_count,
            "unique_words": self.unique_words,
            "avg_sentence_length": self.avg_sentence_length,
            "max_sentence_length": self.max_sentence_length,
            "sentence_length_variance": self.sentence_length_variance,
            "avg_word_length": self.avg_word_length,
            "long_word_ratio": self.long_word_ratio,
            "type_token_ratio": self.type_token_ratio,
            "hapax_ratio": self.hapax_ratio,
            "diacritic_ratio": self.diacritic_ratio,
            "complexity_marker_count": self.complexity_marker_count,
            "connector_count": self.connector_count,
            "detail": dict(self.detail),
        }


@dataclass
class ReadabilityCorpusReport:
    """Corpus-wide readability report (since 1.57.0).

    Attributes
    ----------
    texts_count:
        Number of documents in the input.
    documents:
        One :class:`ReadabilityDoc` per input document, in input order
        (field-identical to ``analyze_readability(t)`` apart from the
        echoed ``text_preview``).
    label_counts:
        Corpus-wide per-label document totals in the canonical label
        order (``very_easy``, ``easy``, ``moderate``, ``complex``,
        ``very_complex``); the shape never depends on the input and the
        five entries always sum to ``evidenced``.  Documents without
        readability evidence (empty or wordless, label ``unknown``) are
        *not* buckets here — the ``unevidenced`` count covers them.
    mean_score:
        Corpus-wide mean composite score over **all** documents;
        documents without readability evidence contribute 0.0.
    score_std:
        Population standard deviation of the scores over all documents.
    mean_sentence_length:
        Mean ``avg_sentence_length`` over the documents with evidence.
    mean_type_token_ratio:
        Mean ``type_token_ratio`` over the documents with evidence.
    dominant_label:
        The label carried by the most documents (``None`` for an empty
        corpus or a corpus with no readability evidence); ties resolve
        to the earlier canonical label.
    dominant_count:
        How many documents carry the dominant label.
    easiest:
        Index of the document with the **highest** score among documents
        with readability evidence (``None`` when no document carries
        evidence); ties resolve to the earlier index.
    hardest:
        Index of the document with the **lowest** score among documents
        with readability evidence (``None`` when no document carries
        evidence); ties resolve to the earlier index.
    evidenced:
        Documents with readability evidence (at least one Arabic word).
    unevidenced:
        Documents without readability evidence — empty or wordless
        (label ``unknown``, score 0.0), reported as *without readability
        evidence*, never a confident verdict.
    recommendations:
        Deterministic, actionable next steps.
    """

    texts_count: int
    documents: List[ReadabilityDoc] = field(default_factory=list)
    label_counts: Dict[str, int] = field(default_factory=dict)
    mean_score: float = 0.0
    score_std: float = 0.0
    mean_sentence_length: float = 0.0
    mean_type_token_ratio: float = 0.0
    dominant_label: Optional[str] = None
    dominant_count: int = 0
    easiest: Optional[int] = None
    hardest: Optional[int] = None
    evidenced: int = 0
    unevidenced: int = 0
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "texts_count": self.texts_count,
            "documents": [d.to_dict() for d in self.documents],
            "label_counts": dict(self.label_counts),
            "mean_score": self.mean_score,
            "score_std": self.score_std,
            "mean_sentence_length": self.mean_sentence_length,
            "mean_type_token_ratio": self.mean_type_token_ratio,
            "dominant_label": self.dominant_label,
            "dominant_count": self.dominant_count,
            "easiest": self.easiest,
            "hardest": self.hardest,
            "evidenced": self.evidenced,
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
            f'Readability: {self.texts_count} text(s) — dominant label "{self.dominant_label}" '
            f"({self.dominant_count} doc(s)); mean score {self.mean_score:.2f}; "
            f"{self.evidenced} with readability evidence + {self.unevidenced} without."
        )


class ReadabilityCorpusAnalyzer:
    """Corpus-wide readability over :class:`ArabicReadabilityAnalyzer` (since 1.57.0).

    Runs the exact default :class:`ArabicReadabilityAnalyzer` engine over
    every document (zero drift with :func:`analyze_readability`), then
    aggregates the per-document verdicts into a corpus report: the
    corpus-wide per-label totals in canonical label order, the mean
    score with its spread, the dominant difficulty label (ties resolve
    to the earlier canonical label), the easiest / hardest triage entry
    points with the earlier-index tie rule, and the honest evidenced /
    unevidenced split — an empty or wordless document (label
    ``unknown``) is reported as *without readability evidence*, never a
    confident verdict.  Fully deterministic: the same corpus produces
    byte-identical JSON in every process.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.
    """

    def analyze(self, texts: Iterable[str]) -> ReadabilityCorpusReport:
        if isinstance(texts, str):
            raise InvalidTextError(
                "ReadabilityCorpusAnalyzer.analyze() expects an iterable of str documents, got a single str"
            )
        corpus = list(texts)
        for i, text in enumerate(corpus):
            if not isinstance(text, str):
                raise InvalidTextError(f"document at index {i} is {type(text).__name__}, expected str")

        results = ArabicReadabilityAnalyzer().analyze_batch(corpus)

        documents = [
            ReadabilityDoc(
                index=i,
                score=r.score,
                readability_label=r.readability_label,
                sentence_count=r.sentence_count,
                word_count=r.word_count,
                unique_words=r.unique_words,
                avg_sentence_length=r.avg_sentence_length,
                max_sentence_length=r.max_sentence_length,
                sentence_length_variance=r.sentence_length_variance,
                avg_word_length=r.avg_word_length,
                long_word_ratio=r.long_word_ratio,
                type_token_ratio=r.type_token_ratio,
                hapax_ratio=r.hapax_ratio,
                diacritic_ratio=r.diacritic_ratio,
                complexity_marker_count=r.complexity_marker_count,
                connector_count=r.connector_count,
                detail=dict(r.detail),
            )
            for i, r in enumerate(results)
        ]

        label_counts: Dict[str, int] = {label: 0 for label in READABILITY_LABELS}
        for doc in documents:
            if doc.readability_label in label_counts:
                label_counts[doc.readability_label] += 1

        scores = [doc.score for doc in documents]
        mean_score = sum(scores) / len(scores) if scores else 0.0
        variance = sum((score - mean_score) ** 2 for score in scores) / len(scores) if len(scores) > 1 else 0.0
        score_std = variance**0.5

        evidential_indices = [d.index for d in documents if d.word_count > 0]
        evidenced = len(evidential_indices)
        unevidenced = len(documents) - evidenced

        if evidential_indices:
            mean_sentence_length = sum(documents[i].avg_sentence_length for i in evidential_indices) / evidenced
            mean_type_token_ratio = sum(documents[i].type_token_ratio for i in evidential_indices) / evidenced
        else:
            mean_sentence_length = 0.0
            mean_type_token_ratio = 0.0

        dominant_label: Optional[str] = None
        dominant_count = 0
        for label, count in label_counts.items():  # canonical label order
            if count > dominant_count:
                dominant_label, dominant_count = label, count

        easiest: Optional[int] = None
        hardest: Optional[int] = None
        if evidential_indices:
            best_score = -1.0
            worst_score = 101.0
            for idx in evidential_indices:  # input order → earlier index wins ties
                score = documents[idx].score
                if score > best_score:
                    best_score, easiest = score, idx
                if score < worst_score:
                    worst_score, hardest = score, idx

        recommendations: List[str] = []
        active_labels = [label for label, count in label_counts.items() if count > 0]
        if corpus and evidenced == 0:
            recommendations.append(
                "No readability evidence in any document — the texts may be empty or wordless; "
                "verify with analyze_readability() on individual documents."
            )
        elif unevidenced > 0:
            recommendations.append(
                f"{unevidenced} document(s) carry no readability evidence — review them "
                "individually with analyze_readability()."
            )
        if evidenced > 0 and len(documents) > 1 and len(active_labels) == 1:
            recommendations.append(
                f'The corpus reads uniformly "{active_labels[0]}" — route it as a '
                "uniform-difficulty collection or inspect the wording with search()."
            )
        if evidenced > 0 and len(documents) > 1 and len(active_labels) > 1:
            recommendations.append(
                "Mixed-difficulty corpus — route documents by their label_counts, "
                "group same-difficulty documents with cluster(), or rank sentences with search()."
            )
        if dominant_label in ("complex", "very_complex") and evidenced > 0 and len(documents) > 1:
            recommendations.append(
                f"The corpus leans {dominant_label} — simplify the hardest documents first "
                f"(start at index {hardest}) or condense them with summarize()."
            )
        if dominant_label in ("very_easy", "easy") and evidenced > 0 and len(documents) > 1:
            recommendations.append(
                f"The corpus leans {dominant_label} — ready for a broad audience; keep an "
                f"eye on the hardest document (index {hardest})."
            )

        return ReadabilityCorpusReport(
            texts_count=len(corpus),
            documents=documents,
            label_counts=label_counts,
            mean_score=round(mean_score, 4),
            score_std=round(score_std, 4),
            mean_sentence_length=round(mean_sentence_length, 4),
            mean_type_token_ratio=round(mean_type_token_ratio, 4),
            dominant_label=dominant_label,
            dominant_count=dominant_count,
            easiest=easiest,
            hardest=hardest,
            evidenced=evidenced,
            unevidenced=unevidenced,
            recommendations=recommendations,
        )


def analyze_corpus_readability(texts: Iterable[str]) -> ReadabilityCorpusReport:
    """One-call corpus readability — thin wrapper over :class:`ReadabilityCorpusAnalyzer`.

    Example
    -------
    >>> report = analyze_corpus_readability(["الكتاب جيد.", "مدرسة"])
    >>> report.texts_count
    2
    >>> report.unevidenced
    0
    """
    return ReadabilityCorpusAnalyzer().analyze(texts)
