"""Exact & near-duplicate detection over a collection of Arabic texts.

One engine answers the question every RAG ingest, crawl-cleaning and
corpus-curation pipeline asks first: **which documents are duplicates of
each other?**  Given an iterable of texts the engine returns every
duplicate pair (exact or near), groups the duplicates into clusters with a
representative, and derives actionable recommendations — fully
deterministic, rule-based, no models and no network.

Method (transparent and exact — no sketches, no approximation):

1. Each text is tokenized with the shared
   :class:`~aranorm.utils.tokenizer.ArabicTokenizer` and every token is
   reduced to the same **canonical key** the word-frequency profiler and
   the n-gram engine use (diacritics removal, hamza-variant folding, alef
   normalization, taa-marbuta -> heh, punctuation stripped with offsets
   re-anchored).  ``العِلْم`` and ``العلْم`` and ``العلم`` therefore share
   one key — a vocalization-only "duplicate" is still an exact duplicate.
2. **Exact shortcut**: texts whose full canonical token sequences are
   identical score 1.0 without any shingle work (kind ``exact``).
3. **Exact Jaccard over word shingles**: every other candidate pair is
   scored by true Jaccard similarity over the sets of word *n*-shingles
   (default ``n = 3``) of the canonical keys.  Texts shorter than *n*
   tokens use their whole canonical token sequence as a single shingle, so
   short headlines are still comparable.
4. **Loss-free length pruning**: because ``|A ∩ B| <= min(|A|, |B|)``,
   ``Jaccard(A, B) <= min(|A|, |B|) / max(|A|, |B|)``.  Pairs whose shingle
   sets cannot possibly reach the threshold are skipped without ever
   computing an intersection — the reported pairs are identical to a
   brute-force all-pairs comparison, just faster on skewed corpora.
5. Pairs scoring ``>= threshold`` are emitted (``kind`` ``exact`` when the
   score is 1.0, otherwise ``near``) and grouped with a union-find into
   clusters; each cluster reports its smallest member index as the
   ``representative``.

Determinism: pairs sort by descending score with ``(i, j)`` ascending tie
order, clusters sort by representative index and members are sorted, so
the same corpus produces byte-identical JSON in every process.

Validation contract: a single ``str`` is rejected (pass a one-element
list) and non-``str`` members raise
:class:`~aranorm.exceptions.InvalidTextError`, the same contract as
``batch()`` / ``corpus()``.  ``threshold`` must be inside ``(0, 1]`` and
``ngram_size >= 1``.  An empty iterable is valid and returns an empty
report (``texts_count == 0``, ``summary() == "Empty corpus."``).
Texts with no canonical tokens (pure punctuation / whitespace) never match
anything — they cannot vote in a duplicate verdict.

Example
-------
>>> from aranorm.analysis.dedupe_analyzer import DedupeAnalyzer
>>> analyzer = DedupeAnalyzer()
>>> report = analyzer.analyze([
...     "العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة",
...     "العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة",
...     "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته",
... ])
>>> report.texts_count
3
>>> [ (pair.i, pair.j, pair.kind) for pair in report.pairs ]
[(0, 1, 'exact')]
>>> report.clusters[0].representative
0
>>> report.clusters[0].members
[0, 1]
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Sequence

from aranorm.analysis.ngram_analyzer import _normalize_key, _STRIP_CHARS
from aranorm.exceptions import InvalidTextError
from aranorm.utils.tokenizer import ArabicTokenizer

__all__ = [
    "DedupeAnalyzer",
    "DedupeCluster",
    "DedupeReport",
    "DuplicatePair",
]


# ── Data classes ─────────────────────────────────────────────────────────────


@dataclass
class DuplicatePair:
    """One duplicate pair at or above the threshold.

    Attributes
    ----------
    i:
        Index of the first text (always ``< j``).
    j:
        Index of the second text.
    score:
        Exact Jaccard similarity over canonical word shingles (1.0 for
        exact duplicates).
    kind:
        ``"exact"`` when ``score == 1.0`` (identical canonical token
        sequences), ``"near"`` otherwise.
    shared_shingles:
        Size of the shingle-set intersection behind the score.
    """

    i: int
    j: int
    score: float
    kind: str
    shared_shingles: int

    def to_dict(self) -> Dict[str, Any]:
        """Return a JSON-serializable representation."""
        return {
            "i": self.i,
            "j": self.j,
            "score": self.score,
            "kind": self.kind,
            "shared_shingles": self.shared_shingles,
        }


@dataclass
class DedupeCluster:
    """A union-find group of mutually duplicate texts.

    Attributes
    ----------
    representative:
        Smallest member index — the natural "keep this one" candidate.
    members:
        All member indices, sorted ascending (the representative first).
    size:
        Number of member texts.
    """

    representative: int
    members: List[int]
    size: int

    def to_dict(self) -> Dict[str, Any]:
        """Return a JSON-serializable representation."""
        return {
            "representative": self.representative,
            "members": list(self.members),
            "size": self.size,
        }


@dataclass
class DedupeReport:
    """Full duplicate verdict over a collection of texts.

    Attributes
    ----------
    texts_count:
        Number of texts compared.
    threshold:
        Similarity threshold that decided pair membership (0 < t <= 1).
    shingle_size:
        Word-shingle size *n* used for the Jaccard comparison.
    pairs:
        Duplicate pairs at/above the threshold, best first (descending
        score, ``(i, j)`` ascending ties).
    clusters:
        Union-find duplicate groups sorted by representative index.
    exact_duplicate_pairs:
        Pairs with ``score == 1.0`` (identical canonical content).
    near_duplicate_pairs:
        Pairs with ``threshold <= score < 1.0``.
    duplicate_texts:
        Number of texts belonging to a cluster of size >= 2 (redundant
        copies included).
    unique_texts:
        ``texts_count - duplicate_texts``.
    recommendations:
        Actionable advice derived from the aggregates, in fixed order.
    deterministic:
        Always ``True`` — documented contract for agents and CI consumers.
    """

    texts_count: int
    threshold: float
    shingle_size: int
    pairs: List[DuplicatePair] = field(default_factory=list)
    clusters: List[DedupeCluster] = field(default_factory=list)
    exact_duplicate_pairs: int = 0
    near_duplicate_pairs: int = 0
    duplicate_texts: int = 0
    unique_texts: int = 0
    recommendations: List[str] = field(default_factory=list)
    deterministic: bool = True

    def to_dict(self) -> Dict[str, Any]:
        """Return a JSON-serializable representation."""
        return {
            "texts_count": self.texts_count,
            "threshold": self.threshold,
            "shingle_size": self.shingle_size,
            "pairs": [pair.to_dict() for pair in self.pairs],
            "clusters": [cluster.to_dict() for cluster in self.clusters],
            "exact_duplicate_pairs": self.exact_duplicate_pairs,
            "near_duplicate_pairs": self.near_duplicate_pairs,
            "duplicate_texts": self.duplicate_texts,
            "unique_texts": self.unique_texts,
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
            f"Dedupe: {self.texts_count} text(s), "
            f"{self.exact_duplicate_pairs} exact + {self.near_duplicate_pairs} near "
            f"duplicate pair(s) at threshold {self.threshold}, "
            f"{len(self.clusters)} cluster(s), "
            f"{self.duplicate_texts} redundant text(s)."
        )


# ── Engine ───────────────────────────────────────────────────────────────────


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


class DedupeAnalyzer:
    """Exact & near-duplicate detection engine over a collection of texts.

    The engine scores every candidate pair by exact Jaccard similarity
    over canonical word shingles (with an identical-sequence exact
    shortcut and a loss-free length prune) and groups hits into clusters.

    Example
    -------
    >>> from aranorm.analysis.dedupe_analyzer import DedupeAnalyzer
    >>> report = DedupeAnalyzer().analyze(["مرحبا بالعالم الجميل", "مرحبا بالعالم الجميل"])
    >>> report.exact_duplicate_pairs
    1
    """

    def __init__(self) -> None:
        self._tokenizer = ArabicTokenizer()

    # ── helpers ───────────────────────────────────────────────────────────

    def _canonical_tokens(self, text: str) -> List[str]:
        """Return the canonical keys of *text* (punctuation tokens dropped)."""
        keys: List[str] = []
        for tok in self._tokenizer.tokenize_detailed(text):
            surface = tok.text.strip(_STRIP_CHARS)
            if surface:
                keys.append(_normalize_key(surface))
        return keys

    def _shingles(self, keys: Sequence[str], n: int) -> frozenset:
        """Word *n*-shingles over canonical keys; short texts use one whole-sequence shingle."""
        if not keys:
            return frozenset()
        if len(keys) <= n:
            return frozenset({" ".join(keys)})
        return frozenset(" ".join(keys[k : k + n]) for k in range(len(keys) - n + 1))

    def _validate(self, texts: Iterable[str], threshold: float, ngram_size: int) -> List[str]:
        if isinstance(texts, str):
            raise InvalidTextError("dedupe() expects an iterable of str documents, got a single str")
        if not (0.0 < threshold <= 1.0):
            raise InvalidTextError("dedupe() threshold must be inside (0, 1], got " + repr(threshold))
        if ngram_size < 1:
            raise InvalidTextError("dedupe() ngram_size must be >= 1, got " + str(ngram_size))
        items = list(texts)
        for item in items:
            if not isinstance(item, str):
                raise InvalidTextError("dedupe() expects str documents, got " + type(item).__name__)
        return items

    # ── public API ────────────────────────────────────────────────────────

    def analyze(
        self,
        texts: Iterable[str],
        *,
        threshold: float = 0.85,
        ngram_size: int = 3,
    ) -> DedupeReport:
        """Compare every pair of texts and report exact & near duplicates.

        Parameters
        ----------
        texts:
            Any iterable of ``str`` documents (list, generator, file
            lines).  An empty iterable is valid and yields an empty
            report.
        threshold:
            Jaccard similarity a pair needs to be reported (``0 < t <= 1``).
            ``1.0`` reports only exact duplicates.
        ngram_size:
            Word-shingle size for the comparison (``>= 1``).  Texts with
            fewer canonical tokens than this are compared through their
            whole canonical token sequence.

        Returns
        -------
        DedupeReport
            Pairs, clusters, exact/near counts, redundancy aggregates and
            actionable ``recommendations``.  Carries ``to_dict()`` /
            ``to_json()`` / ``summary()``.

        Raises
        ------
        InvalidTextError
            If *texts* is a single ``str``, contains non-``str`` members,
            or *threshold* / *ngram_size* are out of range.
        """
        items = self._validate(texts, threshold, ngram_size)
        count = len(items)

        keys_list = [self._canonical_tokens(text) for text in items]
        shingle_sets = [self._shingles(keys, ngram_size) for keys in keys_list]
        signatures = [tuple(keys) for keys in keys_list]

        pairs: List[DuplicatePair] = []
        for i in range(count):
            for j in range(i + 1, count):
                # Exact shortcut: identical canonical token sequences.
                if signatures[i] == signatures[j]:
                    if not signatures[i]:
                        # Pure punctuation / whitespace texts never match.
                        continue
                    pairs.append(DuplicatePair(i=i, j=j, score=1.0, kind="exact", shared_shingles=len(shingle_sets[i])))
                    continue
                set_a, set_b = shingle_sets[i], shingle_sets[j]
                if not set_a or not set_b:
                    continue
                # Loss-free length prune: Jaccard <= min/max < threshold.
                smaller, larger = (set_a, set_b) if len(set_a) <= len(set_b) else (set_b, set_a)
                if len(smaller) / len(larger) < threshold:
                    continue
                shared = len(smaller & larger)
                union_size = len(set_a) + len(set_b) - shared
                score = shared / union_size
                if score >= threshold:
                    pairs.append(
                        DuplicatePair(
                            i=i,
                            j=j,
                            score=score,
                            kind="exact" if score == 1.0 else "near",
                            shared_shingles=shared,
                        )
                    )

        # Canonical order: best score first, (i, j) ascending ties.
        pairs.sort(key=lambda p: (-p.score, p.i, p.j))
        exact_pairs = sum(1 for p in pairs if p.kind == "exact")
        near_pairs = len(pairs) - exact_pairs

        # Union-find clustering over the reported pairs.
        uf = _UnionFind(count)
        for pair in pairs:
            uf.union(pair.i, pair.j)
        groups: Dict[int, List[int]] = {}
        for idx in range(count):
            groups.setdefault(uf.find(idx), []).append(idx)
        clusters = [
            DedupeCluster(representative=members[0], members=sorted(members), size=len(members))
            for members in sorted(groups.values(), key=lambda m: m[0])
            if len(members) >= 2
        ]
        duplicate_texts = sum(cluster.size for cluster in clusters)

        recommendations = self._recommendations(count, exact_pairs, near_pairs, clusters, duplicate_texts)

        return DedupeReport(
            texts_count=count,
            threshold=threshold,
            shingle_size=ngram_size,
            pairs=pairs,
            clusters=clusters,
            exact_duplicate_pairs=exact_pairs,
            near_duplicate_pairs=near_pairs,
            duplicate_texts=duplicate_texts,
            unique_texts=count - duplicate_texts,
            recommendations=recommendations,
        )

    def _recommendations(
        self,
        count: int,
        exact_pairs: int,
        near_pairs: int,
        clusters: List[DedupeCluster],
        duplicate_texts: int,
    ) -> List[str]:
        """Fixed-order advice derived from the duplicate aggregates."""
        if count == 0:
            return []
        advice: List[str] = []
        if exact_pairs:
            advice.append(f"Remove {exact_pairs} exact duplicate pair(s) — keep one copy of each identical text.")
        if near_pairs:
            advice.append(
                f"Review {near_pairs} near-duplicate pair(s); merge or drop redundant variants before ingesting."
            )
        if clusters:
            advice.append(
                f"{len(clusters)} cluster(s) hold {duplicate_texts} of {count} texts "
                "— deduplicate before indexing to save embedding cost and retrieval noise."
            )
        if not advice:
            advice.append("No duplicates detected at this threshold — the corpus is clean.")
        return advice
