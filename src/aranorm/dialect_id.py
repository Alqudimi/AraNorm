"""The one-call dialect-identification surface (since 1.33.0).

One function that answers "which variety of Arabic is this?" in a
single call::

    from aranorm import dialect

    result = dialect("إزاي الحال؟ عايز أروح السوق دلوقتي")
    result.dialect_label       # "EGY"
    result.confidence_score    # 0.95
    result.is_msa              # False

Reuses the exact engine the ``aranorm dialect`` CLI command and the
pipeline's ``dialect_id`` stage have always used — one implementation,
no drift. The surface adds typed validation and JSON-ready output
(:meth:`~aranorm.stages.dialect_id.DialectIdentification.to_dict` /
``to_json``) on top of the engine.

The engine is a **weighted word-level lexical-marker classifier** over
ten dialect labels following the CAMeL Tools schema: ``EGY`` (Egyptian),
``GLF`` (Gulf), ``LEV`` (Levantine), ``IRQ`` (Iraqi), ``NOR`` (North
African), ``TUN`` (Tunisian), ``YEM`` (Yemeni), ``SDN`` (Sudanese),
``MTN`` (Mauritanian) and ``MSA`` (Modern Standard Arabic). Markers
match whole Arabic tokens/phrases only (boundary-aware, so ``شلونك``
does not double-count ``شلون``), higher-weight markers are stronger
discriminators, and confidence is a soft score capped at ``0.95``.
The classifier is fully **deterministic** — no models, no network, no
randomness: the same input always yields the same label and score.

Input contract (mirrors the engine):

* empty or non-Arabic text is **valid** and yields ``("UNK", 0.0,
  False)`` — no exception, a machine-checkable "not enough signal"
  verdict;
* Arabic text with no dialect markers yields ``("MSA", 0.40, True)``
  (the engine's MSA-default fallback);
* a non-``str`` input raises :class:`~aranorm.exceptions.InvalidTextError`;
* an unknown or non-``str`` label in *supported* raises
  :class:`~aranorm.exceptions.ConfigurationError` — fail fast instead
  of silently scanning an empty dialect set.

For model-level accuracy (>90% on MADAR) install CAMeL Tools and pass
``use_camel_tools=True``; without it the surface silently stays on the
deterministic heuristic (a missing optional dependency only matters
when you explicitly ask for the model).

Examples
--------
>>> from aranorm import dialect
>>> r = dialect("إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق")
>>> r.dialect_label
'EGY'
>>> r.confidence_score
0.95
>>> dialect("إنّ اللغة العربية بحر واسع، وكان الكتاب دليلاً على ذلك").is_msa
True
>>> dialect("").dialect_label
'UNK'
>>> dialect("Hello world").confidence_score
0.0
"""

from __future__ import annotations

from typing import Optional, Sequence

from aranorm.exceptions import ConfigurationError, InvalidTextError
from aranorm.stages.dialect_id import (
    ALL_DIALECT_LABELS,
    DialectIdentification,
    DialectIdentifier,
)

__all__ = ["ALL_DIALECT_LABELS", "DialectIdentification", "dialect"]


def dialect(
    text: str,
    *,
    supported: Optional[Sequence[str]] = None,
    use_camel_tools: bool = False,
) -> DialectIdentification:
    """Identify the Arabic dialect of a text in one call.

    Parameters
    ----------
    text:
        The input Arabic text.
    supported:
        Optional restriction of the candidate labels, e.g. ``["EGY",
        "GLF"]``. Unknown labels raise :class:`ConfigurationError`.
    use_camel_tools:
        When ``True`` use the CAMeL Tools pretrained dialect identifier
        (requires ``pip install aranorm[camel]``); raises
        :class:`~aranorm.exceptions.IntegrationUnavailableError` when
        the optional dependency is missing. Default ``False`` keeps the
        dependency-free deterministic heuristic.

    Returns
    -------
    DialectIdentification
        Frozen record with ``dialect_label``, ``confidence_score`` and
        ``is_msa``; also serializable via ``to_dict()``/``to_json()``.

    Example
    -------
    >>> from aranorm import dialect
    >>> dialect("شخبارك؟ ابغى أروح السوق الحين").dialect_label
    'GLF'
    >>> dialect("بزاف ديال الشغل واش راك داير اليوم؟").dialect_label
    'NOR'
    """
    if not isinstance(text, str):
        raise InvalidTextError("dialect() expects a str, got " + type(text).__name__)
    if supported is not None:
        for label in supported:
            if not isinstance(label, str):
                raise ConfigurationError("dialect() supported entries must be str, got " + type(label).__name__)
            if not label.strip():
                raise ConfigurationError("dialect() supported entries must be non-empty")
            if label.upper() not in ALL_DIALECT_LABELS:
                raise ConfigurationError(
                    "dialect() unsupported dialect label "
                    + repr(label)
                    + "; valid labels: "
                    + ", ".join(sorted(ALL_DIALECT_LABELS))
                )
    identifier = DialectIdentifier(
        supported_dialects=list(supported) if supported is not None else None,
        use_camel_tools=use_camel_tools,
    )
    return identifier.identify(text)
