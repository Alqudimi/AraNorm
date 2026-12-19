"""The one-call corpus toolkit (since 1.46.0).

Seven functions that answer "what does this *collection* of Arabic texts
look like — and how do two texts differ?" in a single call::

    from aranorm import corpus, overlap, corpus_compare, corpus_stopwords, diff, matrix

    stats = corpus(["الطالب في المدرسة", "الطالب في الصف", "المدرسة نظيفة"])
    stats.corpus_stop_word_ratio   # corpus-wide stop-word share
    stats.top_content_words        # [(word, count), ...]

    pair = diff("أنا سعيد", "أنا فرحان")
    pair.changed_count             # replaced-token count

    mx = matrix(["نص واحد", "نص واحد آخر", "مختلف تماما"])
    mx.closest[0].index_a          # best-matching pair

The surfaces reuse the exact engines the ``analysis`` subpackage has
always exposed (:class:`~aranorm.analysis.corpus_analyzer.CorpusAnalyzer`,
:class:`~aranorm.analysis.corpus_analyzer.CorpusStopWordsBuilder`,
:class:`~aranorm.analysis.text_diff_report.TextDiffReport` and
:class:`~aranorm.analysis.similarity_matrix.TextSimilarityMatrix`) —
one implementation, every entry point, no drift.

Everything is **fully deterministic**: no models, no network, no
randomness.  Corpus statistics, overlap graphs, stop-word mining, token
diffs and pairwise similarity matrices are pure functions of the input
collection.

Corpus functions accept any iterable of ``str`` documents (empty and
whitespace-only documents are skipped by the engine, so a mixed list is
valid input).  Non-``str`` members raise
:class:`~aranorm.exceptions.InvalidTextError`.  ``corpus([])`` returns an
empty ``CorpusAnalysisResult`` (document count 0) — "nothing to analyze"
is a valid verdict, not an error.

Before 1.46.0 the underlying ``overlap_analysis`` engine decoded the
most/least-similar pair from the flat similarity index with a *fixed*
row-width division, which mis-decoded every pair beyond the first row
(with three documents the least-similar pair could be reported as
``(1, 1)`` — a document compared with itself).  The pair list is now
tracked explicitly, so ``most_similar_pair``/``least_similar_pair`` always
match the ``"i,j"`` keys of the returned ``overlap_matrix``.  The result
dataclasses gained ``to_dict()``/``to_json()`` serialization with sorted
set fields for cross-process determinism.

Typical cost: linear in corpus size for the statistics path, quadratic in
document count for the pairwise paths (overlap and matrix) — fine for the
tens-to-hundreds-of-documents collections those functions target.

Examples
--------
>>> from aranorm import corpus, diff, overlap, matrix
>>> docs = ["الطالب في المدرسة يكتب الدرس", "الطالب في الصف يقرأ الكتاب", "المهندس يصمم الجسر الحديدي"]
>>> stats = corpus(docs)
>>> stats.document_count
3
>>> pair = diff("أنا سعيد بالنتيجة", "أنا فرحان بالنتيجة")
>>> pair.is_identical
False
"""

from __future__ import annotations

from typing import Dict, Iterable, List

from aranorm.analysis.corpus_analyzer import (
    CorpusAnalysisResult,
    CorpusAnalyzer,
    CorpusStopWordsBuilder,
    CorpusStopWordsResult,
    DocumentDistinctiveness,
    DocumentStats,
    OverlapAnalysisResult,
)
from aranorm.analysis.similarity_matrix import (
    ClosestPair,
    SimilarityMatrixResult,
    TextSimilarityMatrix,
)
from aranorm.analysis.text_diff_report import DiffToken, TextDiffReport, TextDiffResult
from aranorm.core.pipeline import NormalizationResult
from aranorm.exceptions import InvalidTextError

__all__ = [
    "ClosestPair",
    "CorpusAnalysisResult",
    "CorpusStopWordsResult",
    "DiffToken",
    "DocumentDistinctiveness",
    "DocumentStats",
    "OverlapAnalysisResult",
    "SimilarityMatrixResult",
    "TextDiffResult",
    "corpus",
    "corpus_compare",
    "corpus_stopwords",
    "diff",
    "diff_from_normalization",
    "matrix",
    "overlap",
]


def _as_document_list(texts: Iterable[str], function_name: str) -> List[str]:
    """Validate and materialize *texts* into a list of ``str`` documents."""
    if isinstance(texts, str):
        raise InvalidTextError(function_name + "() expects an iterable of str documents, got a single str")
    items = list(texts)
    for item in items:
        if not isinstance(item, str):
            raise InvalidTextError(function_name + "() expects str documents, got " + type(item).__name__)
    return items


def _validate_str(value: object, function_name: str, argument_name: str) -> str:
    """Reject non-``str`` scalars with the library-wide exception."""
    if not isinstance(value, str):
        raise InvalidTextError(function_name + "() expects a str " + argument_name + ", got " + type(value).__name__)
    return value


def corpus(texts: Iterable[str], top_n: int = 20) -> CorpusAnalysisResult:
    """Aggregate stop-word and content-word statistics across a corpus — one call.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        Empty and whitespace-only documents are skipped by the engine.
    top_n:
        Number of top stop/content words kept in the result (default 20).

    Returns
    -------
    CorpusAnalysisResult
        Corpus-wide totals, frequency tables, per-document breakdowns and
        diversity metrics; carries ``to_dict()`` / ``to_json()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import corpus
    >>> stats = corpus(["أنا سعيد اليوم جدا", "هو يعمل بجد كل يوم"])
    >>> stats.document_count
    2
    >>> stats.lexical_diversity > 0
    True
    """
    return CorpusAnalyzer(top_n=top_n).analyze(_as_document_list(texts, "corpus"))


def overlap(texts: Iterable[str]) -> OverlapAnalysisResult:
    """Pairwise lexical overlap and per-document distinctiveness — one call.

    Documents are compared by the Jaccard similarity of their content
    vocabulary (after stop-word removal).  The result carries the
    upper-triangular ``overlap_matrix`` keyed ``"i,j"``, the most/least
    similar pairs, the average similarity and a per-document
    distinctiveness score.

    Since 1.46.0 the reported most/least pairs are guaranteed to match the
    ``overlap_matrix`` keys (see the module docstring for the pre-1.46.0
    mis-decoding that could report a document paired with itself).

    Parameters
    ----------
    texts:
        Iterable of ``str`` documents (at least two non-empty ones for
        pairwise results; fewer yield empty pair fields).

    Returns
    -------
    OverlapAnalysisResult
        With ``to_dict()`` / ``to_json()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import overlap
    >>> res = overlap(["الطالب في المدرسة يكتب", "الطالب في الصف يقرأ", "المهندس يصمم الجسر"])
    >>> res.document_count
    3
    >>> res.most_similar_pair[0] < res.most_similar_pair[1]
    True
    """
    return CorpusAnalyzer().overlap_analysis(_as_document_list(texts, "overlap"))


def corpus_compare(corpus_a: Iterable[str], corpus_b: Iterable[str], top_n: int = 20) -> Dict[str, object]:
    """Compare the stop-word profiles of two corpora — one call.

    Returns the engine contract unchanged: a dict with the
    ``CorpusAnalysisResult`` for each corpus under ``"corpus_a"`` /
    ``"corpus_b"``, plus ``"shared_stop_words"``, ``"unique_to_a"``,
    ``"unique_to_b"`` and the ``"jaccard_similarity"`` of the two stop-word
    vocabularies.

    Parameters
    ----------
    corpus_a, corpus_b:
        Iterables of ``str`` documents.
    top_n:
        Top-words cap forwarded to both analyses (default 20).

    Raises
    ------
    InvalidTextError
        If either corpus is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import corpus_compare
    >>> report = corpus_compare(["أنا سعيد اليوم", "أنا سعيد جدا"], ["هو يعمل بجد", "هو يعمل دائما"])
    >>> report["jaccard_similarity"] >= 0.0
    True
    """
    return CorpusAnalyzer(top_n=top_n).compare(
        _as_document_list(corpus_a, "corpus_compare"),
        _as_document_list(corpus_b, "corpus_compare"),
    )


def corpus_stopwords(
    texts: Iterable[str],
    min_doc_frequency: int = 2,
    max_doc_frequency_ratio: float = 0.85,
    min_word_length: int = 2,
    top_n: int = 100,
    exclude_known_stop_words: bool = False,
) -> CorpusStopWordsResult:
    """Derive a domain-specific stop-word list from a corpus — one call.

    Words are ranked by document frequency normalised by inverse content
    value (see :class:`~aranorm.analysis.corpus_analyzer.CorpusStopWordsBuilder`
    for the scoring details).  The extracted set is the top-*top_n* ranked
    candidates.

    Parameters
    ----------
    texts:
        Iterable of ``str`` documents.
    min_doc_frequency:
        Minimum number of documents a word must appear in (default 2).
    max_doc_frequency_ratio:
        Maximum fraction of documents a word may appear in (default 0.85).
    min_word_length:
        Discard shorter strings (default 2).
    top_n:
        Cap on the extracted list (default 100).
    exclude_known_stop_words:
        Filter out words already in the AraNorm universal list (default
        *False*).

    Returns
    -------
    CorpusStopWordsResult
        With ``to_dict()`` / ``to_json()`` (sorted, deterministic).

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import corpus_stopwords
    >>> texts = ["الطالب في المدرسة", "الطالب في الصف", "المدرسة نظيفة"]
    >>> res = corpus_stopwords(texts, min_doc_frequency=2)
    >>> sorted(res.extracted_stop_words)
    ['الطالب', 'المدرسة', 'في']
    """
    return CorpusStopWordsBuilder(
        min_doc_frequency=min_doc_frequency,
        max_doc_frequency_ratio=max_doc_frequency_ratio,
        min_word_length=min_word_length,
        top_n=top_n,
        exclude_known_stop_words=exclude_known_stop_words,
    ).build(_as_document_list(texts, "corpus_stopwords"))


def diff(source: str, target: str) -> TextDiffResult:
    """Token-level diff between two Arabic texts — one call.

    Describes the sequence of edits that transforms *source* into *target*
    at whitespace-token level: equal/insert/delete/replace operations, the
    ``SequenceMatcher`` similarity ratio and inserted/deleted/replaced/
    unchanged token counts.  Ideal for explaining what a normalization
    pipeline actually changed (``diff(text, normalize(text))``).

    Parameters
    ----------
    source:
        Original text.
    target:
        Text to compare against (typically the normalized version).

    Returns
    -------
    TextDiffResult
        With ``is_identical``, ``to_dict()`` / ``to_json()``.

    Raises
    ------
    InvalidTextError
        If *source* or *target* is not a ``str``.

    Example
    -------
    >>> from aranorm import diff
    >>> pair = diff("أنا سعيد", "أنا فرحان")
    >>> (pair.is_identical, pair.changed_count, pair.similarity_ratio)
    (False, 1, 0.5)
    """
    return TextDiffReport().diff(
        _validate_str(source, "diff", "source"),
        _validate_str(target, "diff", "target"),
    )


def diff_from_normalization(source: str, result: NormalizationResult) -> TextDiffResult:
    """Token-level diff between a text and a normalization result — one call.

    Convenience wrapper that extracts ``normalized_text`` from *result*
    and delegates to :func:`diff`.

    Parameters
    ----------
    source:
        The original input text.
    result:
        :class:`~aranorm.core.pipeline.NormalizationResult` produced by a
        pipeline stage.

    Raises
    ------
    InvalidTextError
        If *source* is not a ``str``.

    Example
    -------
    >>> from aranorm import ArabicNormalizationPipeline, PipelineConfig, diff_from_normalization
    >>> pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="standard"))
    >>> normalized = pipeline.normalize("مُحَمَّد")
    >>> pair = diff_from_normalization("مُحَمَّد", normalized)
    >>> pair.source
    'مُحَمَّد'
    """
    if not isinstance(result, NormalizationResult):
        raise InvalidTextError("diff_from_normalization() expects a NormalizationResult, got " + type(result).__name__)
    return diff(source, result.normalized_text)


def matrix(texts: Iterable[str], score_key: str = "overall_similarity") -> SimilarityMatrixResult:
    """Full pairwise similarity matrix across a text collection — one call.

    Composes the token-based metrics of
    :class:`~aranorm.analysis.text_comparator.TextComparator`, so every
    pair inherits stop-word filtering and the composite
    ``overall_similarity`` verdict.  The result exposes the symmetric
    ``matrix``, all ranked ``closest`` pairs and ``duplicate_pairs``
    (score exactly 1.0).

    Parameters
    ----------
    texts:
        Iterable of ``str`` texts (the pairwise paths are quadratic in the
        collection size).
    score_key:
        Which comparator score fills the matrix — one of
        ``"jaccard_similarity"``, ``"cosine_similarity"``,
        ``"content_jaccard"``, ``"content_cosine"``,
        ``"overall_similarity"`` (default).

    Returns
    -------
    SimilarityMatrixResult
        With ``find_closest_pairs(threshold, top_n)``, ``to_dict()`` /
        ``to_json()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.
    ValueError
        If *score_key* is not a valid key (the engine's own contract).

    Example
    -------
    >>> from aranorm import matrix
    >>> mx = matrix(["نص واحد", "نص واحد آخر", "مختلف تماما"])
    >>> (mx.text_count, mx.pair_count)
    (3, 3)
    >>> mx.matrix[0][1] == mx.matrix[1][0]
    True
    """
    return TextSimilarityMatrix(score_key=score_key).analyze(_as_document_list(texts, "matrix"))
