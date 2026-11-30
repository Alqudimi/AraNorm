"""Stemming for Arabic — built-in light stemmer plus optional backends.

A **stem** is what remains after stripping affixes (clitics, agreement
markers, pronoun enclitics) without morphological analysis: ``يكتبون`` →
``كتب``.  Stems are the classic unit for bag-of-words search, IR indexing,
and topic modelling.

Backends
--------
``builtin`` (default)
    The dependency-free :class:`~aranorm.utils.stemmer.ArabicStemmer`
    (ISRI/light10-style conservative light stemmer) wrapped with the common
    backend interface.

``tashaphyne``
    `Tashaphyne <https://github.com/linuxscout/tashaphyne>`_ — the popular
    Arabic light stemmer / segmentor by Taha Zerrouki, exposing the stem,
    prefix, suffix, and root for every word.

``arlstem`` / ``arlstem2``
    The ARLSTem Arabic light stemmer (and its improved ARLSTem2 variant)
    as shipped with NLTK — pure Python rules, no downloads.

``farasa``
    The **Farasa** stemmer (QCRI) through the ``farasapy`` wrapper.  The
    segmenter JAR auto-downloads on first use where the network allows;
    otherwise pass ``binary_path`` to a locally-downloaded JAR.  Java is
    required.

Install the extras only when a non-builtin backend is needed::

    pip install aranorm[stemming]          # every optional backend
    pip install aranorm[tashaphyne]         # Tashaphyne only
    pip install aranorm[arlstem]            # NLTK (ARLSTem/ARLSTem2) only
    pip install aranorm[farasa]             # farasapy only

Example
-------
>>> from aranorm.stemming import stem_word, stem_words
>>> stem_word("يكتبون")
'يكتب'
>>> stem_words(["المدارس", "يكتبون", "الدروس"])
['مدارس', 'يكتب', 'دروس']
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Type

from aranorm.utils.stemmer import ArabicStemmer

__all__ = [
    "StemResult",
    "BaseStemmer",
    "AraNormLightStemmer",
    "TashaphyneStemmer",
    "ARLStemStemmer",
    "ARLStem2Stemmer",
    "FarasaStemmer",
    "get_stemmer",
    "available_stemmers",
    "stem_word",
    "stem_words",
    "stem_text",
    "stem_detailed",
]

# ── Result container ──────────────────────────────────────────────────────────


@dataclass(frozen=True)
class StemResult:
    """Result of stemming a single word.

    Attributes
    ----------
    word:
        The input word exactly as it was passed in.
    stem:
        The stem produced by the selected backend.
    backend:
        Backend identifier, e.g. ``"builtin"`` or ``"tashaphyne"``.
    root:
        Trilateral root when the backend reports one (Tashaphyne), else ``None``.
    prefix:
        The stripped prefix when the backend reports one (Tashaphyne), else ``None``.
    suffix:
        The stripped suffix when the backend reports one (Tashaphyne), else ``None``.
    raw:
        The untouched raw backend payload (for debugging and audits).
    """

    word: str
    stem: str
    backend: str
    root: Optional[str] = None
    prefix: Optional[str] = None
    suffix: Optional[str] = None
    raw: Optional[Any] = field(default=None, compare=False)

    def to_dict(self) -> Dict[str, Any]:
        """JSON-safe dict view of this result."""
        return {
            "word": self.word,
            "stem": self.stem,
            "backend": self.backend,
            "root": self.root,
            "prefix": self.prefix,
            "suffix": self.suffix,
        }

    def to_json(self, **kwargs: Any) -> str:
        """Serialize this result as a JSON string (``ensure_ascii=False``)."""
        return json.dumps(self.to_dict(), ensure_ascii=False, **kwargs)


# ── Base class ────────────────────────────────────────────────────────────────


class BaseStemmer:
    """Common interface implemented by every stemmer backend."""

    #: Backend identifier used by :func:`get_stemmer`.
    name: str = "base"

    def stem(self, word: str) -> str:
        """Return the stem of a single Arabic *word*."""
        raise NotImplementedError

    def stem_words(self, words: List[str]) -> List[str]:
        """Stem each word in *words*, preserving order."""
        return [self.stem(w) for w in words]

    def stem_text(self, text: str) -> str:
        """Stem every whitespace-separated token of *text*."""
        return " ".join(self.stem_words(text.split()))

    def stem_detailed(self, word: str) -> StemResult:  # pragma: no cover - interface
        """Return a :class:`StemResult` with backend metadata for *word*."""
        return StemResult(word=word, stem=self.stem(word), backend=self.name)

    @staticmethod
    def is_available() -> bool:
        """``True`` when the backend's third-party dependency is importable."""
        return False


# ── Built-in light stemmer ────────────────────────────────────────────────────


class AraNormLightStemmer(BaseStemmer):
    """Dependency-free light stemmer shipped with AraNorm.

    Thin wrapper over :class:`~aranorm.utils.stemmer.ArabicStemmer` (an
    ISRI / light10-style conservative light stemmer) exposing the common
    backend interface and detailed stems.

    Example
    -------
    >>> from aranorm.stemming import AraNormLightStemmer
    >>> st = AraNormLightStemmer()
    >>> st.stem("المدارس")
    'مدارس'
    >>> st.stem("الْمَدَارِسِ")          # diacritics and tatweel are stripped
    'مدارس'
    >>> st.stem_text("يكتبون الدروس بانتظام")
    'يكتب دروس انتظام'
    """

    name = "builtin"

    def __init__(self, normalize_fn: Optional[Any] = None) -> None:
        self._stemmer = ArabicStemmer(normalize_fn=normalize_fn)

    def stem(self, word: str) -> str:
        """Return the light stem of a single Arabic *word*."""
        return self._stemmer.stem(word)

    def stem_text(self, text: str) -> str:
        """Stem every token of *text* (delegates to the sentence API)."""
        return self._stemmer.stem_sentence(text)

    def stem_detailed(self, word: str) -> StemResult:
        """Return a :class:`StemResult` for *word*."""
        return StemResult(word=word, stem=self.stem(word), backend=self.name)

    @staticmethod
    def is_available() -> bool:
        """Always ``True`` — the built-in backend has no dependencies."""
        return True


# ── Tashaphyne backend ────────────────────────────────────────────────────────


class TashaphyneStemmer(BaseStemmer):
    """Tashaphyne Arabic light stemmer (Taha Zerrouki).

    Wraps :class:`tashaphyne.stemming.ArabicLightStemmer`; for every word it
    exposes the stem, the stripped prefix and suffix, and the extracted
    root.

    Example
    -------
    >>> from aranorm.stemming import TashaphyneStemmer
    >>> st = TashaphyneStemmer()                      # doctest: +SKIP
    >>> st.stem("يكتبون")                             # doctest: +SKIP
    'كتب'
    """

    name = "tashaphyne"

    def __init__(self) -> None:
        try:
            from tashaphyne.stemming import ArabicLightStemmer
        except ImportError as error:  # pragma: no cover - depends on env
            raise ImportError(
                "The Tashaphyne stemmer requires the 'tashaphyne' package. "
                "Install the extra with 'pip install aranorm[tashaphyne]' "
                "(or 'pip install tashaphyne')."
            ) from error
        self._stemmer = ArabicLightStemmer()

    def stem(self, word: str) -> str:
        """Return the Tashaphyne light stem of *word*.

        Example (executed against Tashaphyne 0.3.6)
        -------------------------------------------
        >>> st = TashaphyneStemmer()  # doctest: +SKIP
        >>> st.stem("المدارس")        # doctest: +SKIP
        'مدارس'
        """
        self._stemmer.light_stem(word)
        stem = self._stemmer.get_stem()
        return stem if stem is not None else ""

    def stem_detailed(self, word: str) -> StemResult:
        """Return stem, prefix, suffix, and root for *word* in one call.

        Example (executed against Tashaphyne 0.3.6): for ``'يكتبون'`` the
        detailed result is ``stem='كتب'`` with ``prefix='ي'`` and
        ``suffix='ون'``.
        """
        self._stemmer.light_stem(word)
        root = self._stemmer.get_root()
        return StemResult(
            word=word,
            stem=self._stemmer.get_stem(),
            backend=self.name,
            root=root or None,
            prefix=self._stemmer.get_prefix(),
            suffix=self._stemmer.get_suffix(),
        )

    @staticmethod
    def is_available() -> bool:
        """``True`` when ``tashaphyne`` is importable."""
        try:
            from tashaphyne.stemming import ArabicLightStemmer  # noqa: F401

            return True
        except Exception:  # pragma: no cover - environment dependent
            return False


# ── ARLSTem backends (NLTK) ───────────────────────────────────────────────────


class _ARLStemBase(BaseStemmer):
    """Shared plumbing for the two NLTK ARLSTem variants."""

    _module = ""
    _class = ""

    def __init__(self) -> None:
        try:
            module = __import__(self._module, fromlist=[self._class])
            stemmer_cls = getattr(module, self._class)
        except ImportError as error:  # pragma: no cover - depends on env
            raise ImportError(
                f"The {self.name} stemmer requires the 'nltk' package "
                f"(module {self._module!r}). Install the extra with "
                "'pip install aranorm[arlstem]' (or 'pip install nltk')."
            ) from error
        self._stemmer = stemmer_cls()

    def stem(self, word: str) -> str:
        """Return the ARLSTem light stem of *word*."""
        return str(self._stemmer.stem(word))

    def stem_detailed(self, word: str) -> StemResult:
        """Return a :class:`StemResult` for *word*."""
        return StemResult(word=word, stem=self.stem(word), backend=self.name)

    @staticmethod
    def is_available() -> bool:
        return False


class ARLStemStemmer(_ARLStemBase):
    """ARLSTem Arabic light stemmer as shipped with NLTK.

    ARLSTem is a rule-based light stemmer (definite article + conjunction +
    suffix removal with letter-classes) contributed to NLTK.  It requires
    no downloads.

    Example
    -------
    >>> from aranorm.stemming import ARLStemStemmer
    >>> st = ARLStemStemmer()                     # doctest: +SKIP
    >>> st.stem("المدارس")                        # doctest: +SKIP
    """

    name = "arlstem"
    _module = "nltk.stem.arlstem"
    _class = "ARLSTem"

    @staticmethod
    def is_available() -> bool:
        """``True`` when ``nltk.stem.arlstem`` is importable."""
        try:
            from nltk.stem.arlstem import ARLSTem  # noqa: F401

            return True
        except Exception:  # pragma: no cover - environment dependent
            return False


class ARLStem2Stemmer(_ARLStemBase):
    """ARLSTem2 — the improved ARLSTem variant (NLTK).

    Adds prefix and *infix* removal on top of the original ARLSTem rules.

    Example
    -------
    >>> from aranorm.stemming import ARLStem2Stemmer
    >>> st = ARLStem2Stemmer()                    # doctest: +SKIP
    >>> st.stem("المدارس")                        # doctest: +SKIP
    """

    name = "arlstem2"
    _module = "nltk.stem.arlstem2"
    _class = "ARLSTem2"

    @staticmethod
    def is_available() -> bool:
        """``True`` when ``nltk.stem.arlstem2`` is importable."""
        try:
            from nltk.stem.arlstem2 import ARLSTem2  # noqa: F401

            return True
        except Exception:  # pragma: no cover - environment dependent
            return False


# ── Farasa backend ───────────────────────────────────────────────────────────


class FarasaStemmer(BaseStemmer):
    """Farasa stemmer (QCRI) through the ``farasapy`` wrapper.

    The Farasa segmenter JAR is downloaded automatically on first use when
    the network allows; otherwise pass ``binary_path`` to a
    locally-downloaded JAR (from <https://farasa.qcri.org>).  Java is
    required — Farasa runs as a JAR process.

    Parameters
    ----------
    binary_path:
        Path to a locally-downloaded Farasa JAR file.
    interactive:
        Keep one long-lived Java process instead of spawning one per call
        (faster for many small calls).  Default ``False``.

    Example
    -------
    >>> from aranorm.stemming import FarasaStemmer
    >>> st = FarasaStemmer()                      # doctest: +SKIP
    >>> st.stem_text("يكتب الولد الدروس")         # doctest: +SKIP
    """

    name = "farasa"

    def __init__(self, binary_path: Optional[str] = None, interactive: bool = False) -> None:
        try:
            from farasa import FarasaStemmer as _FarasaStemmer
        except ImportError as error:  # pragma: no cover - depends on env
            raise ImportError(
                "The Farasa stemmer requires the 'farasapy' package. "
                "Install the extra with 'pip install aranorm[farasa]' "
                "(or 'pip install farasapy')."
            ) from error
        self._farasa = _FarasaStemmer(binary_path=binary_path, interactive=interactive)

    def stem(self, word: str) -> str:
        """Return the Farasa stem of a single *word*."""
        output = self._farasa.stem(word)
        tokens = str(output).split()
        return tokens[0] if tokens else word

    def stem_text(self, text: str) -> str:
        """Stem a whole *text* in one Farasa call (faster than per word)."""
        return str(self._farasa.stem(text))

    def stem_detailed(self, word: str) -> StemResult:
        """Return a :class:`StemResult` for *word*."""
        return StemResult(word=word, stem=self.stem(word), backend=self.name)

    @staticmethod
    def is_available() -> bool:
        """``True`` when ``farasapy`` is importable."""
        try:
            from farasa import FarasaStemmer as _FarasaStemmer  # noqa: F401

            return True
        except Exception:  # pragma: no cover - environment dependent
            return False


# ── Registry & convenience API ────────────────────────────────────────────────

_STEMMERS: Dict[str, Type[BaseStemmer]] = {
    "builtin": AraNormLightStemmer,
    "aranorm": AraNormLightStemmer,
    "tashaphyne": TashaphyneStemmer,
    "arlstem": ARLStemStemmer,
    "arlstem2": ARLStem2Stemmer,
    "farasa": FarasaStemmer,
}


def available_stemmers() -> Dict[str, bool]:
    """Return ``{backend: installed}`` for every registered stemmer backend.

    Example
    -------
    >>> from aranorm.stemming import available_stemmers
    >>> available_stemmers()["builtin"]
    True
    """
    canonical = {
        "builtin": "builtin",
        "tashaphyne": "tashaphyne",
        "arlstem": "arlstem",
        "arlstem2": "arlstem2",
        "farasa": "farasa",
    }
    return {key: cls.is_available() for key, cls in _STEMMERS.items() if key in canonical}


def get_stemmer(backend: str = "builtin", **kwargs: Any) -> BaseStemmer:
    """Construct the stemmer for *backend* (default ``"builtin"``).

    ``"aranorm"`` is an alias for ``"builtin"``.

    Raises
    ------
    ValueError
        When *backend* is not registered.
    ImportError
        When the backend's third-party dependency is missing.
    """
    cls = _STEMMERS.get(backend)
    if cls is None:
        known = ", ".join(sorted(set(_STEMMERS)))
        raise ValueError(f"unknown stemmer backend {backend!r}; choose one of: {known}")
    return cls(**kwargs)


def stem_word(word: str, backend: str = "builtin", **kwargs: Any) -> str:
    """Stem a single *word* with *backend* (default built-in).

    Example
    -------
    >>> from aranorm.stemming import stem_word
    >>> stem_word("المدارس")
    'مدارس'
    """
    return get_stemmer(backend, **kwargs).stem(word)


def stem_words(words: List[str], backend: str = "builtin", **kwargs: Any) -> List[str]:
    """Stem a list of *words* with *backend* (default built-in).

    Example
    -------
    >>> from aranorm.stemming import stem_words
    >>> stem_words(["المدارس", "يكتبون", "الدروس"])
    ['مدارس', 'يكتب', 'دروس']
    """
    return get_stemmer(backend, **kwargs).stem_words(list(words))


def stem_text(text: str, backend: str = "builtin", **kwargs: Any) -> str:
    """Stem every whitespace-separated token of *text* with *backend*.

    Example
    -------
    >>> from aranorm.stemming import stem_text
    >>> stem_text("يكتبون الدروس بانتظام")
    'يكتب دروس انتظام'
    """
    return get_stemmer(backend, **kwargs).stem_text(text)


def stem_detailed(word: str, backend: str = "builtin", **kwargs: Any) -> StemResult:
    """Stem a single *word* and return a :class:`StemResult`."""
    return get_stemmer(backend, **kwargs).stem_detailed(word)
