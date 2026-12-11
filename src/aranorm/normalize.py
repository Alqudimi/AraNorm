"""The one-call normalization surface (since 1.25.0).

Two convenience functions that reduce the most common operation — normalize
this text — to a single call, without constructing a pipeline by hand::

    from aranorm import normalize, normalize_detailed

    text = normalize("أهـــلاً شلونك حبيبي؟")          # plain string out
    result = normalize_detailed("أهـــلاً شلونك حبيبي؟")  # full NormalizationResult

Both functions accept exactly the same options as
:class:`~aranorm.core.config.PipelineConfig`: a named ``preset`` plus any
config field as a keyword override. Internally they delegate to
:meth:`ArabicNormalizationPipeline.from_preset
<aranorm.core.pipeline.ArabicNormalizationPipeline.from_preset>` and
:meth:`process <aranorm.core.pipeline.ArabicNormalizationPipeline.process>`,
so behaviour, guarantees and exceptions are identical to the pipeline API.

For hot loops (thousands of texts with the same configuration) reuse one
pipeline object instead — :func:`normalize` builds its pipeline per call,
which keeps the function stateless and thread-safe at the cost of that
construction overhead.
"""

from __future__ import annotations

from typing import Any

from aranorm.core import ArabicNormalizationPipeline, NormalizationResult

__all__ = ["normalize", "normalize_detailed"]


def normalize(text: str, preset: str = "standard", **overrides: Any) -> str:
    """Normalize Arabic text in one call and return the normalized string.

    This is the shortest public path into the engine: it builds a pipeline
    from *preset* plus *overrides*, processes *text* and returns
    ``NormalizationResult.normalized_text`` — nothing else to construct,
    nothing else to remember.

    Parameters
    ----------
    text:
        Input Arabic string. Must be ``str``; empty strings are valid and
        return an empty string.
    preset:
        One of ``"light"``, ``"standard"`` (default), ``"deep"``,
        ``"social_media"``. See :class:`~aranorm.core.Preset`.
    **overrides:
        Any :class:`~aranorm.core.config.PipelineConfig` field, applied on
        top of the preset (explicit arguments always win over preset
        defaults), e.g. ``remove_diacritics=False``, ``clean_urls=False``,
        ``handle_arabizi=True``, ``stop_words_config=StopWordsConfig(...)``,
        ``normalize_taa_marbuta=True``, ``remove_repeated_chars=True`` …
        and the pipeline-level ``dialect_target``.

    Returns
    -------
    str
        The normalized text (same value as
        ``ArabicNormalizationPipeline.from_preset(preset, **overrides)
        .process(text).normalized_text``).

    Raises
    ------
    InvalidTextError
        If *text* is not a ``str`` (or violates the active
        :class:`~aranorm.core.ResourceLimits`).
    ValueError
        If *preset* is not one of the four built-in names.
    TypeError
        If an unknown config field is passed in *overrides*.

    Example
    -------
    >>> from aranorm import normalize
    >>> normalize("أهـــلاً شلونك حبيبي؟")
    'اهلا شلونك حبيبي?'
    >>> normalize("مَرْحَبًا بالعالم", preset="deep")
    'مرحبا بالعالم'
    >>> normalize("السعر ١٥ ريالاً")
    'السعر 15 ريالا'

    Use overrides to keep what the preset would strip — the standard preset
    removes URLs, the light preset keeps them (disable ``fix_spacing`` so
    the URL survives intact):

    >>> normalize("زوروا موقعنا https://example.com")
    'زوروا موقعنا'
    >>> normalize("زوروا موقعنا https://example.com", preset="light", fix_spacing=False)
    'زوروا موقعنا https://example.com'
    """
    pipeline = ArabicNormalizationPipeline.from_preset(preset, **overrides)
    return pipeline.process(text).normalized_text


def normalize_detailed(text: str, preset: str = "standard", **overrides: Any) -> NormalizationResult:
    """Normalize Arabic text in one call and return the full result object.

    Identical to :func:`normalize` except it returns the complete
    :class:`~aranorm.core.NormalizationResult` — dialect label and
    confidence, applied steps, stop-words analysis, CODA/MSA targets and
    metadata — for callers that need more than the final string.

    Parameters
    ----------
    text:
        Input Arabic string (``str``; empty strings are valid).
    preset:
        One of ``"light"``, ``"standard"`` (default), ``"deep"``,
        ``"social_media"``.
    **overrides:
        Any :class:`~aranorm.core.config.PipelineConfig` field, same
        contract as :func:`normalize`.

    Returns
    -------
    NormalizationResult
        The exact object ``pipeline.process(text)`` would have returned.

    Raises
    ------
    InvalidTextError
        If *text* is not a ``str`` (or violates the active resource limits).
    ValueError
        If *preset* is not one of the four built-in names.
    TypeError
        If an unknown config field is passed in *overrides*.

    Example
    -------
    >>> from aranorm import normalize_detailed
    >>> result = normalize_detailed("أهـــلاً شلونك حبيبي؟")
    >>> result.normalized_text
    'اهلا شلونك حبيبي?'
    >>> result.dialect
    'GLF'
    >>> isinstance(result.applied_steps, list)
    True

    The two functions are always in agreement:

    >>> from aranorm import normalize
    >>> text = "مَرْحَبًا بالعالم"
    >>> normalize(text) == normalize_detailed(text).normalized_text
    True
    """
    pipeline = ArabicNormalizationPipeline.from_preset(preset, **overrides)
    return pipeline.process(text)
