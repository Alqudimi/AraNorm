"""The one-call discourse surface (since 1.40.0).

Four functions that answer, in a single call, the four classical questions
about what holds Arabic prose *together beyond the sentence*::

    from aranorm import anaphora, coherence, rquestions, quotation

    refs = anaphora(text)
    refs.label                # "tightly-cohesive" / "moderate" / "loose"
    refs.attached_pronouns    # AnaphoraMention records (كتابُـه...)
    refs.demonstratives       # هذا، هذه، تلك ...
    refs.relative_references  # الذي، التي ...
    refs.cohesion_score       # 0.0-1.0 composite cohesion index

    verdict = coherence(text)
    verdict.label             # "strong" / "moderate" / "weak" / "fragmented"
    verdict.score             # weighted 0.0-1.0 across four axes
    verdict.breakdown         # CoherenceBreakdown per axis (value/weight)
    verdict.connective_count  # discourse connectives actually present

    questions = rquestions(text)
    questions.label           # "interrogative-rich" / "moderate" / "plain"
    questions.questions       # RhetoricalQuestion records with offsets
    questions.inversion_questions   # أليس، ألم تروا، ألا ترى ...
    questions.direct_questions      # هل تدري؟ ...

    speech = quotation(text)
    speech.label              # "quoted" / "partially_quoted" / "plain"
    speech.spans              # QuotationSpan records with exact offsets
    speech.quotation_types    # {"standard_quotes": 1, "angle_quotes": 1}
    speech.partial_count      # unclosed quotation environments

The surfaces reuse the exact engines the ``anaphora``/``coherence``/
``rquestions``/``quotation`` CLI commands have always used — one
implementation, three entry points, no drift.

All four analyses are **rule-based and fully deterministic**: no models, no
network, no randomness. Every span reported by ``anaphora()``,
``rquestions()`` and ``quotation()`` carries exact character offsets that
address the source text (``text[span.start:span.end] == span.text`` holds
for every record).

1.40.0 recall fix in the rhetorical-question engine: the two-word
inversion heads ``ألم`` / ``ألا`` are confirmed by *any* following word
(``ألم تروا``، ``ألم نشرح``، ``ألا ترى``) instead of only the كان family,
so the most common classical rhetorical inversions are now detected.
``أما`` keeps the stricter verb confirmation because it doubles as the
emphasis particle (``أما أنت`` is not a question).

Validation contract: non-``str`` input raises
:class:`~aranorm.exceptions.InvalidTextError`. Empty or whitespace-only
text is valid: ``anaphora("")`` is ``loose``, ``coherence("")`` is
``fragmented`` with score 0.0, ``rquestions("")`` is ``plain`` and
``quotation("")`` is ``plain``. Typical cost: sub-millisecond for a
screenful of text.

Examples
--------
>>> from aranorm import anaphora, coherence, rquestions, quotation
>>> refs = anaphora("كتب الطالبُ مقالته وهو يجتهد في هذا المقال الذي يتناول العلم، وفيه ذكر العلمَ والعلماء")
>>> refs.label
'tightly-cohesive'
>>> refs.cohesion_score
0.65
>>> refs.attached_pronouns[0].text
'مقالته'
>>> verdict = coherence("ذهب الولد إلى السوق. السماء زرقاء اليوم. الكتاب على الطاولة.")
>>> verdict.label
'weak'
>>> verdict.connective_count
2
>>> rquestions("أليس العلم نوراً؟ ألم تروا أن العمل يرفع صاحبه؟ هذا واضح.").label
'interrogative-rich'
>>> rquestions("").label
'plain'
>>> speech = quotation('قال الرئيس: "العلم نور" ثم أضاف: «والعمل قيمة»')
>>> speech.label
'quoted'
>>> quotation("").label
'plain'
"""

from __future__ import annotations

from typing import Any, Dict

from aranorm.analysis.anaphora_analyzer import AnaphoraMention, AnaphoraResult
from aranorm.analysis.coherence_score import CoherenceBreakdown, CoherenceScore
from aranorm.analysis.quotation_analyzer import QuotationResult, QuotationSpan
from aranorm.analysis.rhetorical_question_analyzer import RhetoricalQuestion, RhetoricalQuestionsResult
from aranorm.exceptions import InvalidTextError

__all__ = [
    "AnaphoraMention",
    "AnaphoraResult",
    "CoherenceBreakdown",
    "CoherenceScore",
    "QuotationResult",
    "QuotationSpan",
    "RhetoricalQuestion",
    "RhetoricalQuestionsResult",
    "anaphora",
    "coherence",
    "quotation",
    "rquestions",
]


def anaphora(text: str) -> AnaphoraResult:
    """Map pronoun, demonstrative and relative references in one call.

    Parameters
    ----------
    text:
        The input Arabic text (one or more sentences).

    Returns
    -------
    AnaphoraResult
        Frozen record with ``label`` (``"tightly-cohesive"`` /
        ``"moderate"`` / ``"loose"``), offset-addressable mention lists
        ``attached_pronouns`` / ``independent_pronouns`` /
        ``demonstratives`` / ``relative_references`` (``AnaphoraMention``),
        ``lexical_rementions`` (content words re-mentioned across
        sentences), ``reference_density`` (mentions per 100 words),
        ``cohesion_score`` (0.0-1.0), ``word_count`` and
        ``sentence_count``. Carries ``to_dict()`` / ``to_json()`` matching
        the CLI JSON keys.

    Example
    -------
    >>> from aranorm import anaphora
    >>> refs = anaphora("كتب الطالبُ مقالته وهو يجتهد في هذا المقال الذي يتناول العلم، وفيه ذكر العلمَ والعلماء")
    >>> refs.label
    'tightly-cohesive'
    >>> refs.attached_pronouns[0].text
    'مقالته'
    >>> anaphora("").label
    'loose'
    """
    if not isinstance(text, str):
        raise InvalidTextError("anaphora() expects a str, got " + type(text).__name__)
    from aranorm.analysis.anaphora_analyzer import analyze_anaphora

    return analyze_anaphora(text)


def coherence(text: str) -> CoherenceScore:
    """Score cross-sentence coherence over four weighted axes in one call.

    Parameters
    ----------
    text:
        The input Arabic text.

    Returns
    -------
    CoherenceScore
        Frozen record with ``score`` (weighted 0.0-1.0), ``label``
        (``"strong"`` / ``"moderate"`` / ``"weak"`` / ``"fragmented"``),
        ``sentence_count``, ``content_word_count``, ``connective_count``,
        ``breakdown`` (``CoherenceBreakdown`` per axis:
        ``lexical_repeat``/``connectors``/``sentence_balance``/
        ``topic_consistency`` with values, weights and contributions) and
        ``axes`` (flat dict view). Carries ``to_dict()`` / ``to_json()``
        matching the CLI JSON keys.

    Example
    -------
    >>> from aranorm import coherence
    >>> verdict = coherence("ذهب الولد إلى السوق. السماء زرقاء اليوم. الكتاب على الطاولة.")
    >>> verdict.label
    'weak'
    >>> coherence("").label
    'fragmented'
    """
    if not isinstance(text, str):
        raise InvalidTextError("coherence() expects a str, got " + type(text).__name__)
    from aranorm.analysis.coherence_score import analyze_coherence

    return analyze_coherence(text)


def rquestions(text: str) -> RhetoricalQuestionsResult:
    """Detect rhetorical and direct questions in one call.

    Parameters
    ----------
    text:
        The input Arabic text.

    Returns
    -------
    RhetoricalQuestionsResult
        Frozen record with ``label`` (``"interrogative-rich"`` /
        ``"moderate"`` / ``"plain"``), offset-addressable ``questions``
        (``RhetoricalQuestion`` records with ``question_type``
        ``"inversion"`` / ``"direct"`` / ``"marker"``),
        ``inversion_questions``, ``direct_questions``,
        ``rhetorical_markers`` and ``question_density`` (questions per
        100 words). Since 1.40.0 the two-word inversion heads ``ألم`` /
        ``ألا`` are confirmed by any following word (ألم تروا، ألا ترى),
        not only the كان family. Carries ``to_dict()`` / ``to_json()``
        matching the CLI JSON keys.

    Example
    -------
    >>> from aranorm import rquestions
    >>> result = rquestions("أليس العلم نوراً؟ ألم تروا أن العمل يرفع صاحبه؟ هذا واضح.")
    >>> result.inversion_questions
    2
    >>> result.label
    'interrogative-rich'
    >>> rquestions("").label
    'plain'
    """
    if not isinstance(text, str):
        raise InvalidTextError("rquestions() expects a str, got " + type(text).__name__)
    from aranorm.analysis.rhetorical_question_analyzer import analyze_rquestions

    return analyze_rquestions(text)


def quotation(text: str) -> QuotationResult:
    """Locate quotation environments (direct speech, reports) in one call.

    Parameters
    ----------
    text:
        The input Arabic text.

    Returns
    -------
    QuotationResult
        Frozen record with ``label`` (``"quoted"`` / ``"partially_quoted"``
        / ``"plain"``), offset-addressable ``spans`` (``QuotationSpan``)
        covering the full quotation environments, ``quotation_types``
        (category -> count), ``quotation_ratio`` (quoted words / words),
        ``partial_count`` (unclosed environments) and ``word_count``.
        Carries ``to_dict()`` / ``to_json()`` matching the CLI JSON keys.

    Example
    -------
    >>> from aranorm import quotation
    >>> speech = quotation('قال الرئيس: "العلم نور" ثم أضاف: «والعمل قيمة»')
    >>> speech.label
    'quoted'
    >>> len(speech.spans)
    2
    >>> quotation("").label
    'plain'
    """
    if not isinstance(text, str):
        raise InvalidTextError("quotation() expects a str, got " + type(text).__name__)
    from aranorm.analysis.quotation_analyzer import analyze_quotations

    return analyze_quotations(text)


def _manifest() -> Dict[str, Any]:  # pragma: no cover - informational helper
    return {
        "functions": ["anaphora", "coherence", "rquestions", "quotation"],
        "anaphora_labels": ["tightly-cohesive", "moderate", "loose"],
        "coherence_labels": ["strong", "moderate", "weak", "fragmented"],
        "rquestions_labels": ["interrogative-rich", "moderate", "plain"],
        "quotation_labels": ["quoted", "partially_quoted", "plain"],
        "offset_addressable": True,
        "deterministic": True,
        "empty_input": "loose / fragmented / plain / plain",
    }
