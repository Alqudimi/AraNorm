"""Example 14: Comparing texts — similarity, diffs, and corpus analytics.

Demonstrates pairwise comparison, near-duplicate detection, token-level
diff reports, the similarity matrix, corpus-level statistics, custom
stop-word mining, and word-frequency profiling.
"""

from aranorm import ArabicNormalizationPipeline, PipelineConfig
from aranorm.analysis import (
    CorpusAnalyzer,
    CorpusStopWordsBuilder,
    TextComparator,
    TextDiffReport,
    TextSimilarityMatrix,
    WordFrequencyProfiler,
)

TEXT_A = "أنا أحب اللغة العربية وأدرسها كل يوم"
TEXT_B = "أنا أعشق اللغة العربية وأتعلمها باستمرار"

# ── 1. Pairwise similarity (Jaccard, cosine, content words) ────────────────────
comparator = TextComparator()
similarity = comparator.compare(TEXT_A, TEXT_B)
print("Pairwise comparison:")
print(f"  Overall:  {similarity.overall_similarity:.2f} ({similarity.verdict})")
print(f"  Jaccard:  {similarity.jaccard_similarity:.2f}   " f"Cosine: {similarity.cosine_similarity:.2f}")
print(f"  Content:  jaccard={similarity.content_jaccard:.2f} " f"cosine={similarity.content_cosine:.2f}")
print(f"  Shared:   {sorted(similarity.shared_content_words)}")
print(f"  Unique:   A={sorted(similarity.unique_to_a)} " f"B={sorted(similarity.unique_to_b)}")
print()

# ── 2. Ranking and near-duplicate detection ────────────────────────────────────
corpus = [
    "الاقتصاد ينمو بسرعة في المنطقة",
    "الاقتصاد ينمو بسرعة في المنطقة العربية",
    "التعليم أساس التقدم في أي دولة",
    "الاقتصاد ينمو بسرعة في المنطقة",  # exact duplicate of #0
]
top = comparator.rank_by_similarity(corpus[0], corpus[1:], top_n=2)
print("Best matches for text #0:")
for text, result in top:
    print(f"  {result.overall_similarity:.2f}  {text}")
duplicates = comparator.find_duplicates(corpus, threshold=0.75)
print(f"Near-duplicate pairs (≥0.75): {[(i, j) for i, j, _ in duplicates]}")
print()

# ── 3. Token-level diff report (before vs. after normalization) ────────────────
pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="deep"))
noisy = "أهـلاً وَسَهـلاً بِكُم! هاذا الامر مهم https://example.com"
result = pipeline.process(noisy)
diff = TextDiffReport.from_normalization(noisy, result)
print(
    f"Diff: {diff.unchanged_count} unchanged, {diff.changed_count} changed, "
    f"{diff.inserted_count} inserted, {diff.deleted_count} deleted "
    f"(ratio {diff.similarity_ratio:.2f})"
)
for operation in diff.diff:
    if operation.op != "equal":
        print(f"  {operation.op:8} {operation.before} → {operation.after}")
print()

# ── 4. Similarity matrix over a collection ─────────────────────────────────────
matrix = TextSimilarityMatrix().analyze(corpus).matrix
print("Similarity matrix:")
print("        " + "".join(f"    #{j}" for j in range(len(corpus))))
for i, row in enumerate(matrix):
    print(f"   #{i}   " + "".join(f"{score:5.2f}" for score in row))
print()

# ── 5. Corpus-level statistics ─────────────────────────────────────────────────
analyzer = CorpusAnalyzer()
stats = analyzer.analyze(corpus)
print(
    f"Corpus: {stats.document_count} docs, {stats.total_tokens} tokens, "
    f"stop-word ratio {stats.corpus_stop_word_ratio:.0%}"
)
print(f"  Top content words: {stats.top_content_words[:3]}")
overlap = analyzer.overlap_analysis(corpus)
print(f"  Most similar pair: {overlap.most_similar_pair} " f"(avg similarity {overlap.average_similarity:.2f})")
print()

# ── 6. Mining a custom stop-word list from the corpus ──────────────────────────
builder = CorpusStopWordsBuilder(min_doc_frequency=2, top_n=5)
mined = builder.build(corpus)
print(f"Mined stop words (in ≥2 docs): {sorted(mined.extracted_stop_words)}")
print()

# ── 7. Word-frequency profiling ────────────────────────────────────────────────
profile = WordFrequencyProfiler(top_n=4).profile(" ".join(corpus))
print(
    f"Frequency profile: {profile.total_tokens} tokens, "
    f"{profile.unique_types} types, TTR {profile.type_token_ratio:.2f}"
)
for entry in profile.frequency_table:
    print(f"  #{entry.rank} {entry.word:10} x{entry.count} " f"({entry.relative_frequency:.0%})")
