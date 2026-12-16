"""The one-call lexical-texture surface (since 1.39.0).

Four functions that answer, in a single call, the four classical questions
about the *texture of the vocabulary* in Arabic text::

    from aranorm import loans, roots, fillers, complexity

    result = loans(text)
    result.label             # "pure_arabic" / "loanwords" / "mixed"
    result.loanword_count    # Arabicised loans (التليفون، نورمال ...)
    result.latin_count       # Latin-script runs (code-switching, brands)
    result.foreign_density   # (loanwords + latin) / words
    result.spans             # LoanwordSpan records with exact offsets
    result.samples           # canonical dictionary forms found

    profile = roots(text)
    profile.label            # "root_rich" / "balanced" / "sparse"
    profile.diversity_index  # unique roots / words, float in [0, 1]
    profile.unique_roots     # distinct trilateral roots
    profile.hapax_ratio      # share of roots used exactly once
    profile.top_root         # {"root": ..., "frequency": ...} or None

    noise = fillers(text)
    noise.label              # "clean" / "repetitive" / "filler_heavy"
    noise.filler_spans       # FillerSpan records with exact offsets
    noise.repetition_spans   # RepetitionSpan records (word + offsets)
    noise.filler_density     # filler phrases per word
    noise.repetition_density # defective repetitions per word

    depth = complexity(text)
    depth.label              # "simple" / "moderate" / "complex"
    depth.avg_word_length    # mean letters per content word
    depth.fused_ratio        # share of six-letter-or-longer words
    depth.length_distribution# letter-count -> frequency map

The surfaces reuse the exact engines the ``loans``/``roots``/``fillers``/
``complexity`` CLI commands and the ``analyze`` one-shots have always used —
one implementation, three entry points, no drift.

All four analyses are **rule-based and fully deterministic**: no models, no
network, no randomness. ``loans()`` and ``fillers()`` report every hit with
exact character offsets that always address the source text
(``text[span.start:span.end] == span.text`` holds for every span — a
1.39.0 contract restored in the filler engine, which previously searched a
diacritic-stripped copy of the text and applied the stripped offsets to the
original, corrupting spans whenever a diacritic appeared earlier in the
input). ``loans()`` also benefits from a 1.39.0 recall fix in the prefix
stripper: the definite article ``ال`` (and a glued conjunction on top of
it, ``والـ``/``بالـ``) is now removed before dictionary lookup, so
``التليفون`` / ``التلفزيون`` / ``والراديو`` are detected.

Validation contract: non-``str`` input raises
:class:`~aranorm.exceptions.InvalidTextError`. Empty or whitespace-only
text is valid: ``loans("")`` is ``pure_arabic`` with zero density,
``roots("")`` is ``sparse``, ``fillers("")`` is ``clean`` and
``complexity("")`` is ``simple``. Typical cost: sub-millisecond for a
screenful of text.

Examples
--------
>>> from aranorm import loans, roots, fillers, complexity
>>> r = loans("اتصل بي على التليفون")
>>> r.loanword_count
1
>>> r.spans[0].text
'التليفون'
>>> profile = roots("العلم نور والجهل ظلام، والعلماء ورثة الأنبياء")
>>> profile.top_root["root"]
'علم'
>>> fillers("العلم نور والجهل ظلام بلا حشو ولا تكرار").label
'clean'
>>> complexity("استفادوا").label
'complex'
>>> loans("").label
'pure_arabic'
>>> roots("").label
'sparse'
>>> fillers("").label
'clean'
>>> complexity("").label
'simple'
"""

from __future__ import annotations

from typing import Any, Dict

from aranorm.analysis.complexity_analyzer import ComplexityResult
from aranorm.analysis.filler_analyzer import FillerResult, FillerSpan, RepetitionSpan
from aranorm.analysis.loanword_analyzer import LoanwordResult, LoanwordSpan
from aranorm.analysis.root_density_analyzer import RootDensityResult
from aranorm.exceptions import InvalidTextError

__all__ = [
    "ComplexityResult",
    "FillerResult",
    "FillerSpan",
    "LoanwordResult",
    "LoanwordSpan",
    "RepetitionSpan",
    "RootDensityResult",
    "complexity",
    "fillers",
    "loans",
    "roots",
]


def loans(text: str) -> LoanwordResult:
    """Detect Arabicised loanwords and Latin-script fragments in one call.

    Parameters
    ----------
    text:
        The input Arabic (or mixed Arabic/Latin) text.

    Returns
    -------
    LoanwordResult
        Frozen record with ``label`` (``"pure_arabic"`` / ``"loanwords"`` /
        ``"mixed"``), ``loanword_count`` / ``loanword_ratio`` for
        dictionary-matched Arabicised loans, ``latin_count`` /
        ``latin_ratio`` for Latin-script runs, ``foreign_density``,
        offset-addressable ``spans`` (``LoanwordSpan``), canonical
        ``samples`` and ``word_count``. Carries ``to_dict()`` /
        ``to_json()`` matching the CLI JSON keys.

    Example
    -------
    >>> from aranorm import loans
    >>> r = loans("اتصل بي على التليفون")
    >>> r.loanword_count
    1
    >>> loans("").label
    'pure_arabic'
    """
    if not isinstance(text, str):
        raise InvalidTextError("loans() expects a str, got " + type(text).__name__)
    from aranorm.analysis.loanword_analyzer import analyze_loanwords

    return analyze_loanwords(text)


def roots(text: str) -> RootDensityResult:
    """Profile the trilateral-root derivation texture in one call.

    Parameters
    ----------
    text:
        The input Arabic text.

    Returns
    -------
    RootDensityResult
        Frozen record with ``label`` (``"root_rich"`` / ``"balanced"`` /
        ``"sparse"``), ``root_count``, ``unique_roots``, ``hapax_ratio``,
        ``top_root`` (``{"root": ..., "frequency": ...}`` or ``None``) and
        ``diversity_index`` (float in ``[0, 1]``). Carries ``to_dict()`` /
        ``to_json()`` matching the CLI JSON keys.

    Example
    -------
    >>> from aranorm import roots
    >>> roots("العلم نور والجهل ظلام، والعلماء ورثة الأنبياء").label
    'root_rich'
    >>> roots("").label
    'sparse'
    """
    if not isinstance(text, str):
        raise InvalidTextError("roots() expects a str, got " + type(text).__name__)
    from aranorm.analysis.root_density_analyzer import analyze_root_density

    return analyze_root_density(text)


def fillers(text: str) -> FillerResult:
    """Detect filler phrases and defective repetitions in one call.

    Parameters
    ----------
    text:
        The input Arabic text.

    Returns
    -------
    FillerResult
        Frozen record with ``label`` (``"clean"`` / ``"repetitive"`` /
        ``"filler_heavy"``), offset-addressable ``filler_spans``
        (``FillerSpan``) and ``repetition_spans`` (``RepetitionSpan``),
        ``filler_count``, ``repetition_count``, ``filler_density``,
        ``repetition_density`` and ``word_count``. Carries ``to_dict()`` /
        ``to_json()`` matching the CLI JSON keys.

    Example
    -------
    >>> from aranorm import fillers
    >>> fillers("في الحقيقة هذا النص في الحقيقة ضعيف").label
    'filler_heavy'
    >>> fillers("").label
    'clean'
    """
    if not isinstance(text, str):
        raise InvalidTextError("fillers() expects a str, got " + type(text).__name__)
    from aranorm.analysis.filler_analyzer import analyze_fillers

    return analyze_fillers(text)


def complexity(text: str) -> ComplexityResult:
    """Profile the morphological complexity of the vocabulary in one call.

    Parameters
    ----------
    text:
        The input Arabic text.

    Returns
    -------
    ComplexityResult
        Frozen record with ``label`` (``"simple"`` / ``"moderate"`` /
        ``"complex"``), ``avg_word_length``, ``max_word_length``,
        ``fused_ratio`` (share of six-letter-or-longer content words),
        ``length_distribution`` (letter count -> frequency) and
        ``word_count``. Carries ``to_dict()`` / ``to_json()`` matching the
        CLI JSON keys.

    Example
    -------
    >>> from aranorm import complexity
    >>> complexity("استفادوا").label
    'complex'
    >>> complexity("").label
    'simple'
    """
    if not isinstance(text, str):
        raise InvalidTextError("complexity() expects a str, got " + type(text).__name__)
    from aranorm.analysis.complexity_analyzer import analyze_complexity

    return analyze_complexity(text)


def _manifest() -> Dict[str, Any]:  # pragma: no cover - informational helper
    return {
        "functions": ["loans", "roots", "fillers", "complexity"],
        "loans_labels": ["pure_arabic", "loanwords", "mixed"],
        "roots_labels": ["root_rich", "balanced", "sparse"],
        "fillers_labels": ["clean", "repetitive", "filler_heavy"],
        "complexity_labels": ["simple", "moderate", "complex"],
        "offset_addressable": True,
        "deterministic": True,
        "empty_input": "pure_arabic / sparse / clean / simple",
    }
