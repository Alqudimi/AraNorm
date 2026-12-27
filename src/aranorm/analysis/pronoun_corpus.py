"""Corpus-wide attached-pronoun aggregation (since 1.70.0).

One engine that answers, in a single pass, the question every editor,
style desk and narrative analyst asks about an incoming Arabic
collection: **which documents carry attached-pronoun texture (and how
much), which documents read pronoun-free, which grammatical roles and
which attached forms dominate the corpus voice, and where should a
voice / audience review start?**

The engine reuses the exact clitic analyzer the library has always
exposed — :func:`~aranorm.analysis.pronoun_analyzer.analyze_pronouns`
with its offset-true attached-pronoun mentions, role statistics and
density labels — with zero drift: the per-document verdicts inside the
report agree field-for-field with ``pronouns(t)`` for every document it
measures (the measurement surface transfers: the offset-true mentions —
``text[mention.start:mention.end] == mention.text`` — the per-document
``pronoun_count``, ``token_count``, ``pronoun_ratio``, the engine's own
``label`` and the per-role ``by_role`` counts).  The full per-token
decomposition table stays available on the single-text surface
(``pronouns(t).tokens``); the corpus report carries the mention-level
evidence the corpus decisions need.

On top of the per-document evidence the engine adds the corpus
aggregates the single-text surface never computed as one report: the
corpus-wide ``total_pronouns`` over ``docs_with_pronouns``, the mean
``pronoun_ratio`` with its population spread over the documents with
evidence, the length-weighted corpus density
``corpus_pronoun_density`` over ``total_words``, the aggregated
``role_distribution`` ranked count-descending with lexicographic ties,
the ``dominant_pronouns`` table of distinct attached forms ranked by
corpus-wide occurrence, the most-pronoun-rich / least-pronoun-rich
triage entry points, and the honest evidenced / unevidenced split —
the gate is engine-native: the clitic engine yields its zero defaults
on blank documents (empty or whitespace-only), so they are covered by
``unevidenced``, while every non-blank document IS measured — a
``pronoun_count`` of zero is a real zero reading (a pronoun-free
document), never a default.

Everything is **rule-based and fully deterministic**: no models, no
network, no randomness.  Documents keep input order and the same
corpus produces byte-identical JSON in every process.

Example
-------
>>> from aranorm.analysis.pronoun_corpus import analyze_corpus_pronouns
>>> report = analyze_corpus_pronouns(
...     ["كتب الطالب مقالته وذكر كتابهم.", "العلم نور والعمل ثمرة النجاح."]
... )
>>> report.texts_count
2
>>> report.evidenced
2
>>> report.total_pronouns
2
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Tuple

from aranorm.analysis.pronoun_analyzer import PronounMention, analyze_pronouns
from aranorm.exceptions import InvalidTextError

#: The dominant-forms cap (occurrence-ranked).
PRONOUNS_REPORT_LIMIT = 10

#: The per-document "pronoun-heavy" routing gate — a document carrying
#: 3+ attached pronouns reads pronoun-heavy and routes to the
#: audience / narrative-voice review first.
PRONOUN_RICH_DOC_THRESHOLD = 3


@dataclass
class PronounDoc:
    """Per-document attached-pronoun verdict inside a :class:`PronounsCorpusReport`.

    Carries every :func:`~aranorm.analysis.pronoun_analyzer.analyze_pronouns`
    measurement field — the offset-true attached-pronoun mentions
    (``text[mention.start:mention.end] == mention.text``), the
    per-document ``pronoun_count``, ``token_count``, ``pronoun_ratio``,
    the engine's own density ``label`` and the per-role ``by_role``
    counts.  Every carried field agrees field-for-field with
    ``pronouns(t)`` for every document it measures.
    """

    index: int  # position of the document in the input
    mentions: List[PronounMention]
    pronoun_count: int
    token_count: int
    pronoun_ratio: float
    label: str
    by_role: Dict[str, int]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "mentions": [m.to_dict() for m in self.mentions],
            "pronoun_count": self.pronoun_count,
            "token_count": self.token_count,
            "pronoun_ratio": round(self.pronoun_ratio, 4),
            "label": self.label,
            "by_role": dict(self.by_role),
        }

    def headline(self) -> str:
        """A one-token headline for CLI listings: the first matched
        attached pronoun's word form, else ``"-"``.  Deterministic."""
        if self.mentions:
            return self.mentions[0].text
        return "-"

    def carries_pronouns(self) -> bool:
        """True when the document carries at least one attached
        pronoun — evidence-backed texture, not a default."""
        return self.pronoun_count > 0

    def pronoun_rich(self) -> bool:
        """True when the document reads pronoun-rich on the engine's
        own density label (``ratio >= 0.15``)."""
        return self.label == "pronoun-rich"


@dataclass
class PronounsCorpusReport:
    """Corpus-wide attached-pronoun report (since 1.70.0).

    Attributes
    ----------
    texts_count:
        Number of documents in the input.
    documents:
        One :class:`PronounDoc` per input document, in input order
        (zero drift with ``pronouns(t)`` for every carried field).
    evidenced:
        Non-blank documents — the engine measures every one of them; a
        ``pronoun_count`` of zero is a real zero reading.
    unevidenced:
        Documents without pronoun evidence — empty or whitespace-only,
        reported as *without pronoun evidence*, never a measurement.
    total_pronouns:
        Sum of ``pronoun_count`` over the documents with evidence.
    docs_with_pronouns:
        Documents with evidence that carry at least one attached
        pronoun.
    mean_pronoun_ratio:
        Mean per-document ``pronoun_ratio`` over the documents **with
        evidence**; the unevidenced are excluded.  An all-unevidenced
        corpus yields ``0.0``.
    pronoun_ratio_std:
        Population standard deviation of the per-document pronoun
        ratios over the documents with evidence.
    total_words:
        Sum of ``token_count`` over the documents with evidence.
    corpus_pronoun_density:
        ``total_pronouns / total_words`` — the length-weighted
        counterpart of the per-document ``pronoun_ratio``; ``0.0``
        when the evidenced corpus carries no words.
    role_distribution:
        The aggregated per-role counts (the engine's grammatical role
        vocabulary) over the documents with evidence, ranked
        count-descending with lexicographic ties.  Empty when no
        document carries an attached pronoun.
    dominant_pronouns:
        The distinct attached-pronoun forms aggregated across the
        documents with evidence, ranked by corpus-wide occurrence as
        ``{"pronoun": form, "occurrences": n}`` entries; ties resolve
        to the lexicographically earlier form; capped at
        :data:`PRONOUNS_REPORT_LIMIT` entries.  Empty when no document
        carries an attached pronoun.
    most_pronoun_rich:
        Index of the evidenced document with the **highest**
        ``pronoun_count`` — the one a voice / audience review pays off
        on first (``None`` when no document carries evidence); ties
        resolve to the earlier index.
    least_pronoun_rich:
        Index of the evidenced document with the **lowest**
        ``pronoun_count`` (``None`` when no document carries
        evidence); ties resolve to the earlier index.
    pronoun_rich_docs:
        Count of evidenced documents whose engine density label reads
        ``"pronoun-rich"`` (``ratio >= 0.15``).
    recommendations:
        Deterministic, actionable next steps.
    """

    texts_count: int
    documents: List[PronounDoc] = field(default_factory=list)
    evidenced: int = 0
    unevidenced: int = 0
    total_pronouns: int = 0
    docs_with_pronouns: int = 0
    mean_pronoun_ratio: float = 0.0
    pronoun_ratio_std: float = 0.0
    total_words: int = 0
    corpus_pronoun_density: float = 0.0
    role_distribution: Dict[str, int] = field(default_factory=dict)
    dominant_pronouns: List[Dict[str, Any]] = field(default_factory=list)
    most_pronoun_rich: Optional[int] = None
    least_pronoun_rich: Optional[int] = None
    pronoun_rich_docs: int = 0
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "texts_count": self.texts_count,
            "documents": [d.to_dict() for d in self.documents],
            "evidenced": self.evidenced,
            "unevidenced": self.unevidenced,
            "total_pronouns": self.total_pronouns,
            "docs_with_pronouns": self.docs_with_pronouns,
            "mean_pronoun_ratio": self.mean_pronoun_ratio,
            "pronoun_ratio_std": self.pronoun_ratio_std,
            "total_words": self.total_words,
            "corpus_pronoun_density": self.corpus_pronoun_density,
            "role_distribution": dict(self.role_distribution),
            "dominant_pronouns": [dict(e) for e in self.dominant_pronouns],
            "most_pronoun_rich": self.most_pronoun_rich,
            "least_pronoun_rich": self.least_pronoun_rich,
            "pronoun_rich_docs": self.pronoun_rich_docs,
            "recommendations": list(self.recommendations),
        }

    def to_json(self, *, indent: Optional[int] = 2) -> str:
        import json

        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)

    def summary(self) -> str:
        if self.texts_count == 0:
            return "Empty corpus."
        if self.evidenced == 0:
            return f"Pronouns: {self.texts_count} text(s) — 0 with pronoun " f"evidence + {self.unevidenced} without."
        return (
            f"Pronouns: {self.texts_count} text(s) — {self.evidenced} with "
            f"pronoun evidence + {self.unevidenced} without; "
            f"{self.total_pronouns} attached pronoun(s) over "
            f"{self.docs_with_pronouns} document(s); mean ratio "
            f"{self.mean_pronoun_ratio:.4f}; most pronoun-rich at index "
            f"{self.most_pronoun_rich}."
        )


class PronounsCorpusAnalyzer:
    """Corpus-wide attached-pronoun detection over the clitic engine (since 1.70.0).

    Runs the exact default clitic engine over every document (zero
    drift with :func:`pronouns`), then aggregates the per-document
    verdicts into a corpus report: the corpus-wide ``total_pronouns``
    over ``docs_with_pronouns``, the mean ``pronoun_ratio`` with its
    population spread over the documents with evidence, the
    length-weighted ``corpus_pronoun_density``, the aggregated
    ``role_distribution``, the ``dominant_pronouns`` table of distinct
    attached forms, the most-pronoun-rich / least-pronoun-rich triage
    entry points with the earlier-index tie rule, the count of
    pronoun-rich documents on the engine's own label, and the honest
    evidenced / unevidenced split — a blank document is reported as
    *without pronoun evidence*, never a measurement.  Fully
    deterministic: the same corpus produces byte-identical JSON in
    every process.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.
    """

    def analyze(self, texts: Iterable[str]) -> PronounsCorpusReport:
        if isinstance(texts, str):
            raise InvalidTextError(
                "PronounsCorpusAnalyzer.analyze() expects an iterable of str documents, got a single str"
            )
        corpus = list(texts)
        for i, text in enumerate(corpus):
            if not isinstance(text, str):
                raise InvalidTextError(f"document at index {i} is {type(text).__name__}, expected str")

        results = [analyze_pronouns(text) for text in corpus]

        documents = [
            PronounDoc(
                index=i,
                mentions=list(r.attached_pronouns),
                pronoun_count=r.pronoun_count,
                token_count=r.token_count,
                pronoun_ratio=r.pronoun_ratio,
                label=r.label,
                by_role=dict(r.by_role),
            )
            for i, r in enumerate(results)
        ]

        # Evidence gate: the engine yields its zero defaults on blank
        # documents — empty or whitespace-only.  Every non-blank
        # document IS measured: a pronoun_count of zero is a real zero
        # reading (a pronoun-free document), never a default.
        evidential_indices = [i for i, text in enumerate(corpus) if text.strip()]
        evidenced = len(evidential_indices)
        unevidenced = len(documents) - evidenced

        total_pronouns = sum(documents[idx].pronoun_count for idx in evidential_indices)
        docs_with_pronouns = sum(1 for idx in evidential_indices if documents[idx].pronoun_count > 0)

        ratio_values = [documents[idx].pronoun_ratio for idx in evidential_indices]

        def _mean_and_std(values: List[float]) -> Tuple[float, float]:
            if not values:
                return 0.0, 0.0
            mean = sum(values) / len(values)
            variance = (sum((v - mean) ** 2 for v in values) / len(values)) if len(values) > 1 else 0.0
            return mean, variance**0.5

        mean_pronoun_ratio, pronoun_ratio_std = _mean_and_std(ratio_values)

        total_words = sum(documents[idx].token_count for idx in evidential_indices)
        corpus_pronoun_density = (total_pronouns / total_words) if total_words else 0.0

        # Roles aggregated count-first with lexicographic ties for
        # cross-process determinism.  Zero entries are dropped.
        role_counts: Dict[str, int] = {}
        for idx in evidential_indices:
            for role, count in documents[idx].by_role.items():
                role_counts[role] = role_counts.get(role, 0) + count
        role_distribution = {
            role: count for role, count in sorted(role_counts.items(), key=lambda kv: (-kv[1], kv[0])) if count > 0
        }

        # Dominant attached forms aggregated by corpus-wide occurrence;
        # ties resolve to the lexicographically earlier form.
        form_counts: Dict[str, int] = {}
        for idx in evidential_indices:
            for mention in documents[idx].mentions:
                form_counts[mention.pronoun] = form_counts.get(mention.pronoun, 0) + 1
        dominant_pronouns: List[Dict[str, Any]] = [
            {"pronoun": form, "occurrences": count}
            for form, count in sorted(form_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:PRONOUNS_REPORT_LIMIT]
        ]

        most_pronoun_rich: Optional[int] = None
        least_pronoun_rich: Optional[int] = None
        if evidential_indices:
            count_max = -1
            count_min = 2**31  # beyond any real pronoun count
            for idx in evidential_indices:  # input order → earlier index wins ties
                count = documents[idx].pronoun_count
                if count > count_max:
                    count_max, most_pronoun_rich = count, idx
                if count < count_min:
                    count_min, least_pronoun_rich = count, idx

        pronoun_rich_docs = sum(1 for idx in evidential_indices if documents[idx].pronoun_rich())

        recommendations: List[str] = []
        if corpus and evidenced == 0:
            recommendations.append(
                "No pronoun evidence in any document — the texts may be empty or whitespace-only; "
                "verify with pronouns() on individual documents."
            )
        elif unevidenced > 0:
            recommendations.append(
                f"{unevidenced} document(s) carry no pronoun evidence — review them " "individually with pronouns()."
            )
        if (
            evidenced > 0
            and most_pronoun_rich is not None
            and len(documents) > 1
            and documents[most_pronoun_rich].pronoun_count >= PRONOUN_RICH_DOC_THRESHOLD
        ):
            doc = documents[most_pronoun_rich]
            recommendations.append(
                f"Document at index {most_pronoun_rich} is the most pronoun-rich ({doc.pronoun_count} attached "
                "pronoun(s)) — route it to the audience / narrative-voice review first: its mentions carry the offsets."
            )
        if evidenced > 0 and len(documents) > 1 and role_distribution:
            top_role, top_count = next(iter(role_distribution.items()))
            recommendations.append(
                f"The corpus leans on '{top_role}' ({top_count} occurrence(s)) — "
                "route the voice / point-of-view audit there first."
            )
        if evidenced > 0 and len(documents) > 1 and dominant_pronouns:
            top_form = dominant_pronouns[0]["pronoun"]
            top_form_count = dominant_pronouns[0]["occurrences"]
            if top_form_count >= 2:
                recommendations.append(
                    f"The attached form '{top_form}' occurs {top_form_count} time(s) across the corpus — "
                    "if it is a recurring voice marker, decide an editorial policy before re-ingesting."
                )
        if evidenced > 0 and len(documents) > 1 and total_pronouns == 0:
            recommendations.append(
                "The corpus carries no attached pronouns — a pronoun-free collection confirmed; keep "
                "pronouns() in the pipeline for future intakes."
            )
        if evidenced > 0 and len(documents) > 1 and total_pronouns > 0 and mean_pronoun_ratio < 0.05:
            recommendations.append(
                "The corpus reads pronoun-sparse (mean ratio < 0.05) — descriptive / report-style prose; "
                "if dialogue or narrative voice is expected, audit with pronouns() per document."
            )
        if evidenced > 0 and len(documents) > 1 and pronoun_rich_docs >= 2:
            recommendations.append(
                f"{pronoun_rich_docs} document(s) read pronoun-rich (ratio >= 0.15) — check audience "
                "fit and readability before publication."
            )

        return PronounsCorpusReport(
            texts_count=len(corpus),
            documents=documents,
            evidenced=evidenced,
            unevidenced=unevidenced,
            total_pronouns=total_pronouns,
            docs_with_pronouns=docs_with_pronouns,
            mean_pronoun_ratio=round(mean_pronoun_ratio, 4),
            pronoun_ratio_std=round(pronoun_ratio_std, 4),
            total_words=total_words,
            corpus_pronoun_density=round(corpus_pronoun_density, 4),
            role_distribution=role_distribution,
            dominant_pronouns=dominant_pronouns,
            most_pronoun_rich=most_pronoun_rich,
            least_pronoun_rich=least_pronoun_rich,
            pronoun_rich_docs=pronoun_rich_docs,
            recommendations=recommendations,
        )


def analyze_corpus_pronouns(texts: Iterable[str]) -> PronounsCorpusReport:
    """One-call corpus attached pronouns — thin wrapper over :class:`PronounsCorpusAnalyzer`.

    Example
    -------
    >>> report = analyze_corpus_pronouns(
    ...     ["كتب الطالب مقالته وذكر كتابهم.", "العلم نور والعمل ثمرة النجاح."]
    ... )
    >>> report.texts_count
    2
    >>> report.unevidenced
    0
    """
    return PronounsCorpusAnalyzer().analyze(texts)


__all__ = [
    "PRONOUN_RICH_DOC_THRESHOLD",
    "PRONOUNS_REPORT_LIMIT",
    "PronounsCorpusAnalyzer",
    "PronounsCorpusReport",
    "PronounDoc",
    "analyze_corpus_pronouns",
]
