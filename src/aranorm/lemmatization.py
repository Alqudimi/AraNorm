"""Lemmatization for Arabic — built-in light lemmatizer plus optional backends.

A **lemma** is the canonical dictionary form of a word: ``يكتبون`` / ``كتبوا``
both map to ``كتب``, and ``المدارس`` maps to ``مدرسة``.  Lemmatization is the
vocabulary-level reduction that search engines, RAG pipelines, and
information-retrieval systems rely on to match word variants.

Backends
--------
``builtin`` (default)
    A conservative, dependency-free **light lemmatizer**: it normalises the
    word, strips clitics and inflectional affixes, and consults a small
    exception lexicon of high-frequency irregular verbs and broken plurals.
    It never requires a download and is fully deterministic.

``alma`` / ``sinatools``
    The **Alma** lemmatizer (Qabas lexicon) published by SinaLab (Birzeit
    University) inside the `SinaTools <https://github.com/SinaLab/sinatools>`_
    package — reported at 90.5% lemmatization accuracy in the SinaTools paper.

``camel``
    The **CAMeL Tools** morphological disambiguator
    (:class:`camel_tools.disambig.mle.MLEDisambiguator`) — lemma extraction
    through maximum-likelihood disambiguation of the sentence context.

``farasa``
    The **Farasa** lemmatizer (QCRI) through the ``farasapy`` wrapper.  The
    lemmatizer binaries are not auto-downloadable: download them from
    <https://farasa.qcri.org> and pass ``binary_path``.

Install the extras only when a non-builtin backend is needed::

    pip install aranorm[lemmatization]      # every optional backend
    pip install aranorm[sinatools]          # Alma / SinaTools only
    pip install aranorm[camel]              # CAMeL Tools only
    pip install aranorm[farasa]             # farasapy only

Example
-------
>>> from aranorm.lemmatization import lemmatize, lemmatize_words
>>> lemmatize("يكتبون")
'كتب'
>>> lemmatize_words(["المدارس", "يكتبون", "كتاباً"])
['مدرسة', 'كتب', 'كتاب']
>>> from aranorm.lemmatization import get_lemmatizer
>>> ar = get_lemmatizer("builtin")
>>> ar.lemmatize("والمدارس")
'مدرسة'
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Type

from aranorm.utils.normalizer_utils import remove_diacritics

__all__ = [
    "LemmaResult",
    "BaseLemmatizer",
    "AraNormLemmatizer",
    "SinaToolsLemmatizer",
    "AlmaLemmatizer",
    "CamelToolsLemmatizer",
    "FarasaLemmatizer",
    "get_lemmatizer",
    "available_lemmatizers",
    "lemmatize",
    "lemmatize_words",
    "lemmatize_detailed",
]

# ── Result container ──────────────────────────────────────────────────────────


@dataclass(frozen=True)
class LemmaResult:
    """Result of lemmatizing a single word.

    Attributes
    ----------
    word:
        The input word exactly as it was passed in.
    lemma:
        The lemma produced by the selected backend.
    backend:
        Backend identifier, e.g. ``"builtin"`` or ``"camel"``.
    pos:
        Part-of-speech when the backend reports one (Alma/SinaTools ``full``
        task and CAMeL Tools disambiguation), otherwise ``None``.
    root:
        Trilateral root when the backend reports one, otherwise ``None``.
    raw:
        The untouched raw backend payload (for debugging and audits).
    """

    word: str
    lemma: str
    backend: str
    pos: Optional[str] = None
    root: Optional[str] = None
    raw: Optional[Any] = field(default=None, compare=False)

    def to_dict(self) -> Dict[str, Any]:
        """JSON-safe dict view of this result."""
        return {
            "word": self.word,
            "lemma": self.lemma,
            "backend": self.backend,
            "pos": self.pos,
            "root": self.root,
        }

    def to_json(self, **kwargs: Any) -> str:
        """Serialize this result as a JSON string (``ensure_ascii=False``)."""
        return json.dumps(self.to_dict(), ensure_ascii=False, **kwargs)


# ── Base class ────────────────────────────────────────────────────────────────


class BaseLemmatizer:
    """Common interface implemented by every lemmatizer backend."""

    #: Backend identifier used by :func:`get_lemmatizer`.
    name: str = "base"

    def lemmatize(self, word: str) -> str:
        """Return the lemma of a single Arabic *word*."""
        raise NotImplementedError

    def lemmatize_words(self, words: List[str]) -> List[str]:
        """Lemmatize each word in *words*, preserving order."""
        return [self.lemmatize(w) for w in words]

    def lemmatize_text(self, text: str) -> str:
        """Lemmatize every whitespace-separated token of *text*."""
        return " ".join(self.lemmatize_words(text.split()))

    def lemmatize_detailed(self, word: str) -> LemmaResult:  # pragma: no cover - interface
        """Return a :class:`LemmaResult` with backend metadata for *word*."""
        return LemmaResult(word=word, lemma=self.lemmatize(word), backend=self.name)

    @staticmethod
    def is_available() -> bool:
        """``True`` when the backend's third-party dependency is importable."""
        return False


# ── Built-in light lemmatizer ─────────────────────────────────────────────────

# Function words that are their own lemma.
_FUNCTION_WORDS = frozenset(
    {
        "في",
        "من",
        "إلى",
        "على",
        "عن",
        "مع",
        "بعد",
        "قبل",
        "عند",
        "لدى",
        "حتى",
        "كي",
        "إذا",
        "إذ",
        "لأن",
        "لكن",
        "أن",
        "إن",
        "ما",
        "هذا",
        "هذه",
        "ذلك",
        "تلك",
        "هو",
        "هي",
        "أنا",
        "أنت",
        "نحن",
        "هم",
        "هن",
        "الذي",
        "التي",
        "الذين",
        "لا",
        "لم",
        "لن",
        "قد",
        "ثم",
        "أو",
        "و",
        "ب",
        "ل",
        "كل",
        "بعض",
        "غير",
        "بين",
        "أمام",
        "خلف",
        "فوق",
        "تحت",
        "عندما",
        "كما",
        "حيث",
        "لذلك",
        "لولا",
        "ولا",
        "أما",
        "إما",
    }
)

# High-frequency suppletive verb forms whose lemma cannot be derived by
# affix stripping (present/past of hollow and hamza verbs).
_SUPPLETIVE = {
    # كان family
    "يكون": "كان",
    "تكون": "كان",
    "أكون": "كان",
    "نكون": "كان",
    "يكونون": "كان",
    "تكونون": "كان",
    "كونوا": "كان",
    "كوني": "كان",
    # قال family
    "يقول": "قال",
    "تقول": "قال",
    "أقول": "قال",
    "نقول": "قال",
    "يقولون": "قال",
    "تقولون": "قال",
    "قولوا": "قال",
    "قولي": "قال",
    # رأى family
    "يرى": "رأى",
    "ترى": "رأى",
    "أرى": "رأى",
    "نرى": "رأى",
    "يرون": "رأى",
    "ترون": "رأى",
    # جاء family
    "يأتي": "جاء",
    "تأتي": "جاء",
    "آتي": "جاء",
    "نأتي": "جاء",
    "يأتون": "جاء",
    "تأتون": "جاء",
    # أخذ family
    "يأخذ": "أخذ",
    "تأخذ": "أخذ",
    "آخذ": "أخذ",
    "نأخذ": "أخذ",
    "يأخذون": "أخذ",
    "تأخذون": "أخذ",
    # أكل family
    "يأكل": "أكل",
    "تأكل": "أكل",
    "آكل": "أكل",
    "نأكل": "أكل",
    "يأكلون": "أكل",
    "تأكلون": "أكل",
}

# High-frequency broken plurals whose singular lemma cannot be derived by
# affix stripping.  Forms that are ALSO a common verb form (e.g. كتب =
# "wrote" / "books") are intentionally not mapped — a light lemmatizer
# cannot disambiguate them without context.
_PLURAL_LEMMAS = {
    "مدارس": "مدرسة",
    "رجال": "رجل",
    "نساء": "امرأة",
    "أطفال": "طفل",
    "بيوت": "بيت",
    "مدن": "مدينة",
    "أيام": "يوم",
    "سنوات": "سنة",
    "كلمات": "كلمة",
    "أشياء": "شيء",
    "دول": "دولة",
    "قلوب": "قلب",
    "عيون": "عين",
    "أيدي": "يد",
    "رؤوس": "رأس",
    "أشخاص": "شخص",
    "منازل": "منزل",
    "سيارات": "سيارة",
    "جامعات": "جامعة",
    "مقالات": "مقالة",
    "أجهزة": "جهاز",
    "دور": "دار",
    "صحف": "صحيفة",
    "صحون": "صحن",
    "أصوات": "صوت",
    "أبواب": "باب",
    "عيادات": "عيادة",
    "حواسيب": "حاسوب",
    "مطارات": "مطار",
    "رحلات": "رحلة",
    "أمثلة": "مثال",
    "أسئلة": "سؤال",
    "مسائل": "مسألة",
    "بنوك": "بنك",
    "مصانع": "مصنع",
    "شركات": "شركة",
    "أسواق": "سوق",
    "أزواج": "زوج",
    "زوجات": "زوجة",
    "بنات": "بنت",
    "أولاد": "ولد",
}

# Compound clitic prefixes that are always safe to strip (longest first).
_COMPOUND_CLITICS = ["وال", "فال", "بال", "كال", "لل", "ال"]

# Bare conjunction prefixes: stripped only when the remainder does not look
# like a definite-article word (guards والد/وثق-type false positives).
_CONJUNCTIONS = ["و", "ف"]

# Present/future-tense prefixes, stripped iteratively (س + ي = سيكتب).
_VERB_PREFIXES = ["س", "ي", "ت", "ن"]

# Very frequent words that merely START with a tense-prefix letter but are
# not inflected verbs — never tense-stripped (best-effort guard list).
_KEEP_WORDS = frozenset(
    {
        "تاريخ",
        "توقيت",
        "توقيع",
        "تمرين",
        "تمارين",
        "تعليم",
        "تنظيم",
        "تقرير",
        "تصميم",
        "توزيع",
        "تفاهم",
        "ترتيب",
        "تطوير",
        "تفاصيل",
        "سياسة",
        "سيارة",
        "سياحة",
        "سؤال",
        "سلام",
        "سلاح",
        "سعادة",
        "ستارة",
        "نتيجة",
        "نتائج",
        "نظام",
        "نسخة",
        "نصوص",
        "نظافة",
        "نعمة",
        "نهاية",
        "نغمات",
        "نقاط",
        "نمط",
        "نيابة",
    }
)

# Inflectional suffixes stripped by the light lemmatizer (longest first).
_INFLECTION_SUFFIXES = [
    "ونهم",
    "ونها",
    "ينهم",
    "اتها",
    "اته",
    "تها",
    "تني",
    "تكم",
    "تكن",
    "كما",
    "هما",
    "ونا",
    "وني",
    "ون",
    "ين",
    "ونا",
    "ات",
    "ان",
    "وا",
    "تم",
    "كم",
    "كن",
    "هم",
    "هن",
    "نا",
    "ها",
    "ني",
    "ه",
    "ك",
    "ت",
    "ا",
]


def _clean(word: str) -> str:
    """Normalise a word for lookup: strip diacritics and tatweel."""
    cleaned = remove_diacritics(word)
    return cleaned.replace("ـ", "")


class AraNormLemmatizer(BaseLemmatizer):
    """Dependency-free light lemmatizer shipped with AraNorm.

    The algorithm is deterministic and conservative: normalise the word,
    consult the exception lexicons (function words, suppletive verbs, common
    broken plurals), then strip at most one clitic prefix, up to two
    tense prefixes, and one inflectional suffix — re-checking the lexicons
    after each strip.  It prefers under-lemmatizing to over-lemmatizing.

    Notes
    -----
    This is a *light* lemmatizer: it does not run a morphological analyzer,
    so ambiguous words get a single reading and rare irregular forms keep
    their surface shape.  For dictionary-grade lemmas use the
    :class:`SinaToolsLemmatizer` (Alma), :class:`CamelToolsLemmatizer`, or
    :class:`FarasaLemmatizer` backends.

    Example
    -------
    >>> from aranorm.lemmatization import AraNormLemmatizer
    >>> lem = AraNormLemmatizer()
    >>> lem.lemmatize("يكتبون")
    'كتب'
    >>> lem.lemmatize("المدارس")
    'مدرسة'
    >>> lem.lemmatize_text("يكتب الولد الدروس في المدارس")
    'كتب ولد دروس في مدرسة'
    """

    name = "builtin"

    def lemmatize(self, word: str) -> str:
        """Return the light lemma of a single Arabic *word*."""
        if not word or len(word) < 2:
            return word
        word = _clean(word)
        candidate = self._lookup(word)
        if candidate is not None:
            return candidate
        # 1. strip one clitic prefix (compound clitics + guarded conjunctions)
        stripped = self._strip_clitic(word)
        if stripped != word:
            candidate = self._lookup(stripped)
            if candidate is not None:
                return candidate
            word = stripped
        # 2. strip tense prefixes iteratively (س + ي = سيكتب), guarded by
        #    the frequent-word keep-list
        for _ in range(2):
            if not word or word in _KEEP_WORDS:
                break
            stripped = self._strip_first(word, _VERB_PREFIXES, min_remainder=3)
            if stripped == word:
                break
            candidate = self._lookup(stripped)
            if candidate is not None:
                return candidate
            word = stripped
        # 3. strip one inflectional suffix
        stripped = self._strip_last(word, _INFLECTION_SUFFIXES, min_remainder=3)
        if stripped != word:
            candidate = self._lookup(stripped)
            if candidate is not None:
                return candidate
            word = stripped
        return word

    def lemmatize_detailed(self, word: str) -> LemmaResult:
        """Return a :class:`LemmaResult` for *word* (backend metadata only)."""
        return LemmaResult(word=word, lemma=self.lemmatize(word), backend=self.name)

    @staticmethod
    def is_available() -> bool:
        """Always ``True`` — the built-in backend has no dependencies."""
        return True

    # ── internals ────────────────────────────────────────────────────────

    @staticmethod
    def _lookup(word: str) -> Optional[str]:
        """Return a lexicon lemma for *word*, or ``None`` when unknown."""
        if word in _FUNCTION_WORDS:
            return word
        if word in _SUPPLETIVE:
            return _SUPPLETIVE[word]
        if word in _PLURAL_LEMMAS:
            return _PLURAL_LEMMAS[word]
        return None

    @staticmethod
    def _strip_clitic(word: str) -> str:
        """Strip one clitic prefix from *word* with conservative guards.

        Compound clitics (وال/فال/بال/كال/لل/ال) always strip when the
        remainder is at least 3 letters.  Bare conjunctions (و/ف) strip only
        when the remainder does not itself start with ال — which guards
        words like والد whose initial و belongs to the root.
        """
        for prefix in _COMPOUND_CLITICS:
            if word.startswith(prefix):
                remainder = word[len(prefix) :]
                return remainder if len(remainder) >= 3 else word
        for prefix in _CONJUNCTIONS:
            if word.startswith(prefix):
                remainder = word[len(prefix) :]
                if len(remainder) >= 3 and not remainder.startswith("ال"):
                    return remainder
                return word
        return word

    @staticmethod
    def _strip_first(word: str, prefixes: List[str], min_remainder: int) -> str:
        """Strip the longest matching prefix while keeping *min_remainder*."""
        best: List[str] = []
        for prefix in prefixes:
            if word.startswith(prefix):
                remainder = word[len(prefix) :]
                if len(remainder) >= min_remainder:
                    best.append(remainder)
        if not best:
            return word
        # Prefer the longest prefix (most specific clitic), i.e. the shortest
        # remainder among the candidates that passed the guard.
        return min(best, key=len)

    @staticmethod
    def _strip_last(word: str, suffixes: List[str], min_remainder: int) -> str:
        """Strip the longest matching suffix while keeping *min_remainder*."""
        best: List[str] = []
        for suffix in suffixes:
            if word.endswith(suffix):
                remainder = word[: -len(suffix)]
                if len(remainder) >= min_remainder:
                    best.append(remainder)
        if not best:
            return word
        return min(best, key=len)


# ── SinaTools / Alma backend (Qabas lexicon) ─────────────────────────────────


class SinaToolsLemmatizer(BaseLemmatizer):
    """Alma lemmatizer from SinaTools (Qabas lexicon, Birzeit University).

    Alma resolves wordforms against the Qabas lexicon and returns
    fully-vocalized lemmas (e.g. ``ذَهَبَ``) together with lemma ids, POS
    tags, and roots.  Requires the ``sinatools`` package **and** its data
    files (the Qabas lexicon) — see the SinaTools ``DataDownload``
    documentation.

    Parameters
    ----------
    task:
        Analysis task: ``"lemmatization"`` (lemma only), ``"full"``
        (lemma + POS + root), ``"pos"``, or ``"root"``.  Default
        ``"lemmatization"``.
    flag:
        ``"1"`` returns only the highest-frequency solution; ``"*"``
        returns every solution, most frequent first.  Default ``"1"``.

    Example
    -------
    >>> from aranorm.lemmatization import SinaToolsLemmatizer
    >>> lem = SinaToolsLemmatizer()            # doctest: +SKIP
    >>> lem.lemmatize("المدارس")                # doctest: +SKIP
    """

    name = "sinatools"

    def __init__(self, task: str = "lemmatization", flag: str = "1") -> None:
        if task not in {"lemmatization", "full", "pos", "root"}:
            raise ValueError(f"unknown SinaTools task: {task!r}")
        if flag not in {"1", "*"}:
            raise ValueError(f"unknown SinaTools flag: {flag!r}")
        self.task = task
        self.flag = flag
        self._analyze = self._import_backend()

    @staticmethod
    def _import_backend() -> Any:
        try:
            from sinatools.morphology.morph_analyzer import analyze
        except ImportError as error:  # pragma: no cover - depends on env
            raise ImportError(
                "The Alma/SinaTools lemmatizer requires the 'sinatools' package "
                "and its Qabas lexicon data files. Install the extra with "
                "'pip install aranorm[sinatools]' (or 'pip install sinatools'), "
                "then download the SinaTools data files as described in the "
                "SinaTools DataDownload documentation."
            ) from error
        return analyze

    def lemmatize(self, word: str) -> str:
        """Return the Alma lemma of *word* (fully vocalized Qabas lemma)."""
        solutions = self._analyze(word, task="lemmatization", flag="1")
        if not solutions:
            return word
        lemma = solutions[0].get("lemma") or word
        return str(lemma)

    def lemmatize_words(self, words: List[str]) -> List[str]:
        """Lemmatize a word list in one SinaTools call (it tokenizes text)."""
        solutions = self._analyze(" ".join(words), task="lemmatization", flag="1")
        by_token = {s.get("token"): s.get("lemma") for s in solutions if s.get("token")}
        return [str(by_token.get(w, w)) for w in words]

    def lemmatize_detailed(self, word: str) -> LemmaResult:
        """Return lemma + POS + root for *word* via the ``full`` task."""
        solutions = self._analyze(word, task="full", flag="1")
        if not solutions:
            return LemmaResult(word=word, lemma=word, backend=self.name, raw=solutions)
        first = solutions[0]
        return LemmaResult(
            word=word,
            lemma=str(first.get("lemma") or word),
            backend=self.name,
            pos=first.get("pos"),
            root=first.get("root"),
            raw=solutions,
        )

    @staticmethod
    def is_available() -> bool:
        """``True`` when ``sinatools`` is importable."""
        try:
            import sinatools.morphology.morph_analyzer  # noqa: F401

            return True
        except Exception:  # pragma: no cover - data files may also be missing
            return False


#: Alma is shipped inside SinaTools — expose both names.
AlmaLemmatizer = SinaToolsLemmatizer


# ── CAMeL Tools backend ───────────────────────────────────────────────────────


class CamelToolsLemmatizer(BaseLemmatizer):
    """CAMeL Tools lemmatizer via the MLE morphological disambiguator.

    Constructs :meth:`camel_tools.disambig.mle.MLEDisambiguator.pretrained`
    on first use and extracts the lemma of the highest-likelihood analysis
    of every word.  Words with zero analyses fall back to their surface
    form.  Requires the ``camel-tools`` package (>= 1.5) plus the CAMeL
    morphology database for ``pretrained()``.

    Example
    -------
    >>> from aranorm.lemmatization import CamelToolsLemmatizer
    >>> lem = CamelToolsLemmatizer()            # doctest: +SKIP
    >>> lem.lemmatize_words(["سوف", "نقرأ", "الكتب"])   # doctest: +SKIP
    """

    name = "camel"

    def __init__(self) -> None:
        # Fail fast when camel-tools is not installed; the (expensive)
        # MLEDisambiguator model itself is constructed lazily on first use.
        self._mle_cls = self._import_backend()
        self._disambiguator = None

    @staticmethod
    def _import_backend() -> Any:
        try:
            from camel_tools.disambig.mle import MLEDisambiguator
        except ImportError as error:  # pragma: no cover - depends on env
            raise ImportError(
                "The CAMeL Tools lemmatizer requires the 'camel-tools' package "
                "and its morphology database. Install the extra with "
                "'pip install aranorm[camel]' (or 'pip install camel-tools')."
            ) from error
        return MLEDisambiguator

    def _get_disambiguator(self) -> Any:
        if self._disambiguator is None:
            self._disambiguator = self._mle_cls.pretrained()
        return self._disambiguator

    def lemmatize_words(self, words: List[str]) -> List[str]:
        """Disambiguate *words* as one sentence and return each lemma."""
        disambig = self._get_disambiguator().disambiguate(list(words))
        lemmas: List[str] = []
        for entry in disambig:
            analyses = getattr(entry, "analyses", None) or []
            if not analyses:
                lemmas.append(words[len(lemmas)])
                continue
            lemmas.append(str(analyses[0].analysis["lemma"]))
        return lemmas

    def lemmatize(self, word: str) -> str:
        """Return the highest-likelihood lemma of a single *word*."""
        return self.lemmatize_words([word])[0]

    def lemmatize_detailed(self, word: str) -> LemmaResult:
        """Return lemma plus the raw disambiguation analyses for *word*."""
        disambig = self._get_disambiguator().disambiguate([word])
        analyses = disambig and (getattr(disambig[0], "analyses", None) or [])
        if not analyses:
            return LemmaResult(word=word, lemma=word, backend=self.name, raw=disambig)
        top = analyses[0].analysis
        return LemmaResult(
            word=word,
            lemma=str(top["lemma"]),
            backend=self.name,
            pos=str(top.get("pos", "")) or None,
            raw=disambig,
        )

    @staticmethod
    def is_available() -> bool:
        """``True`` when ``camel_tools.disambig.mle`` is importable."""
        try:
            from camel_tools.disambig.mle import MLEDisambiguator  # noqa: F401

            return True
        except Exception:  # pragma: no cover - environment dependent
            return False


# ── Farasa backend ───────────────────────────────────────────────────────────


class FarasaLemmatizer(BaseLemmatizer):
    """Farasa lemmatizer (QCRI) through the ``farasapy`` wrapper.

    The Farasa lemmatizer binaries are **not auto-downloadable**: download
    them from <https://farasa.qcri.org>, extract the JAR, and pass its path
    as ``binary_path``.  Java must be installed (Farasa runs as a JAR).

    Parameters
    ----------
    binary_path:
        Path to the locally-downloaded Farasa lemmatizer JAR file.
    interactive:
        Keep one long-lived Java process instead of spawning one per call
        (faster for many small calls).  Default ``False``.

    Example
    -------
    >>> from aranorm.lemmatization import FarasaLemmatizer
    >>> lem = FarasaLemmatizer(binary_path="/path/to/FarasaLemma.jar")  # doctest: +SKIP
    """

    name = "farasa"

    def __init__(self, binary_path: Optional[str] = None, interactive: bool = False) -> None:
        try:
            from farasa import FarasaLemmatizer as _FarasaLemmatizer
        except ImportError as error:  # pragma: no cover - depends on env
            raise ImportError(
                "The Farasa lemmatizer requires the 'farasapy' package. "
                "Install the extra with 'pip install aranorm[farasa]' "
                "(or 'pip install farasapy')."
            ) from error
        self._farasa = _FarasaLemmatizer(binary_path=binary_path, interactive=interactive)

    def lemmatize(self, word: str) -> str:
        """Return the Farasa lemma of a single *word*."""
        output = self._farasa.lemmatize(word)
        tokens = str(output).split()
        return tokens[0] if tokens else word

    def lemmatize_text(self, text: str) -> str:
        """Lemmatize a whole *text* in one Farasa call (faster than per word)."""
        return str(self._farasa.lemmatize(text))

    def lemmatize_detailed(self, word: str) -> LemmaResult:
        """Return a :class:`LemmaResult` for *word*."""
        return LemmaResult(word=word, lemma=self.lemmatize(word), backend=self.name)

    @staticmethod
    def is_available() -> bool:
        """``True`` when ``farasapy`` is importable."""
        try:
            from farasa import FarasaLemmatizer as _FarasaLemmatizer  # noqa: F401

            return True
        except Exception:  # pragma: no cover - environment dependent
            return False


# ── Registry & convenience API ───────────────────────────────────────────────

_LEMMATIZERS: Dict[str, Type[BaseLemmatizer]] = {
    "builtin": AraNormLemmatizer,
    "aranorm": AraNormLemmatizer,
    "alma": SinaToolsLemmatizer,
    "sinatools": SinaToolsLemmatizer,
    "camel": CamelToolsLemmatizer,
    "camel-tools": CamelToolsLemmatizer,
    "farasa": FarasaLemmatizer,
}


def available_lemmatizers() -> Dict[str, bool]:
    """Return ``{backend: installed}`` for every registered lemmatizer backend.

    Example
    -------
    >>> from aranorm.lemmatization import available_lemmatizers
    >>> available_lemmatizers()["builtin"]
    True
    """
    canonical = {"builtin": "builtin", "alma": "alma", "camel": "camel", "farasa": "farasa"}
    return {key: cls.is_available() for key, cls in _LEMMATIZERS.items() if key in canonical}


def get_lemmatizer(backend: str = "builtin", **kwargs: Any) -> BaseLemmatizer:
    """Construct the lemmatizer for *backend* (default ``"builtin"``).

    Aliases are accepted: ``"aranorm"`` → ``"builtin"``, ``"alma"`` →
    ``"sinatools"``, ``"camel-tools"`` → ``"camel"``.

    Raises
    ------
    ValueError
        When *backend* is not registered.
    ImportError
        When the backend's third-party dependency is missing.
    """
    cls = _LEMMATIZERS.get(backend)
    if cls is None:
        known = ", ".join(sorted(set(_LEMMATIZERS)))
        raise ValueError(f"unknown lemmatizer backend {backend!r}; choose one of: {known}")
    return cls(**kwargs)


def lemmatize(word: str, backend: str = "builtin", **kwargs: Any) -> str:
    """Lemmatize a single *word* (or whitespace-joined text) with *backend*.

    Example
    -------
    >>> from aranorm.lemmatization import lemmatize
    >>> lemmatize("يكتبون")
    'كتب'
    """
    lemmatizer = get_lemmatizer(backend, **kwargs)
    if " " in word:
        return lemmatizer.lemmatize_text(word)
    return lemmatizer.lemmatize(word)


def lemmatize_words(words: List[str], backend: str = "builtin", **kwargs: Any) -> List[str]:
    """Lemmatize a list of *words* with *backend* (default built-in).

    Example
    -------
    >>> from aranorm.lemmatization import lemmatize_words
    >>> lemmatize_words(["المدارس", "يكتبون", "كتاباً"])
    ['مدرسة', 'كتب', 'كتاب']
    """
    return get_lemmatizer(backend, **kwargs).lemmatize_words(list(words))


def lemmatize_detailed(word: str, backend: str = "builtin", **kwargs: Any) -> LemmaResult:
    """Lemmatize a single *word* and return a :class:`LemmaResult`."""
    return get_lemmatizer(backend, **kwargs).lemmatize_detailed(word)
