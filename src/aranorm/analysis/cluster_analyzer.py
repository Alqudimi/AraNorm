"""Vocabulary-based clustering over a collection of Arabic texts.

One engine answers the question every corpus-organization, topic-routing
and RAG-curation pipeline asks after deduplication: **which distinct
groups does this collection fall into?**  Given an iterable of texts the
engine partitions the whole collection into deterministic clusters — every
text is assigned (a text unlike everything else is honestly reported as
its own singleton cluster), each cluster reports its member indices, its
most characteristic shared terms and a short label, and the report ends
with actionable recommendations — fully deterministic, rule-based, no
models and no network.

Method (transparent and exact — no embeddings, no approximation):

1. Each text is tokenized with the shared
   :class:`~aranorm.utils.tokenizer.ArabicTokenizer` and every token is
   reduced to the same **canonical key** the duplicate detector, the
   word-frequency profiler and the search engine use (diacritics removal,
   hamza-variant folding, alef normalization, taa-marbuta -> heh,
   punctuation stripped with offsets re-anchored).  ``العِلْم`` and
   ``العلم`` therefore share one key.
2. **Stop words dropped by default**: function words (pronouns,
   prepositions, particles, relatives — the same registry the search
   engine consults) are removed from each token bag unless
   ``keep_stopwords=True``, so similarity measures content vocabulary,
   not function-word noise.
3. **Light prefix stripping for the vocabulary view**: the definite
   article and its attached prepositions fold away (``وال`` ``فال``
   ``بال`` ``كال`` ``لل`` ``ال`` -> stem, e.g. ``بالمباراة`` and
   ``المباراة`` share one vocabulary entry) so preposition attachments do
   not hide shared content words.  Bare single-letter prefixes are never
   stripped, so words like ``فريق`` or ``هدف`` keep their identity.
4. **Exact Jaccard over canonical word sets**: every pair is scored by
   true Jaccard similarity between the *unordered sets* of canonical
   content words.  This is deliberately different from the duplicate
   detector, which compares *ordered word shingles* (phrasing copies);
   vocabulary clustering groups texts that talk about the same subject
   even when every sentence is different.
5. **Union-find partitioning**: pairs scoring ``>= threshold`` are linked
   and grouped with a union-find (roots are index-minimal by
   construction, independent of union order).  Unlike the duplicate
   report, singleton groups are kept: a text that links to nothing is a
   one-member cluster, not an afterthought.

Determinism: links sort by descending score with ``(i, j)`` ascending
tie order, clusters sort by descending size with ascending representative
tie order, members are sorted and terms are ranked by descending total
frequency with alphabetical ties — the same corpus produces byte-identical
JSON in every process.

Validation contract: a single ``str`` is rejected (pass a one-element
list) and non-``str`` members raise
:class:`~aranorm.exceptions.InvalidTextError`, the same contract as
``dedupe()`` / ``batch()``.  ``threshold`` must be inside ``(0, 1]``.  An
empty iterable is valid and returns an empty report
(``texts_count == 0``, ``summary() == "Empty corpus."``).  Texts with no
canonical content words (pure punctuation / all-stop-word texts) become
singletons with an empty label.

Example
-------
>>> from aranorm.analysis.cluster_analyzer import ClusterAnalyzer
>>> analyzer = ClusterAnalyzer()
>>> report = analyzer.analyze([
...     "فاز الفريق بالمباراة النهائية بعد هدف رائع في المباراة",
...     "سجل الفريق هدفاً ثم حسم المباراة النهائية بالفوز",
...     "ارتفعت أسعار النفط في الأسواق العالمية هذا الأسبوع",
... ])
>>> report.texts_count
3
>>> report.clusters_count
2
>>> report.largest_cluster_size
2
>>> report.clusters[0].members
[0, 1]
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional

from aranorm.analysis.ngram_analyzer import _normalize_key, _STRIP_CHARS
from aranorm.core.stop_words_registry import StopWordsRegistry
from aranorm.exceptions import InvalidTextError
from aranorm.utils.tokenizer import ArabicTokenizer

__all__ = [
    "ClusterAnalyzer",
    "ClusterLink",
    "ClusterReport",
    "TextCluster",
]


# ── Data classes ─────────────────────────────────────────────────────────────


@dataclass
class ClusterLink:
    """One above-threshold similarity link between two texts.

    Attributes
    ----------
    i:
        Index of the first text (always ``< j``).
    j:
        Index of the second text.
    score:
        Exact Jaccard similarity between the two canonical content-word
        sets (1.0 for identical content vocabularies).
    shared_terms:
        The canonical terms the two texts share, sorted alphabetically.
    """

    i: int
    j: int
    score: float
    shared_terms: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Return a JSON-serializable representation."""
        return {
            "i": self.i,
            "j": self.j,
            "score": self.score,
            "shared_terms": list(self.shared_terms),
        }


@dataclass
class TextCluster:
    """One group of the partition — singletons included.

    Attributes
    ----------
    representative:
        Smallest member index — the natural "look here first" candidate.
    members:
        All member indices, sorted ascending (the representative first).
    size:
        Number of member texts (``1`` for singletons).
    terms:
        The cluster's most characteristic canonical terms, ranked by
        descending total frequency across members with alphabetical ties,
        capped at five.  For multi-member clusters these come from the
        shared content vocabulary; for singletons they are the text's own
        top content terms.
    label:
        ``", ".join(terms)`` — empty string for texts with no content
        words (pure punctuation / all-stop-word texts).
    """

    representative: int
    members: List[int]
    size: int
    terms: List[str] = field(default_factory=list)
    label: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """Return a JSON-serializable representation."""
        return {
            "representative": self.representative,
            "members": list(self.members),
            "size": self.size,
            "terms": list(self.terms),
            "label": self.label,
        }


@dataclass
class ClusterReport:
    """Full partition verdict over a collection of texts.

    Attributes
    ----------
    texts_count:
        Number of texts clustered.
    threshold:
        Jaccard similarity a pair needs to link (0 < t <= 1).
    keep_stopwords:
        Echoed parameter — whether stop words stayed in the vocabulary.
    clusters:
        The partition, best-organized first: descending size, ascending
        representative ties.  Singletons included.
    links:
        Above-threshold similarity links, best first (descending score,
        ``(i, j)`` ascending ties).
    clusters_count:
        ``len(clusters)`` — number of groups in the partition.
    clustered_texts:
        Number of texts in clusters of size >= 2.
    singleton_texts:
        ``texts_count - clustered_texts``.
    largest_cluster_size:
        Size of the biggest cluster (``0`` for an empty corpus).
    recommendations:
        Actionable advice derived from the aggregates, in fixed order.
    deterministic:
        Always ``True`` — documented contract for agents and CI consumers.
    """

    texts_count: int
    threshold: float
    keep_stopwords: bool = False
    clusters: List[TextCluster] = field(default_factory=list)
    links: List[ClusterLink] = field(default_factory=list)
    clusters_count: int = 0
    clustered_texts: int = 0
    singleton_texts: int = 0
    largest_cluster_size: int = 0
    recommendations: List[str] = field(default_factory=list)
    deterministic: bool = True

    def to_dict(self) -> Dict[str, Any]:
        """Return a JSON-serializable representation."""
        return {
            "texts_count": self.texts_count,
            "threshold": self.threshold,
            "keep_stopwords": self.keep_stopwords,
            "clusters": [cluster.to_dict() for cluster in self.clusters],
            "links": [link.to_dict() for link in self.links],
            "clusters_count": self.clusters_count,
            "clustered_texts": self.clustered_texts,
            "singleton_texts": self.singleton_texts,
            "largest_cluster_size": self.largest_cluster_size,
            "recommendations": list(self.recommendations),
            "deterministic": self.deterministic,
        }

    def to_json(self, indent: Optional[int] = 2, ensure_ascii: bool = False) -> str:
        """Return a JSON string of the report."""
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=ensure_ascii)

    def summary(self) -> str:
        """Return a human-readable one-line summary."""
        if self.texts_count == 0:
            return "Empty corpus."
        return (
            f"Cluster: {self.texts_count} text(s) into {self.clusters_count} "
            f"group(s) at threshold {self.threshold} — "
            f"{self.clustered_texts} grouped + {self.singleton_texts} singleton(s), "
            f"largest {self.largest_cluster_size}."
        )


class _UnionFind:
    """Tiny union-find with path compression (deterministic by construction)."""

    def __init__(self, size: int) -> None:
        self._parent = list(range(size))

    def find(self, x: int) -> int:
        while self._parent[x] != x:
            self._parent[x] = self._parent[self._parent[x]]
            x = self._parent[x]
        return x

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            # Always attach the larger root under the smaller one so the
            # final roots are index-minimal and independent of union order.
            if ra < rb:
                self._parent[rb] = ra
            else:
                self._parent[ra] = rb


_VOCAB_PREFIXES = ("وال", "فال", "بال", "كال", "لل", "ال")


class ClusterAnalyzer:
    """Vocabulary-based clustering engine over a collection of texts.

    The engine reduces every text to its canonical content-word set,
    links pairs whose Jaccard similarity reaches the threshold, groups the
    links with union-find and reports the full partition — every text
    assigned, singletons included.

    Example
    -------
    >>> from aranorm.analysis.cluster_analyzer import ClusterAnalyzer
    >>> report = ClusterAnalyzer().analyze(["القمر يضيء في السماء ليلاً", "القمر يضيء ليلاً في السماء"])
    >>> report.clusters_count
    1
    """

    def __init__(self) -> None:
        self._tokenizer = ArabicTokenizer()
        self._registry = StopWordsRegistry()

    # ── helpers ───────────────────────────────────────────────────────────

    @staticmethod
    def _vocab_key(key: str) -> str:
        """Fold the definite article and attached prepositions off *key*.

        Only the ``وال`` ``فال`` ``بال`` ``كال`` ``لل`` ``ال`` family is
        removed (repeatedly, while the remainder stays two characters or
        longer).  Bare single-letter prefixes are never stripped, so
        ``فريق`` and ``هدف`` keep their identity.
        """
        changed = True
        while changed and len(key) >= 3:
            changed = False
            for prefix in _VOCAB_PREFIXES:
                if key.startswith(prefix) and len(key) - len(prefix) >= 2:
                    key = key[len(prefix) :]
                    changed = True
                    break
        return key

    def _content_terms(self, text: str, keep_stopwords: bool) -> List[str]:
        """Return the canonical content-word keys of *text*."""
        keys: List[str] = []
        for tok in self._tokenizer.tokenize_detailed(text):
            surface = tok.text.strip(_STRIP_CHARS)
            if not surface:
                continue
            key = _normalize_key(surface)
            if not keep_stopwords and self._registry.is_stop(key):
                continue
            keys.append(self._vocab_key(key))
        return keys

    def _validate(self, texts: Iterable[str], threshold: float, keep_stopwords: bool) -> List[str]:
        if isinstance(texts, str):
            raise InvalidTextError("cluster() expects an iterable of str documents, got a single str")
        if not (0.0 < threshold <= 1.0):
            raise InvalidTextError("cluster() threshold must be inside (0, 1], got " + repr(threshold))
        if not isinstance(keep_stopwords, bool):
            raise InvalidTextError("cluster() keep_stopwords must be a bool")
        items = list(texts)
        for item in items:
            if not isinstance(item, str):
                raise InvalidTextError("cluster() expects str documents, got " + type(item).__name__)
        return items

    # ── public API ────────────────────────────────────────────────────────

    def analyze(
        self,
        texts: Iterable[str],
        *,
        threshold: float = 0.2,
        keep_stopwords: bool = False,
    ) -> ClusterReport:
        """Partition a collection of texts into deterministic clusters.

        Parameters
        ----------
        texts:
            Any iterable of ``str`` documents (list, generator, file
            lines).  An empty iterable is valid and yields an empty
            report.
        threshold:
            Jaccard similarity a pair needs to link (``0 < t <= 1``,
            default ``0.2``).  Raise it toward ``1.0`` to group only
            texts with (almost) identical content vocabularies; lower it
            to merge loosely related texts.
        keep_stopwords:
            Keep stop words in the vocabulary comparison (default
            ``False``).  Keeping them makes the clustering stricter
            because function words dilute the shared vocabulary.

        Returns
        -------
        ClusterReport
            The full partition with member indices, characteristic terms
            and labels, above-threshold links, aggregates and actionable
            ``recommendations``.  Carries ``to_dict()`` / ``to_json()`` /
            ``summary()``.

        Raises
        ------
        InvalidTextError
            If *texts* is a single ``str``, contains non-``str`` members,
            or *threshold* is out of range.
        """
        items = self._validate(texts, threshold, keep_stopwords)
        count = len(items)

        term_lists = [self._content_terms(text, keep_stopwords) for text in items]
        term_sets = [frozenset(terms) for terms in term_lists]

        links: List[ClusterLink] = []
        for i in range(count):
            for j in range(i + 1, count):
                set_a, set_b = term_sets[i], term_sets[j]
                if not set_a or not set_b:
                    continue
                shared = set_a & set_b
                union_size = len(set_a) + len(set_b) - len(shared)
                score = len(shared) / union_size
                if score >= threshold:
                    links.append(
                        ClusterLink(
                            i=i,
                            j=j,
                            score=score,
                            shared_terms=sorted(shared),
                        )
                    )

        # Canonical order: best score first, (i, j) ascending ties.
        links.sort(key=lambda link: (-link.score, link.i, link.j))

        # Union-find partition over the links — every text is assigned.
        uf = _UnionFind(count)
        for link in links:
            uf.union(link.i, link.j)
        groups: Dict[int, List[int]] = {}
        for idx in range(count):
            groups.setdefault(uf.find(idx), []).append(idx)

        clusters = [self._build_cluster(sorted(members), term_lists) for members in groups.values()]
        # Best-organized first: descending size, ascending representative ties.
        clusters.sort(key=lambda cluster: (-cluster.size, cluster.representative))

        clustered_texts = sum(cluster.size for cluster in clusters if cluster.size >= 2)
        largest = max((cluster.size for cluster in clusters), default=0)

        recommendations = self._recommendations(count, clusters, clustered_texts, largest)

        return ClusterReport(
            texts_count=count,
            threshold=threshold,
            keep_stopwords=keep_stopwords,
            clusters=clusters,
            links=links,
            clusters_count=len(clusters),
            clustered_texts=clustered_texts,
            singleton_texts=count - clustered_texts,
            largest_cluster_size=largest,
            recommendations=recommendations,
        )

    def _build_cluster(self, members: List[int], term_lists: List[List[str]]) -> TextCluster:
        """Build one :class:`TextCluster` with deterministic characteristic terms."""
        from collections import Counter

        counter: Counter = Counter()
        for member in members:
            counter.update(term_lists[member])

        if len(members) == 1:
            # Singleton: the text's own top content terms.
            ranked = sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))
            terms = [term for term, _ in ranked[:5]]
        else:
            # Multi-member: terms present in EVERY member first (the shared
            # vocabulary), ranked by total frequency, alphabetical ties.
            shared: set = set(term_lists[members[0]])
            for member in members[1:]:
                shared &= set(term_lists[member])
            ranked = sorted((term, freq) for term, freq in counter.items() if term in shared)
            ranked.sort(key=lambda kv: (-kv[1], kv[0]))
            terms = [term for term, _ in ranked[:5]]

        return TextCluster(
            representative=members[0],
            members=members,
            size=len(members),
            terms=terms,
            label=", ".join(terms),
        )

    def _recommendations(
        self,
        count: int,
        clusters: List[TextCluster],
        clustered_texts: int,
        largest: int,
    ) -> List[str]:
        """Fixed-order advice derived from the clustering aggregates."""
        if count == 0:
            return []
        advice: List[str] = []
        multi = [cluster for cluster in clusters if cluster.size >= 2]
        if multi:
            biggest = max(multi, key=lambda cluster: (-cluster.size, cluster.representative))
            advice.append(
                f"{len(multi)} multi-member cluster(s) cover {clustered_texts} of {count} "
                f"text(s) — route or index them by cluster for coherent retrieval."
            )
            if biggest.label:
                advice.append(
                    f"Largest cluster (#{biggest.representative}, {biggest.size} texts) " f"is about: {biggest.label}."
                )
        if count == 1:
            advice.append("A single text always forms one cluster — pass a larger collection.")
        elif not multi:
            advice.append(
                "No texts share enough content vocabulary at this threshold — "
                "lower --threshold or pass related documents to see groups form."
            )
        singletons = count - clustered_texts
        if singletons and multi:
            advice.append(
                f"{singletons} singleton(s) found no partner at this threshold — "
                "singletons are valid groups, not errors."
            )
        return advice
