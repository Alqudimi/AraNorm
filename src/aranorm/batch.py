"""The one-call batch (corpus-wide) analysis surface (since 1.48.0).

One function that answers, in a single call, the corpus-level questions a
pipeline asks about a **collection** of Arabic texts before it trusts them::
how large is the corpus, how healthy is its quality, which scripts and
dialect labels dominate it, how much vocabulary does it carry and what should
be fixed before the texts are published or fed to a downstream model::

    from aranorm import batch

    report = batch(texts)                # one call over the whole collection
    report.texts_count                   # 5
    report.avg_quality_score             # 85.22  (0-100 composite)
    report.quality_distribution.good     # 5      (texts in the 75-89 band)
    report.language_distribution         # {"arabic": 5}
    report.unique_words                  # 55
    report.recommendations               # actionable corpus advice

The surface reuses the exact engine the ``batch`` analysis has always run
through (:class:`~aranorm.analysis.batch_analysis.BatchAnalyzer`, which itself
composes :class:`~aranorm.analysis.corpus_analyzer.CorpusAnalyzer`,
:class:`~aranorm.analysis.quality_score.QualityScoreAnalyzer`,
:class:`~aranorm.analysis.spelling_report.SpellingAnalyzer` and
:class:`~aranorm.utils.language_detector.LanguageDetector`) — one
implementation, two entry points, no drift.

Per text the engine profiles language/script (``language_distribution`` is the
script-level classification: ``arabic`` / ``latin`` / ``mixed``), the raw
detector label (``dialect_distribution``: ``arabic`` / ``arabizi`` / ``latin``
/ ``mixed`` / ``numeric`` / ``unknown`` — the two distributions can differ,
e.g. an Arabizi text counts as ``latin`` at script level but ``arabizi`` at
detector level), the composite quality score (banded into ``excellent``
>= 90 / ``good`` >= 75 / ``fair`` >= 55 / ``poor`` < 55), the readability
component, and the spelling corrections whose frequencies are aggregated into
a corpus-wide ``top_issues`` list (most frequent first, ties broken
alphabetically — a stable, deterministic order).  ``recommendations`` derives
corpus-level advice from those aggregates (bulk normalization when over half
of the texts score fair/poor, spelling cleanup before publishing, readability
simplification when a third of the texts is hard to read).

Everything is **rule-based and fully deterministic**: no models, no network,
no randomness.  Emitted collections keep their text order (distributions) or
a canonical sort (``top_issues``), so the same corpus produces byte-identical
JSON in every process.

Validation contract: a single ``str`` is rejected (pass a one-element list)
and non-``str`` members raise :class:`~aranorm.exceptions.InvalidTextError`
— the same contract as ``corpus()``.  An empty list is valid and returns an
empty report (``texts_count == 0``, ``summary() == "Empty corpus."``) —
"no data" is a valid verdict, not an error.

Examples
--------
>>> from aranorm import batch
>>> texts = [
...     "العلم نور والجهل ظلام. في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة.",
...     "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته.",
...     "أعلنت الشركة عن نتائجها المالية الربعية أمام المستثمرين في الرياض أمس.",
...     "احتفلت المدينة بعيدها الوطني بحضور آلاف الزوار وفعاليات ثقافية متنوعة.",
...     "كتب الكاتب رواية جديدة تحكي قصة القرية قبل خمسين عاماً بأسلوب بسيط.",
... ]
>>> report = batch(texts)
>>> report.texts_count
5
>>> report.summary()
'Corpus: 5 text(s), 57 words, avg quality 85.2/100 (0 spelling issue(s)).'
>>> report.quality_distribution.to_dict()
{'excellent': 0, 'good': 5, 'fair': 0, 'poor': 0}
>>> report.language_distribution
{'arabic': 5}
>>> (report.total_tokens, report.total_chars, report.unique_words)
(57, 342, 55)
>>> round(report.corpus_lexical_diversity, 4)
0.9767
>>> batch(["enta tayeb w ana kaman tayez", "hello أهلا ومرحبا", texts[0]]).dialect_distribution
{'latin': 1, 'mixed': 1, 'arabic': 1}
>>> misspelled = batch([
...     "مسئول الاعلان عن الحدث الاهمية.",
...     "مسئول الاعلان عن الحدث.",
...     "الاعلان الاهمية عن الحدث.",
... ])
>>> misspelled.spelling_issues_total
6
>>> misspelled.top_issues[0]
{'correction': 'الاعلان->الإعلان', 'count': 3}
>>> batch([]).texts_count
0
>>> batch([]).summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable, List

from aranorm.analysis.batch_analysis import (
    BatchAnalysisReport,
    BatchAnalyzer,
    QualityDistribution,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "BatchAnalysisReport",
    "BatchAnalyzer",
    "QualityDistribution",
    "batch",
]


def _as_text_list(texts: Iterable[str]) -> List[str]:
    """Validate and materialize *texts* into a list of ``str`` documents."""
    if isinstance(texts, str):
        raise InvalidTextError("batch() expects an iterable of str documents, got a single str")
    items = list(texts)
    for item in items:
        if not isinstance(item, str):
            raise InvalidTextError("batch() expects str documents, got " + type(item).__name__)
    return items


def batch(texts: Iterable[str]) -> BatchAnalysisReport:
    """Analyze a whole collection of texts in one call — corpus-wide quality, language and spelling report.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        Empty and whitespace-only documents participate as their literal
        content; an empty *iterable* is valid and yields an empty report.

    Returns
    -------
    BatchAnalysisReport
        ``texts_count``, ``total_tokens``, ``total_chars``, the composite
        ``avg_quality_score`` (0-100) with its ``quality_distribution`` bands,
        script-level ``language_distribution`` and detector-level
        ``dialect_distribution``, ``avg_readability``, spelling aggregates
        (``spelling_issues_total``, ``top_issues``), the corpus vocabulary
        size (``unique_words``), ``corpus_lexical_diversity`` and actionable
        ``recommendations``.  Carries ``to_dict()`` / ``to_json()`` /
        ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import batch
    >>> report = batch(["نص عربي واضح ومفهوم.", "نص آخر مختلف تماماً."])
    >>> report.texts_count
    2
    >>> report.language_distribution
    {'arabic': 2}
    """
    return BatchAnalyzer().analyze(_as_text_list(texts))
