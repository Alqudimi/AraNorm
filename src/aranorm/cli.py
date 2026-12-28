"""AraNorm command-line interface.

Usage examples::

    # Normalize a single text
    aranorm normalize "شلونك حبيبي؟"

    # Normalize with a specific preset
    aranorm normalize --preset deep "مَرْحَبًا"

    # Process a file (one text per line)
    aranorm normalize --file input.txt --output output.txt

    # Show stop-word stats for a text
    aranorm stopwords "أنا سعيد جداً اليوم"

    # Show library version and stats
    aranorm info

    # Analyze a text
    aranorm analyze "النص الذي تريد تحليله"

    # Identify dialect
    aranorm dialect "شلونك وايد زين"

    # Extract keywords
    aranorm keywords "الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات المتعاقبة"

    # Compare two texts for similarity
    aranorm compare "أنا أحب العربية" "أنا أعشق اللغة العربية"

    # Pairwise similarity matrix over a text collection
    aranorm similar "العلم يبني صاحبه" "العلم يبني صاحبه" "الذهب يلمع بثمنه"

    # Token-level diff between two texts
    aranorm diff "أنا سعيد جداً بالنجاح" "أنا فرحان بالنجاح"

    # Tokenize text
    aranorm tokenize "أهلاً بكم. كيف حالكم؟"

    # Analyze sentiment
    aranorm sentiment "هذا المنتج رائع جداً وممتاز"
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Iterator, List, Optional

from aranorm.exceptions import ConfigurationError

# ── Input helpers ───────────────────────────────────────────────────────────────


def _iter_nonempty_lines(path: str) -> Iterator[str]:
    """Yield non-empty UTF-8 lines without materializing the input file."""
    with open(path, encoding="utf-8") as stream:
        for line in stream:
            value = line.rstrip("\n")
            if value.strip():
                yield value


def _count_nonempty_lines(path: str) -> int:
    """Count non-empty UTF-8 lines using a bounded-memory scan."""
    return sum(1 for _ in _iter_nonempty_lines(path))


# ── Sub-command handlers ───────────────────────────────────────────────────────


def _cmd_normalize(args: argparse.Namespace) -> int:
    """Handle the ``normalize`` sub-command."""
    from aranorm import ArabicNormalizationPipeline, BatchRetryPolicy, PipelineConfig, StopWordsConfig

    sw_config = None
    if args.stop_words:
        sw_config = StopWordsConfig(mode="remove", scope=args.sw_scope or "universal")

    config = PipelineConfig(
        preset=args.preset,
        dialect_target=args.dialect_target,
        remove_diacritics=not args.keep_diacritics,
        clean_urls=not args.keep_urls,
        clean_emojis=args.clean_emojis,
        stop_words_config=sw_config,
        emit_steps_trace=getattr(args, "emit_steps_trace", False),
    )
    pipeline = ArabicNormalizationPipeline(config)

    texts: List[str] = []

    if args.text:
        texts = [args.text]
    elif args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                texts = [line.rstrip("\n") for line in fh if line.strip()]
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    else:
        # Read from stdin
        texts = [line.rstrip("\n") for line in sys.stdin if line.strip()]

    n_workers = getattr(args, "workers", 1) or 1
    retry_report = None
    if getattr(args, "retry", False):
        retry_report = pipeline.process_batch_retry(
            texts,
            retry_policy=BatchRetryPolicy(
                max_retries=args.max_retries,
                batch_size=args.batch_size,
                n_workers=n_workers,
            ),
        )
        results = retry_report.results
    else:
        results = pipeline.process_batch(texts, n_workers=n_workers)

    out = sys.stdout
    if args.output:
        try:
            out = open(args.output, "w", encoding="utf-8")  # noqa: WPS515
        except OSError as exc:
            print(f"Error: cannot write to {args.output}: {exc}", file=sys.stderr)
            return 1

    try:
        if args.json:
            output_data = []
            for r in results:
                entry: dict = {
                    "original": r.original_text,
                    "normalized": r.normalized_text,
                    "dialect": r.dialect,
                    "dialect_confidence": r.dialect_confidence,
                }
                if r.stop_words_removed is not None:
                    entry["stop_words_removed"] = r.stop_words_removed
                if getattr(args, "emit_steps_trace", False):
                    entry["steps_trace"] = list(r.steps_trace or [])
                output_data.append(entry)
            if retry_report is not None:
                payload = {
                    "results": output_data,
                    "retry": retry_report.to_dict(),
                    "schema_version": "1.0",
                }
                json.dump(payload, out, ensure_ascii=False, indent=2)
            else:
                json.dump(output_data, out, ensure_ascii=False, indent=2)
            out.write("\n")
        else:
            for r in results:
                out.write(r.normalized_text + "\n")
    finally:
        if args.output:
            out.close()

    if retry_report is not None and retry_report.failed_indices:
        print(
            f"Error: {len(retry_report.failed_indices)} item(s) failed after retries.",
            file=sys.stderr,
        )
        return 2
    return 0


def _cmd_stopwords(args: argparse.Namespace) -> int:
    """Handle the ``stopwords`` sub-command."""
    from aranorm import ArabicNormalizationPipeline, PipelineConfig, StopWordsConfig

    config = PipelineConfig(
        stop_words_config=StopWordsConfig(
            mode=args.mode,
            scope=args.scope,
        )
    )
    pipeline = ArabicNormalizationPipeline(config)
    result = pipeline.process(args.text)

    if args.json:
        data = {
            "original": result.original_text,
            "processed": result.stop_words_removed,
            "stop_words_found": sorted(result.stop_words_found or []),
            "stats": result.stop_words_stats,
        }
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(f"Original  : {result.original_text}")
        print(f"Cleaned   : {result.stop_words_removed}")
        print(f"Stop words: {', '.join(sorted(result.stop_words_found or []))}")
        stats = result.stop_words_stats or {}
        print(
            f"Count     : {stats.get('count', 0)} / {stats.get('total_tokens', 0)} "
            f"({stats.get('percentage', 0.0):.1f}%)"
        )
    return 0


def _cmd_analyze(args: argparse.Namespace) -> int:
    """Handle the ``analyze`` sub-command."""
    from aranorm.utils.text_stats import compute_stats

    stats = compute_stats(args.text)
    if args.json:
        data = {
            "word_count": stats.word_count,
            "arabic_word_count": stats.arabic_word_count,
            "sentence_count": stats.sentence_count,
            "avg_word_length": stats.avg_word_length,
            "avg_sentence_length": stats.avg_sentence_length,
            "vocabulary_size": stats.vocabulary_size,
            "type_token_ratio": stats.type_token_ratio,
            "arabic_ratio": stats.arabic_ratio,
            "diacritic_ratio": stats.diacritic_ratio,
            "readability_score": stats.readability_score,
            "readability_label": stats.readability_label,
            "top_words": stats.top_words,
        }
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(f"Word count         : {stats.word_count}")
        print(f"Arabic words       : {stats.arabic_word_count}")
        print(f"Sentences          : {stats.sentence_count}")
        print(f"Avg word length    : {stats.avg_word_length}")
        print(f"Avg sentence len   : {stats.avg_sentence_length}")
        print(f"Vocabulary size    : {stats.vocabulary_size}")
        print(f"Type-token ratio   : {stats.type_token_ratio}")
        print(f"Arabic ratio       : {stats.arabic_ratio:.2%}")
        print(f"Readability        : {stats.readability_label} ({stats.readability_score:.0f}/100)")
        if stats.top_words:
            print("\nTop words:")
            for word, count in stats.top_words[:10]:
                print(f"  {word}: {count}")
    return 0


def _cmd_info(args: argparse.Namespace) -> int:
    """Handle the ``info`` sub-command."""
    from aranorm import __version__
    from aranorm.core.stop_words_registry import StopWordsRegistry

    reg = StopWordsRegistry()
    stats = reg.get_stats()

    if args.json:
        data = {"version": __version__, "stop_words": stats}
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(f"AraNorm v{__version__}")
        print("\nStop-words registry:")
        for key, count in sorted(stats.items()):
            print(f"  {key:<20}: {count:>5}")
    return 0


def _cmd_dialect(args: argparse.Namespace) -> int:
    """Handle the ``dialect`` sub-command."""
    from aranorm.dialect_id import dialect as _dialect_call
    from aranorm.exceptions import ConfigurationError, IntegrationUnavailableError

    supported = None
    if args.supported:
        supported = [part.strip() for part in args.supported.split(",") if part.strip()]
    try:
        result = _dialect_call(args.text, supported=supported, use_camel_tools=args.camel)
    except (ConfigurationError, IntegrationUnavailableError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(result.to_json(indent=2))
    else:
        print(f"Dialect    : {result.dialect_label}")
        print(f"Confidence : {result.confidence_score:.0%}")
        print(f"Is MSA     : {'Yes' if result.is_msa else 'No'}")
    return 0


def _cmd_keywords(args: argparse.Namespace) -> int:
    """Handle the ``keywords`` sub-command."""
    from aranorm.insights import keywords as _keywords_call

    texts: List[str] = []
    if args.text:
        texts = [args.text]
    elif args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                texts = [line.rstrip("\n") for line in fh if line.strip()]
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    else:
        texts = [line.rstrip("\n") for line in sys.stdin if line.strip()]

    results = [_keywords_call(t, top_n=args.top_n) for t in texts]

    if args.json:
        output_data = [
            {
                "text_preview": r.original_text[:80],
                "keywords": r.top_keywords,
                "keyword_count": r.keyword_count,
                "coverage_ratio": r.coverage_ratio,
            }
            for r in results
        ]
        print(json.dumps(output_data, ensure_ascii=False, indent=2))
    else:
        for r in results:
            preview = r.original_text[:60] + ("…" if len(r.original_text) > 60 else "")
            print(f"Text    : {preview}")
            print(f"Keywords: {', '.join(r.top_keywords)}")
            print()
    return 0


def _cmd_compare(args: argparse.Namespace) -> int:
    """Handle the ``compare`` sub-command."""
    from aranorm.analysis.text_comparator import TextComparator

    comparator = TextComparator()
    result = comparator.compare(args.text_a, args.text_b)

    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Text A    : {args.text_a[:60]}")
        print(f"Text B    : {args.text_b[:60]}")
        print(f"Verdict   : {result.verdict}")
        print(f"Overall   : {result.overall_similarity:.0%}")
        print(f"Jaccard   : {result.jaccard_similarity:.0%}")
        print(f"Content   : {result.content_jaccard:.0%}")
        if result.shared_content_words:
            print(f"Shared KW : {', '.join(sorted(result.shared_content_words)[:10])}")
    return 0


def _cmd_similar(args: argparse.Namespace) -> int:
    """Handle the ``similar`` sub-command — pairwise similarity matrix."""
    from aranorm.corpus import matrix as _matrix_surface

    texts: List[str] = list(args.texts)
    for path in args.files or []:
        try:
            texts.extend(_iter_nonempty_lines(path))
        except FileNotFoundError:
            print(f"Error: file not found: {path}", file=sys.stderr)
            return 1
    if not texts:
        texts = [line.strip() for line in sys.stdin.read().splitlines() if line.strip()]
    if len(texts) < 2:
        print(f"Error: need at least 2 texts (got {len(texts)})", file=sys.stderr)
        return 1

    result = _matrix_surface(texts, score_key=args.score)

    if args.json:
        payload = result.to_dict()
        payload["texts"] = texts
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    closest = result.find_closest_pairs(threshold=args.threshold, top_n=args.top)
    print(f"Texts            : {result.text_count}")
    print(f"Pairs compared   : {result.pair_count}")
    print(f"Duplicate pairs  : {len(result.duplicate_pairs)}")
    for pair in result.duplicate_pairs[:10]:
        print(f"  - #{pair.index_a} ⬌ #{pair.index_b} (identical)")
    if closest:
        best = closest[0]
        print(f"Closest pair     : #{best.index_a} ⬌ #{best.index_b} — {best.similarity:.0%} ({best.verdict})")
    print(f"Ranked pairs (top {args.top}, threshold {args.threshold:g}):")
    for rank, pair in enumerate(closest, start=1):
        print(f"  {rank}. #{pair.index_a} ⬌ #{pair.index_b} : {pair.similarity:.4f} ({pair.verdict})")
    if args.matrix:
        print("Matrix (0-1):")
        for index, row in enumerate(result.matrix):
            cells = "  ".join(f"{value:.4f}" for value in row)
            print(f"  #{index}: {cells}")
    return 0


def _cmd_diff(args: argparse.Namespace) -> int:
    """Handle the ``diff`` sub-command — token-level diff of two texts."""
    from aranorm.corpus import diff as _diff_surface

    source: Optional[str] = args.source
    target: Optional[str] = args.target
    if args.files:
        try:
            with open(args.files[0], encoding="utf-8") as fh:
                source = fh.read().rstrip("\n")
            with open(args.files[1], encoding="utf-8") as fh:
                target = fh.read().rstrip("\n")
        except FileNotFoundError as error:
            print(f"Error: file not found: {error.filename}", file=sys.stderr)
            return 1
    if not source and not target:
        stdin_value = sys.stdin.read()
        first_line, _, rest = stdin_value.partition("\n")
        source = first_line.strip()
        target = rest.strip()
    if not source or not target:
        print("Error: diff needs exactly two texts (source and target)", file=sys.stderr)
        return 1

    result = _diff_surface(source, target)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
        return 0

    print(f"Identical        : {'yes' if result.is_identical else 'no'}")
    print(f"Similarity ratio : {result.similarity_ratio:.4f}")
    print(f"Tokens (src/tgt) : {len(result.tokens_source)} / {len(result.tokens_target)}")
    print(f"Inserted         : {result.inserted_count}")
    print(f"Deleted          : {result.deleted_count}")
    print(f"Replaced         : {result.changed_count}")
    print(f"Unchanged        : {result.unchanged_count}")
    edits = [operation for operation in result.diff if operation.op != "equal"]
    if edits:
        print("Edits            :")
        for operation in edits:
            before = " ".join(operation.before) or "∅"
            after = " ".join(operation.after) or "∅"
            print(f"  - {operation.op}: [{before}] → [{after}]")
    else:
        print("No token changes.")
    return 0


def _cmd_tokenize(args: argparse.Namespace) -> int:
    """Handle the ``tokenize`` sub-command."""
    from aranorm.utils.tokenizer import ArabicTokenizer

    tokenizer = ArabicTokenizer(
        split_clitics=args.split_clitics,
        keep_punctuation=args.keep_punctuation,
    )

    texts: List[str] = []
    if args.text:
        texts = [args.text]
    elif args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                texts = [fh.read()]
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    else:
        texts = [sys.stdin.read()]

    for text in texts:
        if args.sentences:
            sentences = tokenizer.split_sentences(text)
            if args.json:
                data = [{"index": s.index, "text": s.text} for s in sentences]
                print(json.dumps(data, ensure_ascii=False, indent=2))
            else:
                for s in sentences:
                    print(f"[{s.index}] {s.text}")
        else:
            tokens = tokenizer.tokenize(text)
            if args.json:
                print(json.dumps(tokens, ensure_ascii=False, indent=2))
            else:
                print(" | ".join(tokens))
    return 0


def _cmd_sentences(args: argparse.Namespace) -> int:
    """Handle the ``sentences`` sub-command (offset-addressable segmentation, since 1.30.0)."""
    from aranorm.tokenization import sentences as _sentences

    if args.text:
        text = args.text
    elif args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read()
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    else:
        text = sys.stdin.read()

    result = _sentences(text, with_tokens=args.with_tokens)
    if args.json:
        print(result.to_json())
        return 0

    if not result.count:
        print("No sentences found.")
        return 0
    for span in result.sentences:
        print(f"[{span.index}] {span.start}-{span.end}: {span.text}")
        if args.with_tokens:
            pieces = [t.text for t in span.tokens]
            if pieces:
                print(f"    tokens: {' | '.join(pieces)}")
    return 0


def _cmd_sentiment(args: argparse.Namespace) -> int:
    """Handle the ``sentiment`` sub-command."""
    from aranorm.insights import sentiment as _sentiment_call

    texts: List[str] = []
    if args.text:
        texts = [args.text]
    elif args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                texts = [line.rstrip("\n") for line in fh if line.strip()]
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    else:
        texts = [line.rstrip("\n") for line in sys.stdin if line.strip()]

    results = [_sentiment_call(t) for t in texts]

    if args.json:
        output_data = [r.to_dict() for r in results]
        print(json.dumps(output_data, ensure_ascii=False, indent=2))
    else:
        for t, r in zip(texts, results):
            preview = t[:60] + ("…" if len(t) > 60 else "")
            label_icon = {"positive": "✓ Positive", "negative": "✗ Negative", "neutral": "– Neutral"}
            print(f"Text      : {preview}")
            print(f"Sentiment : {label_icon.get(r.label, r.label)}")
            print(f"Score     : {r.score:+.3f}  (confidence {r.confidence:.0%})")
            if r.positive_words:
                print(f"Positive  : {', '.join(r.positive_words[:5])}")
            if r.negative_words:
                print(f"Negative  : {', '.join(r.negative_words[:5])}")
            print()
    return 0


def _cmd_version(args: argparse.Namespace) -> int:
    """Handle the ``version`` sub-command."""
    from aranorm import __version__

    if args.json:
        print(
            json.dumps(
                {
                    "schema_version": "1",
                    "package": "aranorm",
                    "version": __version__,
                },
                ensure_ascii=False,
                sort_keys=True,
            )
        )
    else:
        print(f"aranorm {__version__}")
    return 0


def _cmd_describe(args: argparse.Namespace) -> int:
    """Handle the ``describe`` sub-command."""
    from aranorm import ArabicNormalizationPipeline, PipelineConfig

    pipeline = ArabicNormalizationPipeline(PipelineConfig(preset=args.preset))
    description = pipeline.describe_operational()
    if args.json:
        print(json.dumps(description, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        print(f"Pipeline: {description['pipeline_class']}")
        print(f"Schema version: {description['schema_version']}")
        print(f"Preset: {description['config']['preset']}")
        print(f"Config fingerprint: {description['config_fingerprint']}")
    return 0


def _cmd_capabilities(args: argparse.Namespace) -> int:
    """Handle the ``capabilities`` sub-command — the machine-readable manifest."""
    from aranorm.capabilities import MANIFEST_SCHEMA_VERSION, capabilities as build_manifest

    manifest = build_manifest()
    if args.json:
        print(json.dumps(manifest.to_dict(), ensure_ascii=False, indent=2, sort_keys=True))
        return 0

    lib = manifest.library
    counts = manifest.counts
    print(f"AraNorm {lib['version']} — capability manifest (schema {MANIFEST_SCHEMA_VERSION})")
    print(f"License: {lib['license']} | Python {lib['python_requires']} | PyPI: {lib['pypi']}")
    print(
        "Counts : {exports} public exports, {commands} CLI commands, {oneshots} one-shot analyzers, "
        "{stages} pipeline stages, {presets} presets, "
        "{lem} lemmatization backend(s), {stem} stemming backend(s)".format(
            exports=counts["public_exports"],
            commands=counts["cli_commands"],
            oneshots=counts["one_shot_analysis_functions"],
            stages=counts["pipeline_stages"],
            presets=counts["presets"],
            lem=counts["lemmatization_backends_available"],
            stem=counts["stemming_backends_available"],
        )
    )
    print()
    print(f"CLI commands ({counts['cli_commands']}):")
    for entry in manifest.cli:
        print(f"  {entry.name:<14} — {entry.summary}")
    print()
    print(f"One-shot analysis ({counts['one_shot_analysis_functions']}):")
    for entry in manifest.one_shot_analysis:
        print(f"  {entry.name:<26} — {entry.summary}")
    print()
    print("Pipeline stages : " + ", ".join(stage.name for stage in manifest.pipeline_stages))
    print("Presets         : " + ", ".join(preset.name for preset in manifest.presets))
    print("AI resources    : llms.txt, llms-full.txt, docs/ai-assistants.md (URLs in --json)")
    return 0


def _cmd_plugins(args: argparse.Namespace) -> int:
    """Handle the ``plugins`` sub-command."""
    from aranorm.core import ProcessorRegistry

    registry = ProcessorRegistry()
    report = registry.discover_report(group=args.group, strict=args.strict)

    if args.json:
        payload = report.to_dict()
        payload["schema_version"] = "1"
        print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        status = "ok" if report.ok else "degraded"
        print(f"Plugin group : {report.group}")
        print(f"Status       : {status}")
        print(f"Discovered   : {', '.join(report.discovered) or '<none>'}")
        if report.failures:
            print("Failures:")
            for failure in report.failures:
                print(f"  {failure.name}: {failure.error_type}: {failure.message}")
    return 0


def _cmd_readability(args: argparse.Namespace) -> int:
    """Handle the ``readability`` sub-command."""
    from aranorm.assessment import readability as _readability_call

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read()
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    r = _readability_call(text)
    if args.json:
        print(
            json.dumps(
                {
                    "score": r.score,
                    "label": r.readability_label,
                    "avg_sentence_length": r.avg_sentence_length,
                    "avg_word_length": r.avg_word_length,
                    "long_word_ratio": r.long_word_ratio,
                    "complexity_marker_count": r.complexity_marker_count,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(f"Readability   : {r.readability_label} ({r.score:.1f}/100)")
        print(f"Avg sent len  : {r.avg_sentence_length:.1f} words")
        print(f"Avg word len  : {r.avg_word_length:.1f} chars")
        print(f"Long word %   : {r.long_word_ratio:.0%}")
        print(f"Complexity    : {r.complexity_marker_count} markers")
    return 0


def _cmd_summarize(args: argparse.Namespace) -> int:
    """Handle the ``summarize`` sub-command."""
    from aranorm.summarize import summarize as _summarize

    text = args.text
    if not text:
        if args.file:
            try:
                with open(args.file, encoding="utf-8") as fh:
                    text = fh.read()
            except FileNotFoundError:
                print(f"Error: file not found: {args.file}", file=sys.stderr)
                return 1
        else:
            text = sys.stdin.read()
    if not text.strip():
        print("Error: no text provided.", file=sys.stderr)
        return 1
    max_sentences = args.max_sentences if args.ratio is None else None
    try:
        r = _summarize(text, ratio=args.ratio if args.ratio is not None else 0.3, max_sentences=max_sentences)
    except ConfigurationError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    if args.json:
        print(
            json.dumps(
                {
                    "summary": r.summary_text,
                    "original_sentences": r.original_sentence_count,
                    "summary_sentences": r.summary_sentence_count,
                    "compression_ratio": r.compression_ratio,
                    "top_keywords": r.top_keywords,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(
            f"Compression : {r.original_sentence_count} → {r.summary_sentence_count} sentences "
            f"({r.compression_ratio:.0%})"
        )
        print(f"Keywords    : {', '.join(r.top_keywords[:5])}")
        print(f"\nSummary:\n{r.summary_text}")
    return 0


def _cmd_detect(args: argparse.Namespace) -> int:
    """Handle the ``detect`` sub-command."""
    from aranorm.utils.language_detector import LanguageDetector

    detector = LanguageDetector()
    r = detector.detect_detailed(args.text)
    if args.json:
        print(
            json.dumps(
                {
                    "label": r.label,
                    "arabic_ratio": r.arabic_ratio,
                    "latin_ratio": r.latin_ratio,
                    "arabizi_score": r.arabizi_score,
                    "is_arabic": r.label == "arabic",
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(f"Label     : {r.label}")
        print(f"Arabic    : {r.arabic_ratio:.0%}")
        print(f"Latin     : {r.latin_ratio:.0%}")
        print(f"Arabizi   : {r.arabizi_score:.2f}")
    return 0


def _cmd_batch(args: argparse.Namespace) -> int:
    """Handle the ``batch`` sub-command — bulk normalize with export."""
    from aranorm import ArabicNormalizationPipeline, BatchRetryPolicy, PipelineConfig
    from aranorm.utils.exporters import BatchExporter, StreamingBatchExporter
    from aranorm.utils.progress import (
        ConsoleProgressCallback,
        ProgressCallback,
        TqdmProgressCallback,
    )

    values: Optional[List[str]] = None
    try:
        if args.stream:
            stream_texts = _iter_nonempty_lines(args.file)
            total = _count_nonempty_lines(args.file)
        else:
            values = list(_iter_nonempty_lines(args.file))
            total = len(values)
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if total == 0:
        print("Error: input file is empty.", file=sys.stderr)
        return 1

    pipeline = ArabicNormalizationPipeline(
        PipelineConfig(preset=args.preset, emit_steps_trace=getattr(args, "emit_steps_trace", False))
    )

    callback: Optional[ProgressCallback] = None
    if args.progress:
        try:
            callback = TqdmProgressCallback()
        except ImportError:
            callback = ConsoleProgressCallback(total=total or 0)

    on_error = None
    if args.skip_errors:

        def _skip_error(index: int, text: str, exc: Exception) -> Optional[str]:
            print(f"Warning: skipped item {index}: {exc}", file=sys.stderr)
            return None

        on_error = _skip_error

    if args.stream:
        if getattr(args, "retry", False):
            print("Error: --retry cannot be combined with --stream.", file=sys.stderr)
            return 2
        stream_results = pipeline.process_iter(
            stream_texts,
            batch_size=args.batch_size,
            n_workers=args.workers,
            on_error=on_error,
            progress_callback=callback,
            total=total,
        )
        stream_exporter = StreamingBatchExporter()
        target = args.output or sys.stdout
        count = stream_exporter.write(stream_results, target, format=args.format)
        if args.output:
            print(f"Wrote {count} results to {args.output}")
        return 0

    assert values is not None
    retry_report = None
    if getattr(args, "retry", False):
        retry_report = pipeline.process_batch_retry(
            values,
            retry_policy=BatchRetryPolicy(
                max_retries=args.max_retries,
                batch_size=args.batch_size,
                n_workers=args.workers,
            ),
            on_error=on_error,
            progress_callback=callback,
        )
        results = retry_report.results
    else:
        results = pipeline.process_batch(
            values,
            batch_size=args.batch_size,
            n_workers=args.workers,
            on_error=on_error,
            progress_callback=callback,
        )

    fields = None
    if getattr(args, "emit_steps_trace", False) and args.format != "jsonl":
        fields = [
            "original_text",
            "normalized_text",
            "dialect",
            "dialect_confidence",
            "applied_steps",
            "stop_words_removed",
            "stop_words_found",
            "steps_trace",
        ]
    batch_exporter = BatchExporter(results, fields=fields)
    if args.format == "csv":
        content = batch_exporter.to_csv_string()
    elif args.format == "json":
        content = batch_exporter.to_json_string()
    else:
        content = batch_exporter.to_jsonl_string()

    if args.output:
        encoding = "utf-8-sig" if args.format == "csv" else "utf-8"
        with open(args.output, "w", encoding=encoding) as fh:
            fh.write(content)
        print(f"Wrote {len(results)} results to {args.output}")
    else:
        sys.stdout.write(content)
    if retry_report is not None and retry_report.failed_indices:
        print(
            f"Error: {len(retry_report.failed_indices)} item(s) failed after retries.",
            file=sys.stderr,
        )
        return 2
    return 0


def _cmd_corpus(args: argparse.Namespace) -> int:
    """Handle the ``corpus`` sub-command — corpus-level analysis."""
    from aranorm.corpus import corpus as _corpus_surface

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: corpus file is empty.", file=sys.stderr)
        return 1

    r = _corpus_surface(docs)

    if args.json:
        print(
            json.dumps(
                {
                    "document_count": r.document_count,
                    "corpus_stop_word_ratio": r.corpus_stop_word_ratio,
                    "lexical_diversity": r.lexical_diversity,
                    "top_content_words": [{"word": w, "count": c} for w, c in r.top_content_words[: args.top_n]],
                    "top_stop_words": [{"word": w, "count": c} for w, c in r.top_stop_words[:10]],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(f"Documents          : {r.document_count}")
        print(f"Stop-word ratio    : {r.corpus_stop_word_ratio:.1%}")
        print(f"Lexical diversity  : {r.lexical_diversity:.4f}")
        print(f"\nTop {args.top_n} content words:")
        for word, count in r.top_content_words[: args.top_n]:
            print(f"  {word}: {count}")
        print("\nTop stop words:")
        for word, count in r.top_stop_words[:5]:
            print(f"  {word}: {count}")
    return 0


def _cmd_overlap(args: argparse.Namespace) -> int:
    """Handle the ``overlap`` sub-command — pairwise overlap & distinctiveness."""
    from aranorm.corpus import overlap

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if len(docs) < 2:
        print("Error: need at least 2 documents (one per line).", file=sys.stderr)
        return 1

    result = overlap(docs)

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.document_count}")
    print(f"Average overlap  : {result.average_similarity:.4f}")
    if result.most_similar_pair:
        mi, mj, mscore = result.most_similar_pair
        print(f"Most similar     : #{mi} ⬌ #{mj} : {mscore:.4f}")
    if result.least_similar_pair:
        li, lj, lscore = result.least_similar_pair
        print(f"Least similar    : #{li} ⬌ #{lj} : {lscore:.4f}")
    print("Overlap matrix   :")
    for key in sorted(result.overlap_matrix, key=lambda k: tuple(int(part) for part in k.split(","))):
        print(f"  {key} : {result.overlap_matrix[key]:.4f}")
    print("Distinctiveness  :")
    for doc in result.distinctiveness:
        unique = ", ".join(doc.only_in_this_document[:8]) or "∅"
        suffix = " …" if len(doc.only_in_this_document) > 8 else ""
        print(f"  #{doc.index}: {doc.distinctiveness:.4f} (unique: {unique}{suffix})")
    return 0


def _cmd_dedupe(args: argparse.Namespace) -> int:
    """Handle the ``dedupe`` sub-command — exact & near-duplicate detection."""
    from aranorm.dedupe import dedupe

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = dedupe(docs, threshold=args.threshold, ngram_size=args.shingles)
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.texts_count}")
    print(f"Threshold        : {result.threshold} (word {result.shingle_size}-shingles)")
    print(f"Duplicate pairs  : {result.exact_duplicate_pairs} exact + " f"{result.near_duplicate_pairs} near")
    if result.pairs:
        print("Pairs            :")
        for pair in result.pairs[:10]:
            print(f"  #{pair.i} <-> #{pair.j} : score {pair.score:.4f} ({pair.kind})")
    if result.clusters:
        print("Clusters         :")
        for cluster in result.clusters[:10]:
            members = ", ".join(f"#{m}" for m in cluster.members)
            print(f"  keep #{cluster.representative} — members: {members}")
    print(f"Redundant texts  : {result.duplicate_texts} of {result.texts_count}")
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_search(args: argparse.Namespace) -> int:
    """Handle the ``search`` sub-command — BM25 ranking of a corpus against a query."""
    from aranorm.search import search

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = search(
            docs,
            args.query,
            top_n=args.top_n,
            k1=args.k1,
            b=args.b,
            include_stopwords=args.keep_stopwords,
        )
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.texts_count}")
    print(f"Query            : {result.query}")
    terms = ", ".join(result.query_terms) if result.query_terms else "(none)"
    print(f"Query terms      : {terms}")
    print(f"Parameters       : top_n {result.top_n}, k1 {result.k1}, b {result.b}")
    print(f"Matched documents: {result.matched_docs} of {result.texts_count}")
    if result.hits:
        print("Hits             :")
        for hit in result.hits:
            print(f"  #{hit.index} : score {hit.score:.4f} ({hit.term_count} term(s))")
            print(f"      matched: {', '.join(hit.matched_terms)}")
            snippet = hit.snippet
            print(f"      snippet: {snippet}")
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_cluster(args: argparse.Namespace) -> int:
    """Handle the ``cluster`` sub-command — vocabulary-based corpus clustering."""
    from aranorm.cluster import cluster

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = cluster(docs, threshold=args.threshold, keep_stopwords=args.keep_stopwords)
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.texts_count}")
    print(f"Threshold        : {result.threshold}")
    print(
        f"Clusters         : {result.clusters_count} ({result.clustered_texts} grouped + "
        f"{result.singleton_texts} singleton(s), largest {result.largest_cluster_size})"
    )
    if result.links:
        print("Links            :")
        for link in result.links[:10]:
            print(f"  #{link.i} <-> #{link.j} : score {link.score:.4f}")
    print("Groups           :")
    for cluster_item in result.clusters[:10]:
        members = ", ".join(f"#{m}" for m in cluster_item.members)
        label = cluster_item.label if cluster_item.label else "(no content words)"
        print(f"  keep #{cluster_item.representative} — members: {members} — {label}")
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_topicsreport(args: argparse.Namespace) -> int:
    """Handle the ``topicsreport`` sub-command — corpus-wide topic classification."""
    from aranorm.corpus_topics import corpus_topics

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = corpus_topics(docs)
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.texts_count}")
    print(f"Dominant topic   : {result.dominant_topic} ({result.dominant_count} doc(s))")
    print(f"Classified       : {result.classified} + {result.unclassified} without topic evidence")
    print("Distribution     :")
    for topic, count in result.distribution.items():
        print(f"  {topic:<12}: {count}")
    print("Documents        :")
    for doc in result.documents[:10]:
        top = ", ".join(doc.top_topics)
        print(
            f"  #{doc.index} — {doc.primary_topic:<12} score {doc.primary_score:.2f} "
            f"confidence {doc.confidence:.2f} top: {top}"
        )
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_sentimentreport(args: argparse.Namespace) -> int:
    """Handle the ``sentimentreport`` sub-command — corpus-wide sentiment."""
    from aranorm.corpus_sentiment import corpus_sentiment

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = corpus_sentiment(docs)
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.texts_count}")
    print(f"Dominant label   : {result.dominant_label} ({result.dominant_count} doc(s))")
    print(f"Mean score       : {result.mean_score:+.4f}")
    most_pos = f"#{result.most_positive}" if result.most_positive is not None else "-"
    most_neg = f"#{result.most_negative}" if result.most_negative is not None else "-"
    print(f"Triage entry     : most positive {most_pos}, most negative {most_neg}")
    print(f"Toned            : {result.toned} + {result.toneless} without tone evidence")
    print("Label counts     :")
    for label, count in result.label_counts.items():
        print(f"  {label:<12}: {count}")
    print("Documents        :")
    for doc in result.documents[:10]:
        ev = ", ".join(doc.positive_words + doc.negative_words)
        print(
            f"  #{doc.index} — {doc.label:<10} score {doc.score:+.2f} confidence {doc.confidence:.2f}"
            + (f" evidence: {ev}" if ev else "")
        )
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_emotionsreport(args: argparse.Namespace) -> int:
    """Handle the ``emotionsreport`` sub-command — corpus-wide emotions."""
    from aranorm.corpus_emotions import corpus_emotions

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = corpus_emotions(docs)
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.texts_count}")
    print(f"Dominant emotion : {result.dominant_emotion} ({result.dominant_count} doc(s))")
    most_emo = f"#{result.most_emotional}" if result.most_emotional is not None else "-"
    print(f"Triage entry     : most emotional {most_emo}")
    print(f"Emotional        : {result.emotional} + {result.unevidenced} without emotion evidence")
    print("Emotion totals   :")
    for bucket, count in result.emotion_counts.items():
        print(f"  {bucket:<10}: {count}")
    print("Documents        :")
    for doc in result.documents[:10]:
        evidence = ", ".join(word for words in doc.matched_words.values() for word in words)
        print(
            f"  #{doc.index} — {doc.dominant_emotion:<10} matches {doc.total_matches} confidence {doc.confidence:.2f}"
            + (f" evidence: {evidence}" if evidence else "")
        )
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_entitiesreport(args: argparse.Namespace) -> int:
    """Handle the ``entitiesreport`` sub-command — corpus-wide entities."""
    from aranorm.corpus_entities import corpus_entities

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = corpus_entities(docs)
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.texts_count}")
    print(f"Dominant type    : {result.dominant_type} ({result.dominant_type_count} mention(s))")
    richest = f"#{result.most_entities}" if result.most_entities is not None else "-"
    print(f"Triage entry     : most entities {richest}")
    print(f"Evidenced        : {result.evidenced} + {result.unevidenced} without entity evidence")
    print("Type totals      :")
    for entity_type, count in result.type_counts.items():
        print(f"  {entity_type:<12}: {count}")
    print("Top entities     :")
    for entry in result.top_entities[:10]:
        print(f"  {entry['text']:<30} [{entry['entity_type']}] x{entry['count']} docs: {entry['documents']}")
    print("Documents        :")
    for doc in result.documents[:10]:
        spans = ", ".join(f"{s['text']} [{s['entity_type']}]" for s in doc.entities)
        print(f"  #{doc.index} — {doc.entity_count} entity(ies)" + (f": {spans}" if spans else ""))
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_readabilityreport(args: argparse.Namespace) -> int:
    """Handle the ``readabilityreport`` sub-command — corpus-wide readability."""
    from aranorm.corpus_readability import corpus_readability

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = corpus_readability(docs)
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.texts_count}")
    print(f"Dominant label   : {result.dominant_label} ({result.dominant_count} doc(s))")
    print(f"Mean score       : {result.mean_score:.2f} (std {result.score_std:.2f})")
    easiest = f"#{result.easiest}" if result.easiest is not None else "-"
    hardest = f"#{result.hardest}" if result.hardest is not None else "-"
    print(f"Triage entry     : easiest {easiest} / hardest {hardest}")
    print(f"Evidenced        : {result.evidenced} + {result.unevidenced} without readability evidence")
    print("Label totals     :")
    for label, count in result.label_counts.items():
        print(f"  {label:<12}: {count}")
    print("Documents        :")
    for doc in result.documents[:10]:
        verdict = f"  #{doc.index} — {doc.score:.2f} {doc.readability_label}"
        verdict += f" — {doc.sentence_count} sentence(s) {doc.word_count} word(s)"
        print(verdict)
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_dialectreport(args: argparse.Namespace) -> int:
    """Handle the ``dialectreport`` sub-command — corpus-wide dialect identification."""
    from aranorm.corpus_dialects import corpus_dialects

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = corpus_dialects(docs)
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.texts_count}")
    print(f"Dominant label   : {result.dominant_label} ({result.dominant_count} doc(s))")
    print(f"Register split   : {result.msa_count} MSA + {result.dialectal_count} dialectal")
    print(f"Assumed MSA      : {result.assumed_msa_count} (no-marker default, not measured)")
    print(f"Mean confidence  : {result.mean_confidence:.2f}")
    most_confident = f"#{result.most_confident}" if result.most_confident is not None else "-"
    print(f"Triage entry     : most confident {most_confident}")
    print(f"Evidenced        : {result.evidenced} + {result.unevidenced} without dialect evidence")
    print("Label totals     :")
    for label, count in result.label_counts.items():
        print(f"  {label:<4}: {count}")
    print("Documents        :")
    for doc in result.documents[:10]:
        verdict = f"  #{doc.index} — {doc.dialect_label} {doc.confidence:.2f}"
        verdict += " (MSA)" if doc.is_msa else ""
        print(verdict)
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_stylereport(args: argparse.Namespace) -> int:
    """Handle the ``stylereport`` sub-command — corpus-wide register (style) analysis."""
    from aranorm.corpus_style import corpus_style

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = corpus_style(docs)
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.texts_count}")
    print(f"Dominant label   : {result.dominant_label} ({result.dominant_count} doc(s))")
    print(
        f"Register split   : {result.formal_side} formal-side + {result.casual_side} casual-side"
        f" + {result.mixed_count} mixed"
    )
    print(f"Assumed digital  : {result.assumed_digital_count} (neutral-band default, not measured)")
    print(f"Mean index       : {result.mean_index:+.2f}")
    most_formal = f"#{result.most_formal}" if result.most_formal is not None else "-"
    most_casual = f"#{result.most_casual}" if result.most_casual is not None else "-"
    print(f"Triage entry     : most formal {most_formal} / most casual {most_casual}")
    print(f"Evidenced        : {result.evidenced} + {result.unevidenced} without register evidence")
    print("Label totals     :")
    for label, count in result.label_counts.items():
        print(f"  {label:<12}: {count}")
    print("Documents        :")
    for doc in result.documents[:10]:
        print(f"  #{doc.index} — {doc.label} {doc.style_index:+.2f}")
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_timeline(args: argparse.Namespace) -> int:
    """Handle the ``timeline`` sub-command — corpus-wide temporal timeline."""
    from aranorm.timeline import timeline

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = timeline(docs)
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.texts_count}")
    print(
        f"Total dates      : {result.total_dates} " f"({result.dated} dated + {result.undated} without date evidence)"
    )
    span = f"{result.earliest} to {result.latest}" if result.earliest and result.latest else "-"
    print(f"Span             : {span}")
    peak = f"{result.peak_year} ({result.peak_count} date(s))" if result.peak_year else "-"
    print(f"Peak year        : {peak}")
    print("Year counts      :")
    for year, count in result.year_counts.items():
        print(f"  {year}: {count}")
    if result.month_counts:
        print("Month counts     :")
        for month, count in result.month_counts.items():
            print(f"  {month}: {count}")
    print("Documents        :")
    for doc in result.documents[:10]:
        iso = ", ".join(doc.iso_dates) if doc.iso_dates else "no date evidence"
        print(f"  #{doc.index} — {doc.date_count} date(s) years: {doc.years or '-'} iso: [{iso}]")
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_batchreport(args: argparse.Namespace) -> int:
    """Handle the ``batchreport`` sub-command — corpus-wide batch analysis."""
    from aranorm.batch import batch

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    result = batch(docs)

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.texts_count}")
    print(f"Words / chars    : {result.total_tokens} / {result.total_chars}")
    print(f"Avg quality      : {result.avg_quality_score:.2f}/100")
    bands = result.quality_distribution
    print(
        f"Quality bands    : excellent {bands.excellent} · good {bands.good} · "
        f"fair {bands.fair} · poor {bands.poor}"
    )
    print(f"Languages        : {result.language_distribution}")
    print(f"Dialect labels   : {result.dialect_distribution}")
    print(f"Avg readability  : {result.avg_readability:.2f}")
    print(f"Spelling issues  : {result.spelling_issues_total} (unique words: {result.unique_words})")
    if result.top_issues:
        print("Top issues       :")
        for issue in result.top_issues[:10]:
            print(f"  {issue['correction']} : {issue['count']}")
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_keywordreport(args: argparse.Namespace) -> int:
    """Handle the ``keywordreport`` sub-command — corpus-wide keyword analysis."""
    from aranorm.corpus_keywords import corpus_keywords

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = corpus_keywords(docs)
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.texts_count}")
    print(
        f"Vocabulary       : {result.vocabulary_size} distinct term(s), "
        f"{result.total_content_tokens} content token(s)"
    )
    print(f"Shared terms     : {len(result.shared_terms)} across 2+ document(s)")
    print(f"Mean coverage    : {result.mean_coverage:.4f}")
    most_dense = f"#{result.most_dense}" if result.most_dense is not None else "-"
    least_dense = f"#{result.least_dense}" if result.least_dense is not None else "-"
    print(f"Triage entry     : most dense {most_dense} / least dense {least_dense}")
    print(f"Evidenced        : {result.evidenced} + {result.unevidenced} without keyword evidence")
    print("Top corpus terms :")
    for term, total, doc_freq in result.corpus_top_terms[:10]:
        print(f"  {term} — total freq {total} in {doc_freq} doc(s)")
    print("Documents        :")
    for doc in result.documents[:10]:
        top = ", ".join(doc.top_keywords[:3])
        print(f"  #{doc.index} — {doc.keyword_count} keyword(s), coverage {doc.coverage_ratio:.2f} ({top})")
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_complexityreport(args: argparse.Namespace) -> int:
    """Handle the ``complexityreport`` sub-command — corpus-wide complexity analysis."""
    from aranorm.corpus_complexity import corpus_complexity

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = corpus_complexity(docs)
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    counts = result.label_counts
    print(f"Documents        : {result.texts_count}")
    print(
        f"Labels           : simple {counts.get('simple', 0)} / moderate {counts.get('moderate', 0)}"
        f" / complex {counts.get('complex', 0)}"
    )
    print(f"Mean word length : {result.mean_avg_word_length:.4f}")
    print(f"Mean fused ratio : {result.mean_fused_ratio:.4f}")
    most = f"#{result.most_complex}" if result.most_complex is not None else "-"
    least = f"#{result.least_complex}" if result.least_complex is not None else "-"
    print(f"Triage entry     : most complex {most} / least complex {least}")
    print(f"Evidenced        : {result.evidenced} + {result.unevidenced} without complexity evidence")
    print("Documents        :")
    for doc in result.documents[:10]:
        print(
            f"  #{doc.index} — {doc.label}, avg len {doc.avg_word_length:.2f}, "
            f"fused {doc.fused_ratio:.2f} ({doc.word_count} word(s))"
        )
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_qualityreport(args: argparse.Namespace) -> int:
    """Handle the ``qualityreport`` sub-command — corpus-wide quality assessment."""
    from aranorm.corpus_quality import corpus_quality

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = corpus_quality(docs)
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    counts = result.label_counts
    print(f"Documents        : {result.texts_count}")
    print(
        f"Bands            : excellent {counts.get('excellent', 0)} / good {counts.get('good', 0)}"
        f" / fair {counts.get('fair', 0)} / poor {counts.get('poor', 0)}"
    )
    print(f"Mean score       : {result.mean_score:.4f}")
    print(f"Score spread     : {result.score_std:.4f}")
    weakest = result.weakest_component if result.weakest_component is not None else "-"
    strongest = result.strongest_component if result.strongest_component is not None else "-"
    print(f"Components       : weakest {weakest} / strongest {strongest}")
    best = f"#{result.best_quality}" if result.best_quality is not None else "-"
    worst = f"#{result.worst_quality}" if result.worst_quality is not None else "-"
    print(f"Triage entry     : best {best} / worst {worst}")
    print(f"Evidenced        : {result.evidenced} + {result.unevidenced} without quality evidence")
    print("Documents        :")
    for doc in result.documents[:10]:
        print(f"  #{doc.index} — {doc.label}, {doc.score:.2f}/100 ({len(doc.components)} component(s))")
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_summaryreport(args: argparse.Namespace) -> int:
    """Handle the ``summaryreport`` sub-command — corpus-wide extractive summarization."""
    from aranorm.corpus_summarize import corpus_summarize

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = corpus_summarize(docs)
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.texts_count}")
    print(
        f"Aggregate cut    : kept {result.total_summary_sentences} sentence(s) of "
        f"{result.total_original_sentences} — compression {result.corpus_compression_ratio:.4f}"
    )
    print(f"Mean compression : {result.mean_compression:.4f} (spread {result.compression_std:.4f})")
    verbose = f"#{result.most_verbose}" if result.most_verbose is not None else "-"
    succinct = f"#{result.most_succinct}" if result.most_succinct is not None else "-"
    print(f"Triage entry     : most verbose {verbose} / most succinct {succinct}")
    keywords = ", ".join(result.dominant_keywords[:8]) if result.dominant_keywords else "-"
    print(f"Keywords         : {keywords}")
    print(f"Evidenced        : {result.evidenced} + {result.unevidenced} without summarization evidence")
    print("Documents        :")
    for doc in result.documents[:10]:
        preview = doc.summary_text if doc.summary_text else "(empty summary)"
        print(
            f"  #{doc.index} — {doc.summary_sentence_count}/{doc.original_sentence_count} sentence(s), "
            f"compression {doc.compression_ratio:.4f}: {preview[:60]}"
        )
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_spellingreport(args: argparse.Namespace) -> int:
    """Handle the ``spellingreport`` sub-command — corpus-wide spelling."""
    from aranorm.corpus_spelling import corpus_spelling

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = corpus_spelling(docs)
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.texts_count}")
    print(
        f"Error load       : {result.total_issues} issue(s) over {result.total_words} word(s) "
        f"— error rate {result.error_rate:.4f}"
    )
    print(f"Mean correct     : {result.mean_correct_ratio:.4f} (spread {result.correct_ratio_std:.4f})")
    prone = f"#{result.most_error_prone}" if result.most_error_prone is not None else "-"
    clean = f"#{result.cleanest}" if result.cleanest is not None else "-"
    print(f"Triage entry     : most error prone {prone} / cleanest {clean}")
    corrections = ", ".join(result.dominant_corrections[:8]) if result.dominant_corrections else "-"
    print(f"Corrections      : {corrections}")
    if result.dominant_categories:
        categories = ", ".join(f"{cat}={cnt}" for cat, cnt in result.dominant_categories.items())
    else:
        categories = "-"
    print(f"Categories       : {categories}")
    print(f"Evidenced        : {result.evidenced} + {result.unevidenced} without spelling evidence")
    print("Documents        :")
    for doc in result.documents[:10]:
        print(
            f"  #{doc.index} — {doc.spelling_issues_found} issue(s) over {doc.total_words} word(s), "
            f"correct {doc.correct_ratio:.2f}: {doc.corrected_text[:60]}"
        )
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_fillersreport(args: argparse.Namespace) -> int:
    """Handle the ``fillersreport`` sub-command — corpus-wide filler noise."""
    from aranorm.corpus_fillers import corpus_fillers

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = corpus_fillers(docs)
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.texts_count}")
    print(
        f"Noise load       : {result.total_fillers} filler(s) + {result.total_repetitions} repetition(s) "
        f"over {result.total_words} token(s) — noise rate {result.noise_rate:.4f}"
    )
    print(
        f"Mean densities   : filler {result.mean_filler_density:.4f} (spread {result.filler_density_std:.4f}) "
        f"/ repetition {result.mean_repetition_density:.4f} (spread {result.repetition_density_std:.4f})"
    )
    padded = f"#{result.most_padded}" if result.most_padded is not None else "-"
    clean = f"#{result.cleanest}" if result.cleanest is not None else "-"
    print(f"Triage entry     : most padded {padded} / cleanest {clean}")
    fillers_str = ", ".join(result.dominant_fillers[:8]) if result.dominant_fillers else "-"
    print(f"Dominant fillers : {fillers_str}")
    reps_str = ", ".join(result.dominant_repetitions[:8]) if result.dominant_repetitions else "-"
    print(f"Dominant reps    : {reps_str}")
    if result.label_distribution:
        labels = ", ".join(f"{label}={cnt}" for label, cnt in result.label_distribution.items())
    else:
        labels = "-"
    print(f"Labels           : {labels}")
    print(f"Evidenced        : {result.evidenced} + {result.unevidenced} without filler evidence")
    print("Documents        :")
    for doc in result.documents[:10]:
        print(
            f"  #{doc.index} — {doc.filler_count} filler(s) + {doc.repetition_count} repetition(s) "
            f"over {doc.word_count} token(s), {doc.label}: {doc.label_headline()}"
        )
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_loansreport(args: argparse.Namespace) -> int:
    """Handle the ``loansreport`` sub-command — corpus-wide loanwords & Latin."""
    from aranorm.corpus_loanwords import corpus_loanwords

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = corpus_loanwords(docs)
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.texts_count}")
    print(
        f"Foreign load     : {result.total_loanwords} loan(s) + {result.total_latin} Latin fragment(s) "
        f"over {result.total_words} token(s) — foreign load {result.foreign_load:.4f}"
    )
    print(
        f"Mean densities   : loanword {result.mean_loanword_ratio:.4f} (spread {result.loanword_ratio_std:.4f}) "
        f"/ Latin {result.mean_latin_ratio:.4f} (spread {result.latin_ratio_std:.4f})"
    )
    foreign = f"#{result.most_foreign}" if result.most_foreign is not None else "-"
    purest = f"#{result.purest}" if result.purest is not None else "-"
    print(f"Triage entry     : most foreign {foreign} / purest {purest}")
    loans_str = ", ".join(result.dominant_loanwords[:8]) if result.dominant_loanwords else "-"
    print(f"Dominant loans   : {loans_str}")
    latin_str = ", ".join(result.dominant_latin[:8]) if result.dominant_latin else "-"
    print(f"Dominant Latin   : {latin_str}")
    if result.label_distribution:
        labels = ", ".join(f"{label}={cnt}" for label, cnt in result.label_distribution.items())
    else:
        labels = "-"
    print(f"Labels           : {labels}")
    print(f"Evidenced        : {result.evidenced} + {result.unevidenced} without foreign-vocabulary evidence")
    print("Documents        :")
    for doc in result.documents[:10]:
        print(
            f"  #{doc.index} — {doc.loanword_count} loan(s) + {doc.latin_count} Latin fragment(s) "
            f"over {doc.word_count} token(s), {doc.label}: {doc.label_headline()}"
        )
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_rootsreport(args: argparse.Namespace) -> int:
    """Handle the ``rootsreport`` sub-command — corpus-wide root derivation."""
    from aranorm.corpus_roots import corpus_roots

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = corpus_roots(docs)
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.texts_count}")
    print(
        f"Derivation texture: {result.corpus_unique_roots} distinct root(s) over "
        f"{result.total_examined} examined token(s) — mean diversity {result.mean_diversity:.4f}"
    )
    print(
        f"Mean per document : unique roots {result.mean_unique_roots:.4f} (spread {result.unique_roots_std:.4f}) "
        f"/ hapax {result.mean_hapax_ratio:.4f} (spread {result.hapax_ratio_std:.4f})"
    )
    richest = f"#{result.richest}" if result.richest is not None else "-"
    repetitive = f"#{result.most_repetitive}" if result.most_repetitive is not None else "-"
    print(f"Triage entry      : richest {richest} / most repetitive {repetitive}")
    roots_str = (
        ", ".join(f"{entry['root']} x{entry['occurrences']}" for entry in result.dominant_roots[:8])
        if result.dominant_roots
        else "-"
    )
    print(f"Dominant roots    : {roots_str}")
    if result.label_distribution:
        labels = ", ".join(f"{label}={cnt}" for label, cnt in result.label_distribution.items())
    else:
        labels = "-"
    print(f"Labels            : {labels}")
    print(f"Evidenced         : {result.evidenced} + {result.unevidenced} without root-derivation evidence")
    print("Documents        :")
    for doc in result.documents[:10]:
        print(
            f"  #{doc.index} — {doc.unique_roots} unique root(s) over {doc.root_count} examined token(s), "
            f"diversity {doc.diversity_index:.4f}, {doc.label}: {doc.headline()}"
        )
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_idiomsreport(args: argparse.Namespace) -> int:
    """Handle the ``idiomsreport`` sub-command — corpus-wide idioms & fixed expressions."""
    from aranorm.corpus_idioms import corpus_idioms

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = corpus_idioms(docs)
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.texts_count}")
    print(
        f"Idiom load       : {result.total_idioms} fixed expression(s) over "
        f"{result.docs_with_idioms} document(s) — mean {result.mean_idiom_count:.4f} "
        f"(spread {result.idiom_count_std:.4f})"
    )
    most = f"#{result.most_idiomatic}" if result.most_idiomatic is not None else "-"
    plainest = f"#{result.plainest}" if result.plainest is not None else "-"
    print(f"Triage entry     : most idiomatic {most} / plainest {plainest}")
    idioms_str = ", ".join(result.dominant_idioms[:8]) if result.dominant_idioms else "-"
    print(f"Dominant idioms  : {idioms_str}")
    if result.category_distribution:
        cats = ", ".join(f"{cat}={cnt}" for cat, cnt in result.category_distribution.items())
    else:
        cats = "-"
    print(f"Categories       : {cats}")
    print(f"Evidenced        : {result.evidenced} + {result.unevidenced} without idiom evidence")
    print("Documents        :")
    for doc in result.documents[:10]:
        print(
            f"  #{doc.index} — {doc.idiom_count} idiom(s), categories: "
            f"{', '.join(doc.categories) if doc.categories else '-'}: {doc.headline()}"
        )
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_datesreport(args: argparse.Namespace) -> int:
    """Handle the ``datesreport`` sub-command — corpus-wide temporal coverage."""
    from aranorm.corpus_dates import corpus_dates

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = corpus_dates(docs)
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.texts_count}")
    print(
        f"Date load        : {result.total_dates} date(s) over "
        f"{result.docs_with_dates} document(s) — mean {result.mean_date_count:.4f} "
        f"(spread {result.date_count_std:.4f})"
    )
    window = f"{result.earliest_year}–{result.latest_year}" if result.earliest_year is not None else "-"
    print(f"Coverage window  : {window}")
    most = f"#{result.most_dated}" if result.most_dated is not None else "-"
    least = f"#{result.least_dated}" if result.least_dated is not None else "-"
    print(f"Triage entry     : most dated {most} / least dated {least}")
    years_str = (
        ", ".join(f"{e['year']} (×{e['occurrences']})" for e in result.dominant_years[:8])
        if result.dominant_years
        else "-"
    )
    print(f"Dominant years   : {years_str}")
    if result.calendar_distribution:
        cal_str = ", ".join(f"{kind}={cnt}" for kind, cnt in result.calendar_distribution.items())
    else:
        cal_str = "-"
    print(f"Calendars        : {cal_str}")
    print(f"Evidenced        : {result.evidenced} + {result.unevidenced} without date evidence")
    print("Documents        :")
    for doc in result.documents[:10]:
        print(
            f"  #{doc.index} — {doc.date_count} date(s), calendars: "
            f"{', '.join(doc.calendars) if doc.calendars else '-'}: {doc.headline()}"
        )
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_figuratereport(args: argparse.Namespace) -> int:
    """Handle the ``figuratereport`` sub-command — corpus-wide rhetorical figures."""
    from aranorm.corpus_figurative import corpus_figurative

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = corpus_figurative(docs)
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.texts_count}")
    print(
        f"Figure load      : {result.total_figures} figure(s) over "
        f"{result.docs_with_figures} document(s) — mean index {result.mean_figure_index:.4f} "
        f"(spread {result.figure_index_std:.4f})"
    )
    most = f"#{result.most_figurative}" if result.most_figurative is not None else "-"
    literal = f"#{result.most_literal}" if result.most_literal is not None else "-"
    print(f"Triage entry     : most figurative {most} / most literal {literal}")
    figs_str = (
        ", ".join(f"{fig}={cnt}" for fig, cnt in result.figure_distribution.items())
        if result.figure_distribution
        else "-"
    )
    print(f"Figure types     : {figs_str}")
    labels_str = (
        ", ".join(f"{label}={cnt}" for label, cnt in result.label_distribution.items())
        if result.label_distribution
        else "-"
    )
    print(f"Labels           : {labels_str}")
    print(f"Evidenced        : {result.evidenced} + {result.unevidenced} without figure evidence")
    print("Documents        :")
    for doc in result.documents[:10]:
        print(
            f"  #{doc.index} — index {doc.figure_index:.4f} ({doc.label}), figures: "
            f"{', '.join(doc.figures) if doc.figures else '-'}: {doc.headline()}"
        )
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_numbersreport(args: argparse.Namespace) -> int:
    """Handle the ``numbersreport`` sub-command — corpus-wide quantification."""
    from aranorm.corpus_numbers import corpus_numbers

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = corpus_numbers(docs)
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.texts_count}")
    print(
        f"Number load      : {result.total_numbers} number(s) over "
        f"{result.docs_with_numbers} document(s) — mean {result.mean_number_count:.4f} "
        f"(spread {result.number_count_std:.4f})"
    )
    print(f"Corpus density   : {result.corpus_numeric_density:.4f} over " f"{result.total_words} word(s)")
    most = f"#{result.most_quantified}" if result.most_quantified is not None else "-"
    least = f"#{result.least_quantified}" if result.least_quantified is not None else "-"
    print(f"Triage entry     : most quantified {most} / least quantified {least}")
    dominant_str = (
        ", ".join(f"'{e['text']}' (x{e['occurrences']})" for e in result.dominant_numbers[:8])
        if result.dominant_numbers
        else "-"
    )
    print(f"Dominant numbers : {dominant_str}")
    if result.category_distribution:
        cat_str = ", ".join(f"{cat}={cnt}" for cat, cnt in result.category_distribution.items())
    else:
        cat_str = "-"
    print(f"Categories       : {cat_str}")
    print(f"Evidenced        : {result.evidenced} + {result.unevidenced} without number evidence")
    print("Documents        :")
    for doc in result.documents[:10]:
        mix = "mixed" if doc.mixed_numeral_systems() else "single"
        print(
            f"  #{doc.index} — {doc.number_count} number(s), density {doc.numeric_density:.4f} "
            f"({mix}): {doc.headline()}"
        )
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_pronounsreport(args: argparse.Namespace) -> int:
    """Handle the ``pronounsreport`` sub-command — corpus-wide attached pronouns."""
    from aranorm.corpus_pronouns import corpus_pronouns

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = corpus_pronouns(docs)
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.texts_count}")
    print(
        f"Pronoun load     : {result.total_pronouns} attached pronoun(s) over "
        f"{result.docs_with_pronouns} document(s) — mean ratio {result.mean_pronoun_ratio:.4f} "
        f"(spread {result.pronoun_ratio_std:.4f})"
    )
    print(f"Corpus density   : {result.corpus_pronoun_density:.4f} over " f"{result.total_words} word(s)")
    most = f"#{result.most_pronoun_rich}" if result.most_pronoun_rich is not None else "-"
    least = f"#{result.least_pronoun_rich}" if result.least_pronoun_rich is not None else "-"
    print(f"Triage entry     : most pronoun-rich {most} / least pronoun-rich {least}")
    dominant_str = (
        ", ".join(f"'{e['pronoun']}' (x{e['occurrences']})" for e in result.dominant_pronouns[:8])
        if result.dominant_pronouns
        else "-"
    )
    print(f"Dominant forms   : {dominant_str}")
    if result.role_distribution:
        role_str = ", ".join(f"{role[:28]}={cnt}" for role, cnt in result.role_distribution.items())
    else:
        role_str = "-"
    print(f"Roles            : {role_str}")
    print(f"Pronoun-rich     : {result.pronoun_rich_docs} document(s) at ratio >= 0.15")
    print(f"Evidenced        : {result.evidenced} + {result.unevidenced} without pronoun evidence")
    print("Documents        :")
    for doc in result.documents[:10]:
        rich = "pronoun-rich" if doc.pronoun_rich() else "-"
        print(
            f"  #{doc.index} — {doc.pronoun_count} attached pronoun(s), ratio {doc.pronoun_ratio:.4f} "
            f"({rich}): {doc.headline()}"
        )
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_rhythmreport(args: argparse.Namespace) -> int:
    """Handle the ``rhythmreport`` sub-command — corpus-wide rhythm and cadence."""
    from aranorm.corpus_rhythm import corpus_rhythm

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = corpus_rhythm(docs)
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.texts_count}")
    print(
        f"Saj load         : {result.total_saj_signals} saj signal(s) over "
        f"{result.docs_with_saj} document(s) — mean index {result.mean_rhythm_index:.4f} "
        f"(spread {result.rhythm_index_std:.4f})"
    )
    if result.label_distribution:
        label_str = ", ".join(f"{label}={cnt}" for label, cnt in result.label_distribution.items())
    else:
        label_str = "-"
    print(f"Label mix        : {label_str}")
    stems_str = (
        ", ".join(f"'{e['stem']}' (x{e['occurrences']})" for e in result.dominant_saj_stems[:8])
        if result.dominant_saj_stems
        else "-"
    )
    print(f"Dominant rhymes  : {stems_str}")
    most = f"#{result.most_rhythmic}" if result.most_rhythmic is not None else "-"
    least = f"#{result.least_rhythmic}" if result.least_rhythmic is not None else "-"
    print(f"Triage entry     : most rhythmic {most} / least rhythmic {least}")
    print(f"Rhythmic         : {result.rhythmic_docs} document(s) at index >= 0.35")
    print(f"Evidenced        : {result.evidenced} + {result.unevidenced} without rhythm evidence")
    print("Documents        :")
    for doc in result.documents[:10]:
        rhythmic = "rhythmic" if doc.is_rhythmic() else "-"
        print(
            f"  #{doc.index} — {doc.saj_signals} saj signal(s), index {doc.rhythm_index:.4f} "
            f"({rhythmic}): {doc.headline()}"
        )
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_quotreport(args: argparse.Namespace) -> int:
    """Handle the ``quotreport`` sub-command — corpus-wide quotations and direct speech."""
    from aranorm.corpus_quotations import corpus_quotations

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: need at least 1 document (one per line).", file=sys.stderr)
        return 1

    try:
        result = corpus_quotations(docs)
    except Exception as exc:  # noqa: BLE001 — CLI boundary reports validation errors
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = result.to_dict()
        payload["texts"] = docs
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Documents        : {result.texts_count}")
    print(
        f"Quote load       : {result.total_spans} quotation environment(s) over "
        f"{result.docs_with_quotes} document(s) — mean ratio {result.mean_quotation_ratio:.4f} "
        f"(spread {result.quotation_ratio_std:.4f})"
    )
    if result.label_distribution:
        label_str = ", ".join(f"{label}={cnt}" for label, cnt in result.label_distribution.items())
    else:
        label_str = "-"
    print(f"Label mix        : {label_str}")
    conv_str = (
        ", ".join(f"{e['convention']} (x{e['occurrences']})" for e in result.dominant_conventions[:8])
        if result.dominant_conventions
        else "-"
    )
    print(f"Conventions      : {conv_str}")
    recur_str = (
        ", ".join(f"'{e['quote']}' (x{e['occurrences']})" for e in result.dominant_quotes[:5])
        if result.dominant_quotes
        else "-"
    )
    print(f"Recurring quotes : {recur_str}")
    most = f"#{result.most_quoted}" if result.most_quoted is not None else "-"
    least = f"#{result.least_quoted}" if result.least_quoted is not None else "-"
    print(f"Triage entry     : most quoted {most} / least quoted {least}")
    print(f"Quote-heavy      : {result.quoted_docs} document(s) at ratio >= 0.5")
    print(
        f"Partial marks    : {result.docs_with_partial} document(s) carrying "
        f"{result.total_partial_count} unclosed mark(s)"
    )
    print(f"Evidenced        : {result.evidenced} + {result.unevidenced} without quotation evidence")
    print("Documents        :")
    for doc in result.documents[:10]:
        quoted = "quoted" if doc.is_reportage() else "-"
        print(
            f"  #{doc.index} — {len(doc.span_texts)} quotation environment(s), ratio {doc.quotation_ratio:.4f} "
            f"({quoted}): {doc.headline()}"
        )
    if result.recommendations:
        print("Recommendations  :")
        for rec in result.recommendations:
            print(f"  - {rec}")
    print(f"Summary          : {result.summary()}")
    return 0


def _cmd_ngrams(args: argparse.Namespace) -> int:
    """Handle the ``ngrams`` sub-command — recurring phrase mining."""
    from aranorm.ngrams import ngrams

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    result = ngrams(text, n=args.n, top_n=args.top_n, ignore_stopwords=not args.raw)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Text             : {result.original_text[:80]}")
        print(f"N                : {result.n}")
        print(f"Tokens           : {result.total_tokens}")
        print(f"N-grams kept     : {result.total_ngrams}")
        print(f"Unique n-grams   : {result.unique_ngrams}")
        print(f"Stop-word filter : {'on' if result.ignore_stopwords else 'off'}")
        if result.entries:
            print("\nTop n-grams:")
            for entry in result.entries:
                phrase = " ".join(entry.ngram)
                print(f"  #{entry.rank:<3} {phrase:<28} x{entry.count:<4} ({entry.relative_frequency:.2%})")
    return 0


def _cmd_collocations(args: argparse.Namespace) -> int:
    """Handle the ``collocations`` sub-command — PMI-scored word pairs."""
    from aranorm.ngrams import collocations

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    result = collocations(text, top_n=args.top_n, min_count=args.min_count, exclude_stopwords=not args.keep_stopwords)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Tokens           : {result.total_tokens}")
        print(f"Pairs considered : {result.total_pairs}")
        print(f"Unique pairs     : {result.unique_pairs}")
        print(f"Min count        : {result.min_count}")
        if result.pairs:
            print("\nTop collocations (PMI-ranked):")
            for pair in result.pairs:
                phrase = " ".join(pair.pair)
                print(f"  #{pair.rank:<3} {phrase:<28} x{pair.count:<4} pmi={pair.pmi:.4f}")
        else:
            print("\nNo pairs met min_count — try --min-count 1 or a longer text.")
    return 0


def _cmd_concordance(args: argparse.Namespace) -> int:
    """Handle the ``concordance`` sub-command — keyword-in-context lines."""
    from aranorm.ngrams import concordance

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    result = concordance(text, args.keyword, width=args.width, max_lines=args.max_lines)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Keyword          : {result.keyword}")
        print(f"Matched key      : {result.matched_keyword}")
        print(f"Matches          : {result.match_count}")
        print(f"Tokens           : {result.total_tokens}")
        for line in result.lines:
            left = " ".join(line.left)
            right = " ".join(line.right)
            print(f"  @{line.char_offset:<6} … {left} ⟦{line.keyword}⟧ {right} …")
    return 0


def _cmd_spec(args: argparse.Namespace) -> int:
    """Create, validate, or run a portable PipelineSpec JSON document."""
    from aranorm import ArabicNormalizationPipeline, PipelineConfig, PipelineRuntime, PipelineSpec

    try:
        if args.spec_command == "export":
            config = PipelineConfig.from_file(args.config) if args.config else PipelineConfig(preset=args.preset)
            pipeline = ArabicNormalizationPipeline(config)
            metadata = {}
            if args.metadata_json:
                metadata = json.loads(args.metadata_json)
                if not isinstance(metadata, dict):
                    raise ValueError("--metadata-json must contain a JSON object")
            spec = pipeline.to_spec(metadata=metadata)
            if args.output:
                spec.write_file(args.output)
                if args.json:
                    print(
                        json.dumps(
                            {"valid": True, "output": args.output, **spec.to_dict()}, ensure_ascii=False, sort_keys=True
                        )
                    )
                else:
                    print(f"Wrote PipelineSpec to {args.output}")
            else:
                print(spec.to_json())
            return 0

        if args.spec_command == "validate":
            spec = PipelineSpec.read_file(args.file)
            payload = {"valid": True, **spec.to_dict()}
            if args.json:
                print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
            else:
                print(f"Valid PipelineSpec: {args.file}")
                print(f"Schema version: {spec.schema_version}")
                print(f"Config fingerprint: {spec.config_fingerprint}")
            return 0

        if args.spec_command == "run":
            text = args.text
            if getattr(args, "text_file", None):
                try:
                    with open(args.text_file, encoding="utf-8") as fh:
                        text = fh.read().rstrip("\n")
                except FileNotFoundError:
                    print(f"Error: text file not found: {args.text_file}", file=sys.stderr)
                    return 1
            if not text:
                text = sys.stdin.read()
            if not text or not text.strip():
                print("Error: spec run needs a text argument, --text-file, or stdin input", file=sys.stderr)
                return 2
            try:
                runtime = PipelineRuntime()
                reload_result = runtime.reload_from_spec_file(args.file)
                if not reload_result.success:
                    message = reload_result.error_message or "unknown PipelineSpec error"
                    print(f"Error: invalid PipelineSpec: {message}", file=sys.stderr)
                    return 1
                result = runtime.process(text)
            except (OSError, ValueError, TypeError, ImportError) as error:
                print(f"Error: could not run PipelineSpec: {error}", file=sys.stderr)
                return 1
            if args.json:
                payload = {
                    "ok": True,
                    "spec": {
                        "file": args.file,
                        "generation": reload_result.generation,
                        "config_fingerprint": reload_result.config_fingerprint,
                    },
                    "result": {
                        "original": result.original_text,
                        "normalized": result.normalized_text,
                        "dialect": result.dialect,
                        "dialect_confidence": result.dialect_confidence,
                    },
                }
                print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
            else:
                print(result.normalized_text)
            return 0

        print("Error: a spec sub-command is required.", file=sys.stderr)
        return 2
    except (OSError, ValueError, TypeError, ImportError) as error:
        print(f"Error: invalid PipelineSpec: {error}", file=sys.stderr)
        return 1


def _cmd_stream(args: argparse.Namespace) -> int:
    """Run, resume, or inspect a durable file streaming session."""
    from aranorm import (
        ArabicNormalizationPipeline,
        CheckpointError,
        PipelineConfig,
        StreamCheckpoint,
        StreamingSession,
        StreamingSessionError,
    )

    if args.stream_command == "status":
        try:
            checkpoint = StreamCheckpoint.load(args.checkpoint)
        except (OSError, ValueError, TypeError, CheckpointError) as error:
            print(f"Error: could not load streaming checkpoint: {error}", file=sys.stderr)
            return 1
        payload = checkpoint.to_dict()
        if args.json:
            print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
        else:
            print(f"Checkpoint : {args.checkpoint}")
            print(f"Source     : {checkpoint.source_path}")
            print(f"Output     : {checkpoint.output_path}")
            print(f"Next index : {checkpoint.next_index}")
            print(f"Processed  : {checkpoint.input_count}")
            print(f"Completed  : {'yes' if checkpoint.completed else 'no'}")
        return 0

    try:
        pipeline = ArabicNormalizationPipeline(PipelineConfig(preset=args.preset))
        session = StreamingSession(
            pipeline,
            args.source,
            args.output,
            args.checkpoint,
            batch_size=args.batch_size,
            n_workers=args.workers,
            max_input_bytes=args.max_input_bytes,
            lock_enabled=args.lock_enabled,
        )
        report = session.run(resume=args.stream_command == "resume")
    except (OSError, ValueError, TypeError, CheckpointError, StreamingSessionError, ImportError) as error:
        print(f"Error: streaming session failed: {error}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps({"ok": True, "report": report.to_dict()}, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        action = "Resumed" if args.stream_command == "resume" else "Processed"
        print(f"{action} streaming session")
        print(f"Source     : {report.source_path}")
        print(f"Output     : {report.output_path}")
        print(f"Checkpoint : {report.checkpoint_path}")
        print(f"Processed  : {report.processed_count}")
        print(f"Next index : {report.next_index}")
        print(f"Completed  : {'yes' if report.completed else 'no'}")
        if report.cancelled:
            print("Cancelled  : yes")
    return 0


def _cmd_serve(args: argparse.Namespace) -> int:
    """Handle the opt-in standard-library HTTP service."""
    from aranorm import PipelineConfig, PipelineRuntime, PipelineSpec
    from aranorm.server import serve

    spec_path = getattr(args, "spec", None)
    try:
        if args.config and spec_path:
            raise ValueError("--config and --spec are mutually exclusive")
        if spec_path:
            runtime = PipelineRuntime(PipelineSpec.read_file(spec_path).to_pipeline().config)
        else:
            config = PipelineConfig.from_file(args.config) if args.config else PipelineConfig(preset=args.preset)
            runtime = PipelineRuntime(config)
    except (OSError, ValueError, TypeError, ImportError) as error:
        print(f"Error: could not load configuration: {error}", file=sys.stderr)
        return 1

    print(f"AraNorm server listening on http://{args.host}:{args.port}", file=sys.stderr)
    try:
        serve_kwargs = {
            "host": args.host,
            "port": args.port,
            "max_body_bytes": args.max_body_bytes,
            "config_path": args.config,
            "reload_interval": args.reload_interval,
        }
        if spec_path is not None:
            serve_kwargs["spec_path"] = spec_path
        if getattr(args, "streaming_enabled", False):
            serve_kwargs["streaming_enabled"] = True
        if getattr(args, "streaming_root", None):
            if not getattr(args, "streaming_enabled", False):
                raise ValueError("--streaming-root requires --streaming-enabled")
            serve_kwargs["streaming_root"] = args.streaming_root
        serve(runtime, **serve_kwargs)
    except (OSError, ValueError, TypeError) as error:
        print(f"Error: could not start server: {error}", file=sys.stderr)
        return 1
    return 0


# ── Parser factory ─────────────────────────────────────────────────────────────


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="aranorm",
        description="AraNorm — Arabic text normalization CLI",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output results as JSON",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    # ── normalize ─────────────────────────────────────────────────────────
    p_norm = sub.add_parser("normalize", help="Normalize Arabic text")
    p_norm.add_argument("text", nargs="?", help="Text to normalize (or use --file / stdin)")
    p_norm.add_argument("--file", "-f", help="Input file (one text per line)")
    p_norm.add_argument("--output", "-o", help="Output file (default: stdout)")
    p_norm.add_argument(
        "--preset",
        default="standard",
        choices=["light", "standard", "deep", "social_media"],
        help="Normalization preset (default: standard)",
    )
    p_norm.add_argument(
        "--dialect-target",
        default="none",
        choices=["none", "coda", "msa"],
        dest="dialect_target",
        help="Target dialect form (default: none)",
    )
    p_norm.add_argument(
        "--keep-diacritics",
        action="store_true",
        default=False,
        dest="keep_diacritics",
        help="Preserve Arabic diacritics",
    )
    p_norm.add_argument("--keep-urls", action="store_true", default=False, dest="keep_urls", help="Keep URLs in output")
    p_norm.add_argument(
        "--clean-emojis", action="store_true", default=False, dest="clean_emojis", help="Remove emoji characters"
    )
    p_norm.add_argument("--stop-words", action="store_true", default=False, dest="stop_words", help="Remove stop words")
    p_norm.add_argument(
        "--sw-scope",
        default="universal",
        choices=["universal", "msa_only", "dialect_aware"],
        dest="sw_scope",
        help="Stop-word scope (requires --stop-words)",
    )
    p_norm.add_argument("--json", action="store_true", default=False)
    p_norm.add_argument(
        "--emit-steps-trace",
        action="store_true",
        default=False,
        dest="emit_steps_trace",
        help="Include processor trace in JSON output (opt-in)",
    )
    p_norm.add_argument("--retry", action="store_true", default=False, help="Retry failed items with bounded retries")
    p_norm.add_argument(
        "--max-retries", type=int, default=3, dest="max_retries", help="Maximum retries per item (default: 3)"
    )
    p_norm.add_argument("--batch-size", type=int, default=32, dest="batch_size", help="Retry batch size (default: 32)")

    # ── stopwords ────────────────────────────────────────────────────────
    p_sw = sub.add_parser("stopwords", help="Analyze stop words in text")
    p_sw.add_argument("text", help="Text to analyze")
    p_sw.add_argument("--mode", default="remove", choices=["remove", "extract", "highlight", "count"])
    p_sw.add_argument("--scope", default="universal", choices=["universal", "msa_only", "dialect_aware", "custom"])
    p_sw.add_argument("--json", action="store_true", default=False)

    # ── analyze ──────────────────────────────────────────────────────────
    p_an = sub.add_parser("analyze", help="Text statistics and readability")
    p_an.add_argument("text", help="Text to analyze")
    p_an.add_argument("--json", action="store_true", default=False)

    # ── info ─────────────────────────────────────────────────────────────
    p_info = sub.add_parser("info", help="Library version and data stats")
    p_info.add_argument("--json", action="store_true", default=False)

    # ── dialect ──────────────────────────────────────────────────────────
    p_dial = sub.add_parser("dialect", help="Identify dialect of Arabic text")
    p_dial.add_argument("text", help="Arabic text to classify")
    p_dial.add_argument(
        "--supported",
        default=None,
        help="Comma-separated candidate labels to restrict identification (e.g. EGY,GLF)",
    )
    p_dial.add_argument(
        "--camel",
        action="store_true",
        default=False,
        help="Use the CAMeL Tools model (requires pip install aranorm[camel])",
    )
    p_dial.add_argument("--json", action="store_true", default=False)

    # ── keywords ─────────────────────────────────────────────────────────
    p_kw = sub.add_parser("keywords", help="Extract keywords from Arabic text")
    p_kw.add_argument("text", nargs="?", help="Text (or use --file / stdin)")
    p_kw.add_argument("--file", "-f", help="Input file (one text per line)")
    p_kw.add_argument("--top-n", type=int, default=10, dest="top_n", help="Number of keywords to return (default: 10)")
    p_kw.add_argument("--json", action="store_true", default=False)

    # ── compare ──────────────────────────────────────────────────────────
    p_cmp = sub.add_parser("compare", help="Compare two Arabic texts for similarity")
    p_cmp.add_argument("text_a", help="First text")
    p_cmp.add_argument("text_b", help="Second text")
    p_cmp.add_argument("--json", action="store_true", default=False)

    # ── similar ──────────────────────────────────────────────────────────
    p_sim = sub.add_parser(
        "similar",
        help="Pairwise similarity matrix over a collection of Arabic texts",
    )
    p_sim.add_argument("texts", nargs="*", help="Two or more texts (or use --file / stdin)")
    p_sim.add_argument(
        "--file",
        "-f",
        action="append",
        dest="files",
        help="Input file (one text per line); repeat the flag to combine several files",
    )
    p_sim.add_argument("--top", type=int, default=5, help="Maximum ranked pairs shown (default: 5)")
    p_sim.add_argument(
        "--threshold",
        type=float,
        default=0.0,
        help="Minimum similarity for ranked pairs (0-1, default: 0.0)",
    )
    p_sim.add_argument(
        "--score",
        default="overall_similarity",
        choices=[
            "overall_similarity",
            "jaccard_similarity",
            "cosine_similarity",
            "content_jaccard",
            "content_cosine",
        ],
        help="Similarity metric to rank by (default: overall_similarity)",
    )
    p_sim.add_argument(
        "--matrix", action="store_true", default=False, help="Also print the full symmetric score matrix"
    )
    p_sim.add_argument("--json", action="store_true", default=False)

    # ── diff ─────────────────────────────────────────────────────────────
    p_diff = sub.add_parser("diff", help="Token-level diff between two Arabic texts")
    p_diff.add_argument("source", nargs="?", help="Source text (or use --files / stdin)")
    p_diff.add_argument("target", nargs="?", help="Target text (or use --files / stdin)")
    p_diff.add_argument(
        "--files",
        nargs=2,
        metavar=("SOURCE_FILE", "TARGET_FILE"),
        help="Read the source and target texts from two files (full content each)",
    )
    p_diff.add_argument("--json", action="store_true", default=False)

    # ── tokenize ─────────────────────────────────────────────────────────
    p_tok = sub.add_parser("tokenize", help="Tokenize Arabic text into words or sentences")
    p_tok.add_argument("text", nargs="?", help="Text (or use --file / stdin)")
    p_tok.add_argument("--file", "-f", help="Input file")
    p_tok.add_argument(
        "--sentences", "-s", action="store_true", default=False, help="Split into sentences instead of words"
    )
    p_tok.add_argument(
        "--split-clitics",
        action="store_true",
        default=False,
        dest="split_clitics",
        help="Split common clitic prefixes/suffixes",
    )
    p_tok.add_argument(
        "--keep-punctuation",
        action="store_true",
        default=False,
        dest="keep_punctuation",
        help="Keep punctuation tokens",
    )
    p_tok.add_argument("--json", action="store_true", default=False)

    # ── sentences (since 1.30.0) ─────────────────────────────────────
    p_sents = sub.add_parser(
        "sentences", help="Split Arabic text into offset-addressable sentences (with optional tokens)"
    )
    p_sents.add_argument("text", nargs="?", help="Text (or use --file / stdin)")
    p_sents.add_argument("--file", "-f", help="Input file")
    p_sents.add_argument(
        "--with-tokens",
        "-t",
        action="store_true",
        default=False,
        dest="with_tokens",
        help="Attach tokens to each sentence (offsets stay absolute in the input)",
    )
    p_sents.add_argument("--json", action="store_true", default=False)

    # ── sentiment ────────────────────────────────────────────────────────
    p_sent = sub.add_parser("sentiment", help="Analyze sentiment of Arabic text")
    p_sent.add_argument("text", nargs="?", help="Text (or use --file / stdin)")
    p_sent.add_argument("--file", "-f", help="Input file (one text per line)")
    p_sent.add_argument("--json", action="store_true", default=False)

    # ── version ──────────────────────────────────────────────────────────
    p_version = sub.add_parser("version", help="Print the library version and exit")
    p_version.add_argument("--json", action="store_true", default=False)

    # ── describe ─────────────────────────────────────────────────────────
    p_desc = sub.add_parser("describe", help="Show versioned pipeline metadata")
    p_desc.add_argument(
        "--preset",
        default="standard",
        choices=["light", "standard", "deep", "social_media"],
        help="Normalization preset to describe (default: standard)",
    )
    p_desc.add_argument("--json", action="store_true", default=False)

    # ── capabilities ──────────────────────────────────────────────────────
    p_caps = sub.add_parser("capabilities", help="Machine-readable capability manifest for AI agents and integrations")
    p_caps.add_argument("--json", action="store_true", default=False, help="Print the full manifest as JSON")

    # ── plugins ───────────────────────────────────────────────────────────
    p_plugins = sub.add_parser("plugins", help="Discover processor plugins")
    p_plugins.add_argument(
        "--group",
        default="aranorm.processors",
        help="Entry-point group to discover (default: aranorm.processors)",
    )
    p_plugins.add_argument(
        "--strict",
        action="store_true",
        default=False,
        help="Fail on the first plugin loading or duplicate error",
    )
    p_plugins.add_argument("--json", action="store_true", default=False)

    # ── readability ───────────────────────────────────────────────────────
    p_read = sub.add_parser("readability", help="Compute readability score for text")
    p_read.add_argument("text", nargs="?", help="Arabic text to score (or use --file / stdin)")
    p_read.add_argument("--file", "-f", help="Input file (reads full content)")
    p_read.add_argument("--json", action="store_true", default=False)

    # ── summarize ────────────────────────────────────────────────────────
    p_sum = sub.add_parser("summarize", help="Summarize Arabic text (extractive)")
    p_sum.add_argument("text", nargs="?", help="Text (or use --file / stdin)")
    p_sum.add_argument("--file", "-f", help="Input file")
    p_sum.add_argument(
        "--max-sentences", type=int, default=3, dest="max_sentences", help="Maximum summary sentences (default: 3)"
    )
    p_sum.add_argument(
        "--ratio",
        type=float,
        default=None,
        dest="ratio",
        help="Target fraction of the document to keep in (0, 1] (overrides --max-sentences)",
    )
    p_sum.add_argument("--json", action="store_true", default=False)

    # ── detect ────────────────────────────────────────────────────────────
    p_det = sub.add_parser("detect", help="Detect script / language of text")
    p_det.add_argument("text", help="Text to classify")
    p_det.add_argument("--json", action="store_true", default=False)

    # ── batch ─────────────────────────────────────────────────────────────
    p_batch = sub.add_parser("batch", help="Bulk normalize with export (CSV/JSON/JSONL)")
    p_batch.add_argument("--file", "-f", required=True, help="Input file (one text per line)")
    p_batch.add_argument("--output", "-o", help="Output file (default: stdout)")
    p_batch.add_argument(
        "--format",
        default="jsonl",
        choices=["csv", "json", "jsonl"],
        dest="format",
        help="Export format (default: jsonl)",
    )
    p_batch.add_argument("--preset", default="standard", choices=["light", "standard", "deep", "social_media"])
    p_batch.add_argument("--workers", type=int, default=1, help="Number of parallel workers (default: 1)")
    p_batch.add_argument(
        "--batch-size",
        type=int,
        default=32,
        dest="batch_size",
        help="Maximum inputs kept in flight at once (default: 32)",
    )
    p_batch.add_argument(
        "--stream",
        action="store_true",
        default=False,
        help="Process and export incrementally without loading the full file",
    )
    p_batch.add_argument(
        "--skip-errors",
        action="store_true",
        default=False,
        help="Skip items that fail normalization instead of aborting",
    )
    p_batch.add_argument("--progress", action="store_true", default=False, help="Show progress bar (requires tqdm)")
    p_batch.add_argument(
        "--emit-steps-trace",
        action="store_true",
        default=False,
        dest="emit_steps_trace",
        help="Include processor trace in exported output (opt-in)",
    )
    p_batch.add_argument("--retry", action="store_true", default=False, help="Retry failed items with bounded retries")
    p_batch.add_argument(
        "--max-retries", type=int, default=3, dest="max_retries", help="Maximum retries per item (default: 3)"
    )

    # ── spec ──────────────────────────────────────────────────────────────
    p_spec = sub.add_parser("spec", help="Create, validate, or run a portable pipeline specification")
    spec_sub = p_spec.add_subparsers(dest="spec_command", required=True)
    p_spec_export = spec_sub.add_parser("export", help="Export a PipelineSpec from a preset or config file")
    p_spec_export.add_argument("--config", help="JSON/YAML pipeline configuration file")
    p_spec_export.add_argument(
        "--preset",
        default="standard",
        choices=["light", "standard", "deep", "social_media"],
        help="Preset used when --config is omitted (default: standard)",
    )
    p_spec_export.add_argument("--metadata-json", help="JSON object stored as non-operational metadata")
    p_spec_export.add_argument("--output", "-o", help="Output PipelineSpec file (default: stdout)")
    p_spec_export.add_argument("--json", action="store_true", default=False, help="Print a JSON result after writing")
    p_spec_validate = spec_sub.add_parser("validate", help="Validate an existing PipelineSpec JSON file")
    p_spec_validate.add_argument("file", help="PipelineSpec JSON file")
    p_spec_validate.add_argument("--json", action="store_true", default=False)
    p_spec_run = spec_sub.add_parser("run", help="Run normalization from a PipelineSpec JSON file")
    p_spec_run.add_argument("file", help="PipelineSpec JSON file")
    p_spec_run.add_argument("text", nargs="?", help="Text to normalize (or use --text-file / stdin)")
    p_spec_run.add_argument("--text-file", "-t", dest="text_file", help="Read the input text from a UTF-8 file")
    p_spec_run.add_argument("--json", action="store_true", default=False)

    # ── stream ────────────────────────────────────────────────────────────
    p_stream = sub.add_parser("stream", help="Run resumable file-to-file normalization")
    stream_sub = p_stream.add_subparsers(dest="stream_command", required=True)
    for stream_command, help_text in (
        ("run", "Start a new streaming session"),
        ("resume", "Resume a streaming session from its checkpoint"),
    ):
        p_stream_run = stream_sub.add_parser(stream_command, help=help_text)
        p_stream_run.add_argument("--source", required=True, help="UTF-8 input file, one text item per line")
        p_stream_run.add_argument("--output", required=True, help="JSONL output file")
        p_stream_run.add_argument("--checkpoint", required=True, help="Durable checkpoint JSON file")
        p_stream_run.add_argument(
            "--preset",
            default="standard",
            choices=["light", "standard", "deep", "social_media"],
            help="Normalization preset (default: standard)",
        )
        p_stream_run.add_argument(
            "--batch-size",
            type=int,
            default=32,
            dest="batch_size",
            help="Inputs processed per checkpoint (default: 32)",
        )
        p_stream_run.add_argument("--workers", type=int, default=1, help="Number of workers (default: 1)")
        p_stream_run.add_argument(
            "--lock",
            action="store_true",
            default=False,
            dest="lock_enabled",
            help="Acquire a local advisory lock for this source/output/checkpoint tuple",
        )
        p_stream_run.add_argument(
            "--max-input-bytes",
            type=int,
            default=1024 * 1024 * 1024,
            dest="max_input_bytes",
            help="Maximum input file size (default: 1073741824)",
        )
        p_stream_run.add_argument("--json", action="store_true", default=False)

    p_stream_status = stream_sub.add_parser("status", help="Inspect a streaming checkpoint")
    p_stream_status.add_argument("--checkpoint", required=True, help="Checkpoint JSON file")
    p_stream_status.add_argument("--json", action="store_true", default=False)

    # ── serve ─────────────────────────────────────────────────────────────
    p_serve = sub.add_parser("serve", help="Run the optional HTTP normalization service")
    p_serve.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    p_serve.add_argument("--port", type=int, default=8765, help="Bind port (default: 8765)")
    p_serve.add_argument("--config", help="JSON/YAML pipeline configuration file")
    p_serve.add_argument("--spec", help="Validated PipelineSpec JSON file")
    p_serve.add_argument(
        "--preset",
        default="standard",
        choices=["light", "standard", "deep", "social_media"],
        help="Preset used when --config is omitted (default: standard)",
    )
    p_serve.add_argument(
        "--max-body-bytes",
        type=int,
        default=2_000_000,
        dest="max_body_bytes",
        help="Maximum JSON request body size (default: 2000000)",
    )
    p_serve.add_argument(
        "--reload-interval",
        type=float,
        default=0.0,
        dest="reload_interval",
        help="Poll --config for changes every N seconds; disabled by default",
    )
    p_serve.add_argument(
        "--streaming-enabled",
        action="store_true",
        default=False,
        dest="streaming_enabled",
        help="Enable the local-files /v1/stream endpoint (opt-in)",
    )
    p_serve.add_argument(
        "--streaming-root",
        dest="streaming_root",
        help="Restrict /v1/stream paths to an existing local directory (requires --streaming-enabled)",
    )

    # ── spelling ──────────────────────────────────────────────────────────
    p_spell = sub.add_parser("spelling", help="Arabic spelling report for text")
    p_spell.add_argument("text", nargs="?", help="Arabic text to check")
    p_spell.add_argument("--file", "-f", help="Input file (reads full content)")
    p_spell.add_argument("--json", action="store_true", default=False)
    # ── quality ───────────────────────────────────────────────────────────
    p_qual = sub.add_parser("quality", help="Composite Arabic text quality score")
    p_qual.add_argument("text", nargs="?", help="Arabic text to score")
    p_qual.add_argument("--file", "-f", help="Input file (reads full content)")
    p_qual.add_argument("--json", action="store_true", default=False)
    # ── profile ───────────────────────────────────────────────────────────
    p_prof = sub.add_parser("profile", help="Corpus-level batch analysis report")
    p_prof.add_argument("--file", "-f", required=True, help="One document per line")
    p_prof.add_argument("--json", action="store_true", default=False)

    # ── corpus ───────────────────────────────────────────────────────────
    p_corpus = sub.add_parser("corpus", help="Corpus-level stop-word & keyword analysis")
    p_corpus.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_corpus.add_argument(
        "--top-n", type=int, default=10, dest="top_n", help="Number of top content words to show (default: 10)"
    )
    p_corpus.add_argument("--json", action="store_true", default=False)

    # ── overlap ──────────────────────────────────────────────────────────
    p_overlap = sub.add_parser(
        "overlap", help="Pairwise lexical overlap & per-document distinctiveness across documents"
    )
    p_overlap.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_overlap.add_argument("--json", action="store_true", default=False)

    # ── batch report ─────────────────────────────────────────────────────
    p_batch = sub.add_parser(
        "batchreport", help="Corpus-wide batch report: quality bands, language/dialect mix, spelling issues"
    )
    p_batch.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_batch.add_argument("--json", action="store_true", default=False)
    # ── dedupe ────────────────────────────────────────────────────────
    p_dedupe = sub.add_parser("dedupe", help="Find exact & near-duplicate documents across a collection")
    p_dedupe.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_dedupe.add_argument(
        "--threshold",
        "-t",
        type=float,
        default=0.85,
        help="Jaccard similarity threshold (0 < t <= 1, default 0.85)",
    )
    p_dedupe.add_argument(
        "--shingles",
        "-n",
        type=int,
        default=3,
        help="Word-shingle size for the comparison (default 3)",
    )
    p_dedupe.add_argument("--json", action="store_true", default=False)
    # ── search ────────────────────────────────────────────────────────
    p_search = sub.add_parser("search", help="BM25 search: rank a corpus of documents against a query")
    p_search.add_argument("query", help="Search query (Arabic or any text)")
    p_search.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_search.add_argument(
        "--top-n",
        type=int,
        default=5,
        help="Maximum number of reported hits (default 5)",
    )
    p_search.add_argument(
        "--k1",
        type=float,
        default=1.5,
        help="BM25 term-frequency saturation (default 1.5)",
    )
    p_search.add_argument(
        "--b",
        type=float,
        default=0.75,
        help="BM25 length normalization (default 0.75)",
    )
    p_search.add_argument(
        "--keep-stopwords",
        action="store_true",
        default=False,
        help="Keep stop-word query terms",
    )
    p_search.add_argument("--json", action="store_true", default=False)
    p_cluster = sub.add_parser("cluster", help="Group a corpus of documents into deterministic vocabulary clusters")
    p_cluster.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_cluster.add_argument(
        "--threshold",
        "-t",
        type=float,
        default=0.2,
        help="Jaccard similarity a pair needs to link (default 0.2)",
    )
    p_cluster.add_argument(
        "--keep-stopwords",
        action="store_true",
        default=False,
        help="Keep stop words in the vocabulary comparison",
    )
    p_cluster.add_argument("--json", action="store_true", default=False)
    p_topicsreport = sub.add_parser(
        "topicsreport",
        help="Classify every document in a corpus by topic and aggregate the verdicts",
    )
    p_topicsreport.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_topicsreport.add_argument("--json", action="store_true", default=False)
    p_timeline = sub.add_parser(
        "timeline",
        help="Build a corpus-wide timeline from the calendar dates in every document",
    )
    p_timeline.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_timeline.add_argument("--json", action="store_true", default=False)
    p_sentimentreport = sub.add_parser(
        "sentimentreport",
        help="Corpus-wide sentiment: per-document verdicts, label distribution, dominant tone, triage entry points",
    )
    p_sentimentreport.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_sentimentreport.add_argument("--json", action="store_true", default=False)
    p_emotionsreport = sub.add_parser(
        "emotionsreport",
        help="Corpus-wide emotions: per-document verdicts, emotion totals, dominant emotion, triage entry point",
    )
    p_emotionsreport.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_emotionsreport.add_argument("--json", action="store_true", default=False)
    p_entitiesreport = sub.add_parser(
        "entitiesreport",
        help="Corpus-wide entities: per-document typed spans, type totals, dominant type, ranked mentions",
    )
    p_entitiesreport.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_entitiesreport.add_argument("--json", action="store_true", default=False)
    p_readabilityreport = sub.add_parser(
        "readabilityreport",
        help="Corpus-wide readability: per-document difficulty scores, label totals, dominant label, easiest/hardest",
    )
    p_readabilityreport.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_readabilityreport.add_argument("--json", action="store_true", default=False)
    p_dialectreport = sub.add_parser(
        "dialectreport",
        help="Corpus-wide dialect identification: per-document verdicts, label totals, register split, dominant label",
    )
    p_dialectreport.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_dialectreport.add_argument("--json", action="store_true", default=False)
    p_stylereport = sub.add_parser(
        "stylereport",
        help="Corpus-wide style: per-document register verdicts, label totals, register split, dominant label",
    )
    p_stylereport.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_stylereport.add_argument("--json", action="store_true", default=False)
    p_keywordreport = sub.add_parser(
        "keywordreport",
        help=(
            "Corpus-wide keywords: per-document keyword verdicts, ranked vocabulary table, "
            "shared terms, dominant term"
        ),
    )
    p_keywordreport.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_keywordreport.add_argument("--json", action="store_true", default=False)
    p_complexityreport = sub.add_parser(
        "complexityreport",
        help=(
            "Corpus-wide morphological complexity: per-document verdicts, label totals, "
            "dominant label, most/least complex triage"
        ),
    )
    p_complexityreport.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_complexityreport.add_argument("--json", action="store_true", default=False)
    p_qualityreport = sub.add_parser(
        "qualityreport",
        help=(
            "Corpus-wide quality assessment: per-document verdicts, band totals, "
            "component means, weakest/strongest component, best/worst triage"
        ),
    )
    p_qualityreport.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_qualityreport.add_argument("--json", action="store_true", default=False)
    p_summaryreport = sub.add_parser(
        "summaryreport",
        help=(
            "Corpus-wide extractive summarization: per-document summaries, aggregate "
            "compression, most verbose/succinct triage, dominant keywords"
        ),
    )
    p_summaryreport.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_summaryreport.add_argument("--json", action="store_true", default=False)
    p_spellingreport = sub.add_parser(
        "spellingreport",
        help=(
            "Corpus-wide spelling: per-document verdicts, error rate, dominant "
            "corrections, most error prone/cleanest triage"
        ),
    )
    p_spellingreport.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_spellingreport.add_argument("--json", action="store_true", default=False)
    p_fillersreport = sub.add_parser(
        "fillersreport",
        help=(
            "Corpus-wide filler noise: per-document verdicts, noise rate, dominant "
            "fillers/repetitions, most padded/cleanest triage"
        ),
    )
    p_fillersreport.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_fillersreport.add_argument("--json", action="store_true", default=False)
    p_loansreport = sub.add_parser(
        "loansreport",
        help=(
            "Corpus-wide loanwords & Latin fragments: per-document verdicts, foreign "
            "load, dominant loans/fragments, most foreign/purest triage"
        ),
    )
    p_loansreport.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_loansreport.add_argument("--json", action="store_true", default=False)
    p_rootsreport = sub.add_parser(
        "rootsreport",
        help=(
            "Corpus-wide root derivation: per-document verdicts, distinct-root "
            "vocabulary, dominant roots, richest/most-repetitive triage"
        ),
    )
    p_rootsreport.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_rootsreport.add_argument("--json", action="store_true", default=False)
    p_idiomsreport = sub.add_parser(
        "idiomsreport",
        help=(
            "Corpus-wide idioms & fixed expressions: per-document verdicts, dominant "
            "idioms/categories, most idiomatic/plainest triage"
        ),
    )
    p_idiomsreport.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_idiomsreport.add_argument("--json", action="store_true", default=False)
    p_datesreport = sub.add_parser(
        "datesreport",
        help=(
            "Corpus-wide temporal coverage: per-document date verdicts, calendar mix, "
            "dominant years, coverage window, most/least dated triage"
        ),
    )
    p_datesreport.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_datesreport.add_argument("--json", action="store_true", default=False)
    p_numbersreport = sub.add_parser(
        "numbersreport",
        help=(
            "Corpus-wide quantification: per-document number verdicts, category mix, "
            "dominant expressions, corpus density, most/least quantified triage"
        ),
    )
    p_numbersreport.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_numbersreport.add_argument("--json", action="store_true", default=False)
    p_pronounsreport = sub.add_parser(
        "pronounsreport",
        help=(
            "Corpus-wide attached pronouns: per-document pronoun verdicts, role mix, "
            "dominant forms, corpus density, most/least pronoun-rich triage"
        ),
    )
    p_pronounsreport.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_pronounsreport.add_argument("--json", action="store_true", default=False)
    p_rhythmreport = sub.add_parser(
        "rhythmreport",
        help=(
            "Corpus-wide rhythm and cadence: per-document rhythm verdicts, label mix, "
            "dominant saj rhymes, mean rhythm index, most/least rhythmic triage"
        ),
    )
    p_rhythmreport.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_rhythmreport.add_argument("--json", action="store_true", default=False)
    p_quotreport = sub.add_parser(
        "quotreport",
        help=(
            "Corpus-wide quotations and direct speech: per-document quotation verdicts, label mix, "
            "dominant conventions, recurring quoted passages, most/least quoted triage, unclosed marks"
        ),
    )
    p_quotreport.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_quotreport.add_argument("--json", action="store_true", default=False)
    p_figuratereport = sub.add_parser(
        "figuratereport",
        help=(
            "Corpus-wide rhetorical figures: per-document figure verdicts, figure-type mix, "
            "label distribution, most figurative/most literal triage"
        ),
    )
    p_figuratereport.add_argument("--file", "-f", required=True, help="Input file (one document per line)")
    p_figuratereport.add_argument("--json", action="store_true", default=False)
    p_ngrams = sub.add_parser("ngrams", help="Recurring content n-gram phrases (bigrams, trigrams, ...)")
    p_ngrams.add_argument("text", nargs="?", help="Arabic text to analyze (or use --file / stdin)")
    p_ngrams.add_argument("--file", "-f", help="Input file (reads full content)")
    p_ngrams.add_argument("--n", type=int, default=2, help="N-gram window size (default: 2)")
    p_ngrams.add_argument("--top-n", type=int, default=20, help="Number of top n-grams (default: 20)")
    p_ngrams.add_argument("--raw", action="store_true", default=False, help="Keep stop-word n-grams (raw view)")
    p_ngrams.add_argument("--json", action="store_true", default=False)
    # ── collocations ──────────────────────────────────────────────────
    p_colloc = sub.add_parser("collocations", help="Statistically significant adjacent word pairs (PMI)")
    p_colloc.add_argument("text", nargs="?", help="Arabic text to analyze (or use --file / stdin)")
    p_colloc.add_argument("--file", "-f", help="Input file (reads full content)")
    p_colloc.add_argument("--top-n", type=int, default=10, help="Number of top pairs (default: 10)")
    p_colloc.add_argument("--min-count", type=int, default=2, help="Minimum pair occurrences (default: 2)")
    p_colloc.add_argument(
        "--keep-stopwords", action="store_true", default=False, help="Keep pairs containing stop words"
    )
    p_colloc.add_argument("--json", action="store_true", default=False)
    # ── concordance ───────────────────────────────────────────────────
    p_conc = sub.add_parser("concordance", help="Keyword-in-context (KWIC) lines with char offsets")
    p_conc.add_argument("text", nargs="?", help="Arabic text to analyze (or use --file / stdin)")
    p_conc.add_argument("keyword", help="Keyword to locate (whole-word, diacritics-insensitive)")
    p_conc.add_argument("--file", "-f", help="Input file (reads full content)")
    p_conc.add_argument("--width", type=int, default=5, help="Context words on each side (default: 5)")
    p_conc.add_argument("--max-lines", type=int, default=20, help="Maximum lines (default: 20)")
    p_conc.add_argument("--json", action="store_true", default=False)

    # ── add --workers to normalize ────────────────────────────────────────
    p_norm.add_argument("--workers", type=int, default=1, help="Number of parallel workers (default: 1)")

    # ── entities ──────────────────────────────────────────────────────────
    p_ent = sub.add_parser("entities", help="Extract named entities from Arabic text")
    p_ent.add_argument("text", nargs="?", help="Arabic text to analyze (or use --file / stdin)")
    p_ent.add_argument("--file", "-f", help="Input file (reads full content)")
    p_ent.add_argument("--json", action="store_true", default=False)

    # ── topics ────────────────────────────────────────────────────────────
    p_top = sub.add_parser("topics", help="Classify the topic of Arabic text")
    p_top.add_argument("text", nargs="?", help="Arabic text to classify (or use --file / stdin)")
    p_top.add_argument("--file", "-f", help="Input file (reads full content)")
    p_top.add_argument("--json", action="store_true", default=False)

    # ── pronouns ──────────────────────────────────────────────────────────
    p_pro = sub.add_parser("pronouns", help="Decompose Arabic clitics and attached pronouns")
    p_pro.add_argument("text", nargs="?", help="Arabic word or sentence (or use --file / stdin)")
    p_pro.add_argument("--file", "-f", help="Input file (one word per line)")
    p_pro.add_argument("--json", action="store_true", default=False)

    # ── idioms ────────────────────────────────────────────────────────────
    p_idi = sub.add_parser("idioms", help="Detect Arabic idioms and fixed expressions")
    p_idi.add_argument("text", nargs="?", help="Arabic text to analyze (or use --file / stdin)")
    p_idi.add_argument("--file", "-f", help="Input file (reads full content)")
    p_idi.add_argument("--json", action="store_true", default=False)

    # ── snapshot ──────────────────────────────────────────────────────────
    p_snap = sub.add_parser("snapshot", help="Save or restore a pipeline configuration snapshot")
    snap_sub = p_snap.add_subparsers(dest="snapshot_command", required=True)
    p_snap_save = snap_sub.add_parser("save", help="Save the current config to a snapshot file")
    p_snap_save.add_argument("--output", "-o", required=True, help="Snapshot output file (JSON)")
    p_snap_save.add_argument(
        "--preset",
        default="standard",
        choices=["light", "standard", "deep", "social_media"],
        help="Pipeline preset (default: standard)",
    )
    p_snap_save.add_argument("--json", action="store_true", default=False, help="Print the snapshot JSON after saving")
    p_snap_restore = snap_sub.add_parser("restore", help="Restore and print a snapshot file")
    p_snap_restore.add_argument("--input", "-i", required=True, help="Snapshot input file (JSON)")
    p_snap_restore.add_argument("--json", action="store_true", default=False)
    # ── frequency profile ─────────────────────────────────────────────────
    p_freq = sub.add_parser("freqprofile", help="Vocabulary frequency and diversity profile")
    p_freq.add_argument("text", nargs="?", help="Arabic text to analyze (or use --file / stdin)")
    p_freq.add_argument("--file", "-f", help="Input file (reads full content)")
    p_freq.add_argument("--top-n", type=int, default=10, help="Number of top words (default: 10)")
    p_freq.add_argument("--json", action="store_true", default=False)
    # ── coherence ─────────────────────────────────────────────────────────
    p_coh = sub.add_parser("coherence", help="Deterministic Arabic text coherence score")
    p_coh.add_argument("text", nargs="?", help="Arabic text to analyze (or use --file / stdin)")
    p_coh.add_argument("--file", "-f", help="Input file (reads full content)")
    p_coh.add_argument("--json", action="store_true", default=False)
    # ── style ─────────────────────────────────────────────────────────────
    p_style = sub.add_parser("style", help="Arabic register (formal / informal / digital) analysis")
    p_style.add_argument("text", nargs="?", help="Arabic text to analyze (or use --file / stdin)")
    p_style.add_argument("--file", "-f", help="Input file (reads full content)")
    p_style.add_argument("--json", action="store_true", default=False)
    # ── emotions ──────────────────────────────────────────────────────────
    p_em = sub.add_parser("emotions", help="Detect emotions (Plutchik-style) in Arabic text")
    p_em.add_argument("text", nargs="?", help="Arabic text to analyze (or use --file / stdin)")
    p_em.add_argument("--file", "-f", help="Input file (reads full content)")
    p_em.add_argument("--json", action="store_true", default=False)
    # ── profile ───────────────────────────────────────────────────────────
    p_prof2 = sub.add_parser("textprofile", help="Composite one-pass text profiling report")
    p_prof2.add_argument("text", nargs="?", help="Arabic text to analyze (or use --file / stdin)")
    p_prof2.add_argument("--file", "-f", help="Input file (reads full content)")
    p_prof2.add_argument(
        "--axes",
        nargs="*",
        default=None,
        help="Subset of axes (sentiment coherence quality readability style emotions word_frequency topics)",
    )
    p_prof2.add_argument("--json", action="store_true", default=False)
    # ── rhythm ────────────────────────────────────────────────────────────
    p_rhy = sub.add_parser("rhythm", help="Arabic rhythmic patterns (saj', balance, repetition)")
    p_rhy.add_argument("text", nargs="?", help="Arabic text to analyze (or use --file / stdin)")
    p_rhy.add_argument("--file", "-f", help="Input file (reads full content)")
    p_rhy.add_argument("--json", action="store_true", default=False)
    # ── figurate ──────────────────────────────────────────────────────────
    p_fig = sub.add_parser("figurate", help="Detect Arabic rhetorical figures (simile, antithesis, ...)")
    p_fig.add_argument("text", nargs="?", help="Arabic text to analyze (or use --file / stdin)")
    p_fig.add_argument("--file", "-f", help="Input file (reads full content)")
    p_fig.add_argument("--json", action="store_true", default=False)
    # ── numbers ───────────────────────────────────────────────────────────
    p_num = sub.add_parser("numbers", help="Extract and classify Arabic numbers, percentages, currencies")
    p_num.add_argument("text", nargs="?", help="Arabic text to analyze (or use --file / stdin)")
    p_num.add_argument("--file", "-f", help="Input file (reads full content)")
    p_num.add_argument("--json", action="store_true", default=False)
    # ── dates ─────────────────────────────────────────────────────────────
    p_dat = sub.add_parser("dates", help="Extract Arabic calendar dates (Hijri + Gregorian) and convert to ISO")
    p_dat.add_argument("text", nargs="?", help="Arabic text to analyze (or use --file / stdin)")
    p_dat.add_argument("--file", "-f", help="Input file (reads full content)")
    p_dat.add_argument("--json", action="store_true", default=False)
    # ── quotation ─────────────────────────────────────────────────────────
    p_quo = sub.add_parser("quotation", help="Analyze Arabic quotation environments (direct speech, reports)")
    p_quo.add_argument("text", nargs="?", help="Arabic text to analyze (or use --file / stdin)")
    p_quo.add_argument("--file", "-f", help="Input file (reads full content)")
    p_quo.add_argument("--json", action="store_true", default=False)
    # ── loans ─────────────────────────────────────────────────────────────
    p_loa = sub.add_parser("loans", help="Detect Arabicised loanwords and Latin-script fragments")
    p_loa.add_argument("text", nargs="?", help="Arabic text to analyze (or use --file / stdin)")
    p_loa.add_argument("--file", "-f", help="Input file (reads full content)")
    p_loa.add_argument("--json", action="store_true", default=False)
    # ── roots ─────────────────────────────────────────────────────────────
    p_roo = sub.add_parser("roots", help="Arabic trilateral-root derivation density profile")
    p_roo.add_argument("text", nargs="?", help="Arabic text to analyze (or use --file / stdin)")
    p_roo.add_argument("--file", "-f", help="Input file (reads full content)")
    p_roo.add_argument("--json", action="store_true", default=False)
    # ── contrast ──────────────────────────────────────────────────────────
    p_con = sub.add_parser("contrast", help="Detect Arabic antonym pairs (تضاد / طباق)")
    p_con.add_argument("text", nargs="?", help="Arabic text to analyze (or use --file / stdin)")
    p_con.add_argument("--file", "-f", help="Input file (reads full content)")
    p_con.add_argument("--json", action="store_true", default=False)
    # ── report ────────────────────────────────────────────────────────────
    p_rep = sub.add_parser(
        "report",
        help=(
            "One-call composite full-picture digest "
            "(topic, sentiment, emotion, entities, keywords, readability, style, summary)"
        ),
    )
    p_rep.add_argument("text", nargs="?", help="Arabic text to analyze (or use --file / stdin)")
    p_rep.add_argument("--file", "-f", help="Input file (reads full content)")
    p_rep.add_argument("--top-n", type=int, default=5, help="Keywords to keep (default 5)")
    p_rep.add_argument("--max-sentences", type=int, default=2, help="Maximum summary sentences (default 2)")
    p_rep.add_argument("--json", action="store_true", default=False)
    # ── fillers ───────────────────────────────────────────────────────────
    p_fil = sub.add_parser("fillers", help="Detect filler phrases and word repetition")
    p_fil.add_argument("text", nargs="?", help="Arabic text to analyze (or use --file / stdin)")
    p_fil.add_argument("--file", "-f", help="Input file (reads full content)")
    p_fil.add_argument("--json", action="store_true", default=False)
    # ── complexity ────────────────────────────────────────────────────────
    p_cpx = sub.add_parser("complexity", help="Morphological complexity and word-length profile")
    p_cpx.add_argument("text", nargs="?", help="Arabic text to analyze (or use --file / stdin)")
    p_cpx.add_argument("--file", "-f", help="Input file (reads full content)")
    p_cpx.add_argument("--json", action="store_true", default=False)
    # ── rhetorical questions ──────────────────────────────────────────────
    p_rqs = sub.add_parser("rquestions", help="Detect rhetorical and interrogative questions in Arabic text")
    p_rqs.add_argument("text", nargs="?", help="Arabic text to analyze (or use --file / stdin)")
    p_rqs.add_argument("--file", "-f", help="Input file (reads full content)")
    p_rqs.add_argument("--json", action="store_true", default=False)
    # ── anaphora / cohesion ───────────────────────────────────────────────
    p_ana = sub.add_parser("anaphora", help="Arabic anaphora and cross-sentence cohesion analysis")
    p_ana.add_argument("text", nargs="?", help="Arabic text to analyze (or use --file / stdin)")
    p_ana.add_argument("--file", "-f", help="Input file (reads full content)")
    p_ana.add_argument("--json", action="store_true", default=False)

    # ── wordplay / jinās ─────────────────────────────────────────────────
    p_wpl = sub.add_parser("wordplay", help="Detect Arabic wordplay (jinās, saj', puns)")
    p_wpl.add_argument("text", nargs="?", help="Arabic text to analyze (or use --file / stdin)")
    p_wpl.add_argument("--file", "-f", help="Input file (reads full content)")
    p_wpl.add_argument("--json", action="store_true", default=False)

    # ── chunk / LLM-ready pieces ───────────────────────────────────────
    p_chunk = sub.add_parser(
        "chunk",
        help="Split long Arabic text into LLM-ready chunks (sentence-aware, optional overlap)",
    )
    p_chunk.add_argument("text", nargs="?", help="Arabic text to chunk (or use --file / stdin)")
    p_chunk.add_argument("--file", "-f", help="Input file (reads full content)")
    p_chunk.add_argument("--max-tokens", type=int, default=512, help="Max whitespace tokens per chunk (default: 512)")
    p_chunk.add_argument(
        "--overlap-tokens",
        type=int,
        default=0,
        help="Tokens repeated at the start of the next chunk (default: 0)",
    )
    p_chunk.add_argument(
        "--no-sentences",
        action="store_true",
        default=False,
        help="Hard-split at word boundaries instead of respecting sentences",
    )
    p_chunk.add_argument("--json", action="store_true", default=False)

    # ── diagnose / pre-flight text check ─────────────────────────────
    p_diag = sub.add_parser(
        "diagnose",
        help="Diagnose Arabic text: flag issues and recommend a normalization call",
    )
    p_diag.add_argument("text", nargs="?", help="Arabic text to diagnose (or use --file / stdin)")
    p_diag.add_argument("--file", "-f", help="Input file (reads full content)")
    p_diag.add_argument("--json", action="store_true", default=False)

    # ── extract / pull entities out of Arabic text ─────────────────────
    p_ext = sub.add_parser(
        "extract",
        help="Extract urls, emails, html, mentions, hashtags, emojis, arabizi and numbers",
    )
    p_ext.add_argument("text", nargs="?", help="Arabic text to extract from (or use --file / stdin)")
    p_ext.add_argument("--file", "-f", help="Input file (reads full content)")
    p_ext.add_argument(
        "--kinds",
        "-k",
        default="",
        help="Comma-separated kinds to extract (default: all); "
        "valid: urls, emails, html, mentions, hashtags, emojis, arabizi, numbers",
    )
    p_ext.add_argument("--json", action="store_true", default=False)

    # ── redact / mask entities with AI-friendly tokens ────────────────
    p_red = sub.add_parser(
        "redact",
        help="Mask urls, emails, html, mentions, hashtags, emojis, arabizi and numbers with tokens like [EMAIL]",
    )
    p_red.add_argument("text", nargs="?", help="Arabic text to redact (or use --file / stdin)")
    p_red.add_argument("--file", "-f", help="Input file (reads full content)")
    p_red.add_argument(
        "--kinds",
        "-k",
        default="",
        help="Comma-separated kinds to redact (default: all); "
        "valid: urls, emails, html, mentions, hashtags, emojis, arabizi, numbers",
    )
    p_red.add_argument(
        "--replacement",
        "-r",
        default=None,
        help="Uniform replacement token for every entity (default: per-kind tokens like [EMAIL])",
    )
    p_red.add_argument("--json", action="store_true", default=False)

    # ── explain / per-processor normalization trace ──────────────────────
    p_expl = sub.add_parser(
        "explain",
        help="Per-processor before/after trace of normalization on real input",
    )
    p_expl.add_argument("text", nargs="?", help="Arabic text to explain (or use --file / stdin)")
    p_expl.add_argument("--file", "-f", help="Input file (reads full content)")
    p_expl.add_argument(
        "--preset",
        default="standard",
        help="Pipeline preset: light, standard (default), deep, social_media",
    )
    p_expl.add_argument(
        "--changed-only",
        action="store_true",
        default=False,
        help="Show only processors that modified the text",
    )
    p_expl.add_argument("--json", action="store_true", default=False)

    # ── buckwalter / ASCII transliteration ─────────────────────────────
    p_bkw = sub.add_parser(
        "buckwalter",
        help="Arabic to Buckwalter transliteration and back (standard ASCII scheme)",
    )
    p_bkw.add_argument("text", nargs="?", help="Text to transliterate (or use --file / stdin)")
    p_bkw.add_argument("--file", "-f", help="Input file (reads full content)")
    p_bkw.add_argument(
        "--decode",
        action="store_true",
        default=False,
        help="Decode Buckwalter to Arabic script instead of encoding",
    )
    p_bkw.add_argument("--json", action="store_true", default=False)

    p_lem = sub.add_parser(
        "lemmatize",
        help="Lemmatize Arabic words (builtin / alma / camel / farasa backends)",
    )
    p_lem.add_argument("text", nargs="?", help="Arabic word or text to lemmatize (or use --file / stdin)")
    p_lem.add_argument("--file", "-f", help="Input file (reads full content)")
    p_lem.add_argument(
        "--backend",
        "-b",
        default="builtin",
        help="Lemmatizer backend: builtin (default), alma, sinatools, camel, farasa",
    )
    p_lem.add_argument(
        "--list-backends",
        action="store_true",
        default=False,
        help="Show every registered backend and whether it is installed, then exit",
    )
    p_lem.add_argument("--json", action="store_true", default=False)

    p_stem = sub.add_parser(
        "stem",
        help="Stem Arabic words (builtin / tashaphyne / arlstem / arlstem2 / farasa backends)",
    )
    p_stem.add_argument("text", nargs="?", help="Arabic word or text to stem (or use --file / stdin)")
    p_stem.add_argument("--file", "-f", help="Input file (reads full content)")
    p_stem.add_argument(
        "--backend",
        "-b",
        default="builtin",
        help="Stemmer backend: builtin (default), tashaphyne, arlstem, arlstem2, farasa",
    )
    p_stem.add_argument(
        "--detail",
        action="store_true",
        default=False,
        help="Show detailed per-word results (stem + root/prefix/suffix when the backend reports them)",
    )
    p_stem.add_argument(
        "--list-backends",
        action="store_true",
        default=False,
        help="Show every registered backend and whether it is installed, then exit",
    )
    p_stem.add_argument("--json", action="store_true", default=False)
    return parser


def _cmd_style(args: argparse.Namespace) -> int:
    """Handle the ``style`` sub-command — Arabic register analysis.

    Routes through the one-call ``style()`` surface (since 1.37.0) so the
    CLI, the surface and ``analyze_style`` can never disagree.
    """
    from aranorm.style import style

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    result = style(text)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Text        : {result.text[:80]}")
        print(f"Style index : {result.style_index:.4f} ({result.label})")
        print(
            f"Formal      : {result.signals.formal_markers:.4f}   "
            f"Colloquial  : {result.signals.colloquial_markers:.4f}   "
            f"Digital     : {result.signals.digital_signals:.4f}"
        )
        if result.formal_words:
            print(f"Formal words: {', '.join(result.formal_words[:10])}")
        if result.colloquial_words:
            print(f"Colloquial  : {', '.join(result.colloquial_words[:10])}")
        if result.elongations:
            print(f"Elongations : {', '.join(result.elongations[:10])}")
        print(f"Emoji count : {result.emoji_count}")
    return 0


def _cmd_emotions(args: argparse.Namespace) -> int:
    """Handle the ``emotions`` sub-command — Plutchik-style emotion detection."""
    from aranorm.assessment import emotions as _emotions_call

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    result = _emotions_call(text)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Text             : {result.text[:80]}")
        print(f"Dominant emotion : {result.dominant_emotion} (confidence {result.confidence:.4f})")
        print("Counts           : " + ", ".join(f"{key}={value}" for key, value in result.counts.to_dict().items()))
        matched = {key: value for key, value in result.matched_words.items() if value}
        if matched:
            print("Matched words    : " + ", ".join(f"{key}: {', '.join(value)}" for key, value in matched.items()))
    return 0


def _cmd_textprofile(args: argparse.Namespace) -> int:
    """Handle the ``textprofile`` sub-command — composite one-pass text profiling."""
    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    axes = args.axes if args.axes else None
    if axes is None:
        from aranorm.textmetrics import profile

        result = profile(text)
    else:
        from aranorm.analysis.profiler import AnalysisProfiler

        result = AnalysisProfiler(axes=axes).profile(text)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Text     : {result.text[:80]}")
        for axis_name, axis_data in result.axes.items():
            if "label" in axis_data:
                print(f"{axis_name:<16} {axis_data['label']}")
            elif "dominant_emotion" in axis_data:
                print(f"{axis_name:<16} dominant={axis_data['dominant_emotion']}")
            elif "style_index" in axis_data:
                print(f"{axis_name:<16} {axis_data['style_index']:.4f} ({axis_data['label']})")
        if result.insights:
            print("\nInsights:")
            for insight in result.insights:
                print(f"  [{insight.rule}] {insight.message}")
    return 0


def _cmd_rhythm(args: argparse.Namespace) -> int:
    """Handle the ``rhythm`` sub-command — Arabic rhythmic pattern analysis."""
    from aranorm.rhetoric import rhythm

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    result = rhythm(text)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Sentences   : {result.sentence_count}   Words : {result.word_count}")
        print(f"Rhythm idx  : {result.rhythm_index:.4f} ({result.label})")
        print(f"Saj signals : {result.saj_signals}")
        print(
            f"Balance     : {result.parallel_balance:.4f}   "
            f"Repetition  : {result.repetition_density:.4f}   "
            f"Line ratio  : {result.poetic_line_ratio:.4f}"
        )
        if result.saj_pairs:
            for pair in result.saj_pairs[:5]:
                print(f"  saj' pair : {pair.clause_a!r} ≈ {pair.clause_b!r} ({pair.shared_stem})")
    return 0


def _cmd_figurate(args: argparse.Namespace) -> int:
    """Handle the ``figurate`` sub-command — rhetorical figure detection."""
    from aranorm.rhetoric import figurate

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    result = figurate(text)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Words       : {result.word_count}")
        print(f"Figure idx  : {result.figure_index:.4f} ({result.label})")
        print(f"Figures     : {', '.join(result.figures) if result.figures else '(none)'}")
        print(
            f"Counts      : simile={result.simile_count} tibaq={result.tibaq_count} "
            f"taraduf={result.taraduf_count} takrir={result.takrir_count}"
        )
        if result.takrir_words:
            print(f"Refrain     : {', '.join(result.takrir_words)}")
        if result.occurrences:
            for occurrence in result.occurrences[:5]:
                print(f"  occurrence: {occurrence.figure} ({', '.join(occurrence.words)})")
    return 0


def _cmd_numbers(args: argparse.Namespace) -> int:
    """Handle the ``numbers`` sub-command — Arabic number extraction and classification."""
    from aranorm.signals import numbers

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    result = numbers(text)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Words       : {result.word_count}")
        print(f"Western     : {result.western_count}   Arabic-Indic : {result.arabic_indic_count}")
        print(f"Written     : {result.written_count}   Percentages  : {result.percentage_count}")
        print(f"Currency    : {result.currency_count}   Mix systems  : {result.digit_system_mix}")
        print(f"Density     : {result.numeric_density:.4f}")
        if result.spans:
            for span in result.spans[:8]:
                print(f"  {span.category:<16} {span.text!r}")
    return 0


def _cmd_dates(args: argparse.Namespace) -> int:
    """Handle the ``dates`` sub-command — Arabic calendar-date extraction and conversion."""
    from aranorm.signals import dates

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    result = dates(text)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(
            f"Dates       : {result.date_count}   "
            f"(hijri={result.hijri_count}  gregorian={result.gregorian_count}  numeric={result.numeric_count})"
        )
        print(f"Words       : {result.word_count}")
        if result.years:
            print(f"Years       : {', '.join(str(y) for y in result.years)}")
        if result.dates:
            for span in result.dates[:8]:
                parts = []
                if span.gregorian_iso:
                    parts.append("greg " + span.gregorian_iso)
                if span.hijri_iso:
                    parts.append("hijri " + span.hijri_iso)
                suffix = f"  ({span.note})" if span.note else ""
                print(f"  {span.kind:<10} {span.raw!r} → {' / '.join(parts)}{suffix}")
    return 0


def _cmd_quotation(args: argparse.Namespace) -> int:
    """Handle the ``quotation`` sub-command — quotation environment analysis."""
    from aranorm.discourse import quotation

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    result = quotation(text)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Words        : {result.word_count}")
        print(f"Quotation    : {result.quotation_ratio:.4f} ({result.label})")
        types = ", ".join(f"{category}={count}" for category, count in result.quotation_types.items()) or "(none)"
        print(f"Types        : {types}")
        print(f"Partial      : {result.partial_count}")
        if result.spans:
            for span in result.spans[:8]:
                print(f"  {span.category:<16} {span.text!r}")
    return 0


def _cmd_loans(args: argparse.Namespace) -> int:
    """Handle the ``loans`` sub-command — loanword and foreign-word detection."""
    from aranorm.lexis import loans as _surface

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    result = _surface(text)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Words        : {result.word_count}")
        print(f"Loanwords    : {result.loanword_count} ({result.loanword_ratio:.4f})")
        print(f"Latin        : {result.latin_count} ({result.latin_ratio:.4f})")
        print(f"Density      : {result.foreign_density:.4f} ({result.label})")
        if result.samples:
            print(f"Samples      : {', '.join(result.samples)}")
        if result.spans:
            for span in result.spans[:8]:
                print(f"  {span.category:<18} {span.text!r}")
    return 0


def _cmd_roots(args: argparse.Namespace) -> int:
    """Handle the ``roots`` sub-command — trilateral-root derivation profile."""
    from aranorm.lexis import roots as _surface

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    result = _surface(text)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Words        : {result.root_count}")
        print(f"Unique roots : {result.unique_roots}")
        print(f"Diversity    : {result.diversity_index:.4f} ({result.label})")
        print(f"Hapax        : {result.hapax_ratio:.4f}")
        if result.top_root:
            print(f"Top root     : {result.top_root['root']} (x{result.top_root['frequency']})")
    return 0


def _cmd_contrast(args: argparse.Namespace) -> int:
    """Handle the ``contrast`` sub-command — Arabic antonym (تضاد) detection."""
    from aranorm.textanalysis import contrast as _surface

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    result = _surface(text)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Label          : {result.label}")
        print(f"Contrast pairs : {len(result.contrast_pairs)}")
        print(f"Unique pairs   : {result.unique_pairs}")
        print(f"Density        : {result.contrast_density:.4f}")
        for pair in result.contrast_pairs:
            print(f"  - {pair.member_a} ⬌ {pair.member_b} @ {pair.second_start}")
    return 0


def _cmd_report(args: argparse.Namespace) -> int:
    """Handle the ``report`` sub-command — composite full-picture digest."""
    from aranorm.reporting import report as _surface

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    result = _surface(text, top_n=args.top_n, max_sentences=args.max_sentences)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Words            : {result.word_count}")
        print(f"Sentences        : {result.sentence_count}")
        print(f"Complexity       : {result.estimated_complexity}")
        print(f"Sentiment        : {result.sentiment_label} ({result.sentiment_score:.4f})")
        print(f"Dominant emotion : {result.dominant_emotion} ({result.emotion_confidence:.4f})")
        print(f"Topic            : {result.primary_topic} ({result.topic_confidence:.4f})")
        entity_bits = ", ".join(f"{kind}:{count}" for kind, count in result.entities_by_type.items())
        print(f"Entities         : {result.entity_count}" + (f" ({entity_bits})" if entity_bits else ""))
        print(f"Keywords         : {result.keywords if result.keywords else '-'}")
        print(f"Readability      : {result.readability_label} ({result.readability_score:.2f})")
        print(f"Style            : {result.style_label}")
        print(f"Summary          : {result.summary_text if result.summary_text else '-'}")
    return 0


def _cmd_fillers(args: argparse.Namespace) -> int:
    """Handle the ``fillers`` sub-command — filler / repetition detection."""
    from aranorm.lexis import fillers as _surface

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    result = _surface(text)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Label             : {result.label}")
        print(f"Filler phrases    : {result.filler_count}")
        print(f"Repetitions       : {result.repetition_count}")
        print(f"Filler density    : {result.filler_density:.4f}")
        print(f"Repetition density: {result.repetition_density:.4f}")
        for span in result.filler_spans:
            print(f"  filler  : {span.text!r} @ {span.start}")
        for rspan in result.repetition_spans:
            print(f"  repeat  : {rspan.word!r} @ {rspan.second_start}")
    return 0


def _cmd_complexity(args: argparse.Namespace) -> int:
    """Handle the ``complexity`` sub-command — morphological complexity profile."""
    from aranorm.lexis import complexity as _surface

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    result = _surface(text)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Label           : {result.label}")
        print(f"Avg word length : {result.avg_word_length:.2f}")
        print(f"Max word length : {result.max_word_length}")
        print(f"Fused ratio     : {result.fused_ratio:.4f}")
        print(f"Word count      : {result.word_count}")
        distribution = result.length_distribution
        if distribution:
            print(
                "Distribution    : "
                + ", ".join(f"{key} letters→{value}" for key, value in sorted(distribution.items()))
            )
    return 0


# ── Entry point ────────────────────────────────────────────────────────────────


def _cmd_freqprofile(args: argparse.Namespace) -> int:
    """Handle the ``freqprofile`` sub-command — vocabulary frequency profile."""
    from aranorm.textmetrics import wordfreq

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    result = wordfreq(text, top_n=getattr(args, "top_n", 10))
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Text           : {result.original_text[:80]}")
        print(f"Tokens         : {result.total_tokens}")
        print(f"Unique types   : {result.unique_types}")
        print(f"TTR            : {result.type_token_ratio:.4f}")
        print(f"Corrected TTR  : {result.corrected_ttr:.4f}")
        print(f"Root TTR       : {result.root_ttr:.4f}")
        print(f"Lexical density: {result.lexical_density:.4f}")
        if result.zipf_exponent is not None:
            print(f"Zipf exponent  : {result.zipf_exponent:.4f}")
        if result.frequency_table:
            print("\nTop words:")
            for entry in result.frequency_table[: args.top_n]:
                print(f"  #{entry.rank:<3} {entry.word:<15} x{entry.count:<4} " f"({entry.relative_frequency:.2%})")
    return 0


def _cmd_coherence(args: argparse.Namespace) -> int:
    """Handle the ``coherence`` sub-command — deterministic coherence score."""
    from aranorm.discourse import coherence

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    result = coherence(text)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Text       : {result.text[:80]}")
        print(f"Score      : {result.score:.4f} ({result.label})")
        print(f"Sentences  : {result.sentence_count}")
        print(f"Connectives: {result.connective_count}")
        if result.breakdown:
            print("\nAxis breakdown:")
            for item in result.breakdown:
                print(f"  {item.axis:<20} {item.value:.4f} (weight {item.weight})")
    return 0


# @@@ R17_WP2_CLI_MARKER


def _cmd_spelling(args: argparse.Namespace) -> int:
    """Handle the ``spelling`` sub-command — spelling report for text."""
    from aranorm.signals import spelling

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1

    report = spelling(text)

    if args.json:
        print(
            json.dumps(
                report.to_dict(),
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(f"Original   : {report.original_text}")
        print(f"Corrected  : {report.corrected_text}")
        print(f"Words      : {report.total_words}")
        print(f"Issues     : {report.spelling_issues_found} ({report.unique_issues} unique)")
        print(f"Correct    : {report.correct_ratio:.0%}")
        if report.corrections:
            print("\nCorrections:")
            for correction in report.corrections:
                print(
                    f"  {correction.word} -> {correction.replacement} " f"(x{correction.count}, {correction.category})"
                )
        if report.category_distribution:
            print("\nCategory distribution:")
            for category, count in sorted(report.category_distribution.items(), key=lambda item: -item[1]):
                print(f"  {category}: {count}")
    return 0


def _cmd_quality(args: argparse.Namespace) -> int:
    """Handle the ``quality`` sub-command — composite quality score for text."""
    from aranorm.textmetrics import quality

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1

    result = quality(text)

    if args.json:
        print(
            json.dumps(
                result.to_dict(),
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(f"Quality score : {result.score}/100 ({result.label})")
        print("\nComponents:")
        for component in result.components:
            print(f"  {component.name}: {component.score:.1f} (weight {component.weight:.0%})")
        if result.issues:
            print("\nIssues:")
            for issue in result.issues:
                print(f"  - {issue}")
        if result.suggestions:
            print("\nSuggestions:")
            for suggestion in result.suggestions:
                print(f"  * {suggestion}")
    return 0


def _cmd_profile(args: argparse.Namespace) -> int:
    """Handle the ``profile`` sub-command — corpus-level batch analysis."""
    from aranorm.analysis.batch_analysis import analyze_batch

    try:
        with open(args.file, encoding="utf-8") as fh:
            docs = [line.rstrip("\n") for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    if not docs:
        print("Error: input file is empty.", file=sys.stderr)
        return 1

    report = analyze_batch(docs)

    if args.json:
        print(
            json.dumps(
                report.to_dict(),
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(f"Texts        : {report.texts_count}")
        print(f"Total words  : {report.total_tokens}")
        print(f"Total chars  : {report.total_chars}")
        print(f"Avg quality  : {report.avg_quality_score}/100")
        print(f"Lexical div. : {report.corpus_lexical_diversity:.4f}")
        print(f"Unique words : {report.unique_words}")
        print(f"Readability  : {report.avg_readability}/100")
        print(f"Spelling     : {report.spelling_issues_total} issue(s)")
        print("\nQuality distribution:")
        for band, count in report.quality_distribution.to_dict().items():
            print(f"  {band}: {count}")
        if report.language_distribution:
            print("\nLanguage distribution:")
            for label, count in sorted(report.language_distribution.items(), key=lambda item: -item[1]):
                print(f"  {label}: {count}")
        if report.dialect_distribution:
            print("\nDialect distribution:")
            for label, count in sorted(report.dialect_distribution.items(), key=lambda item: -item[1]):
                print(f"  {label}: {count}")
        if report.top_issues:
            print("\nTop spelling issues:")
            for issue in report.top_issues[:5]:
                print(f"  {issue['correction']} (x{issue['count']})")
        print("\nRecommendations:")
        for recommendation in report.recommendations:
            print(f"  * {recommendation}")
    return 0


def _cmd_entities(args: argparse.Namespace) -> int:
    """Handle the ``entities`` sub-command — named entity extraction."""
    from aranorm.understanding import entities as _entities_call

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()

    result = _entities_call(text)

    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Text        : {result.original_text[:80]}")
        print(f"Entities    : {result.entity_count}")
        print(f"Persons     : {result.person_count}")
        print(f"Locations   : {result.location_count}")
        print(f"Orgs        : {result.organization_count}")
        print(f"Money       : {result.money_count}")
        print(f"Dates       : {result.date_count}")
        print(f"Phones      : {result.phone_count}")
        if result.entities:
            print("\nDetected entities:")
            for entity in result.entities:
                print(f"  [{entity.entity_type}] {entity.text} ({entity.start}:{entity.end})")
    return 0


def _cmd_topics(args: argparse.Namespace) -> int:
    """Handle the ``topics`` sub-command — topic classification."""
    from aranorm.understanding import topics as _topics_call

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()

    result = _topics_call(text)

    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Text          : {result.original_text[:80]}")
        print(f"Primary topic : {result.primary_topic}")
        print(f"Score         : {result.primary_score:.1f}")
        print(f"Confidence    : {result.confidence:.0%}")
        print(f"Topic words   : {result.topic_word_count} / {result.word_count}")
        print("\nTop topics:")
        for topic in result.top_topics:
            scores = [score for score in result.scores if score.topic == topic]
            if scores:
                print(f"  {topic}: {scores[0].score:.1f} (coverage {scores[0].coverage:.0%})")
    return 0


def _cmd_pronouns(args: argparse.Namespace) -> int:
    """Handle the ``pronouns`` sub-command — clitic and pronoun decomposition."""
    from aranorm.analysis.pronoun_analyzer import PronounAnalyzer

    analyzer = PronounAnalyzer()
    tokens: List[str] = []
    if args.text:
        tokens = [args.text]
    elif args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                tokens = [line.rstrip("\n").strip() for line in fh if line.strip()]
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    else:
        tokens = [line.rstrip("\n").strip() for line in sys.stdin if line.strip()]

    results = analyzer.analyze_tokens(tokens)

    if args.json:
        print(json.dumps([r.to_dict() for r in results], ensure_ascii=False, indent=2))
    else:
        for r in results:
            role = f" [{r.pronoun_role}]" if r.has_pronoun else ""
            print(f"{r.original_token} -> stem={r.stem!r}{role}  prefix={r.prefixes} suffix={r.suffixes}")
    return 0


def _cmd_idioms(args: argparse.Namespace) -> int:
    """Handle the ``idioms`` sub-command — idiom and fixed expression detection."""
    from aranorm.textmetrics import idioms

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()

    result = idioms(text)

    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Text         : {result.original_text[:80]}")
        print(f"Idioms found : {result.idiom_count} ({len(result.unique_idioms)} unique)")
        if result.idioms:
            print("\nDetected idioms:")
            for idiom in result.idioms:
                print(f"  [{idiom.category}] {idiom.text} -> {idiom.canonical} ({idiom.start}:{idiom.end})")
    return 0


def _cmd_rquestions(args: argparse.Namespace) -> int:
    """Handle the ``rquestions`` sub-command — rhetorical question detection."""
    from aranorm.discourse import rquestions

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    result = rquestions(text)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Text         : {result.questions[0].text[:80] if result.questions else ''}")
        print(f"Questions    : {len(result.questions)} ({result.label})")
        print(
            f"Inversion    : {result.inversion_questions}   "
            f"Direct       : {result.direct_questions}   "
            f"Markers      : {result.rhetorical_markers}"
        )
        print(f"Density      : {result.question_density:.4f} per 100 words")
        for question in result.questions[:10]:
            print(f"  [{question.question_type}] {question.text} ({question.start}:{question.end})")
    return 0


def _cmd_anaphora(args: argparse.Namespace) -> int:
    """Handle the ``anaphora`` sub-command — anaphora and cohesion analysis."""
    from aranorm.discourse import anaphora

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    result = anaphora(text)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Text         : {result.attached_pronouns[0].text[:80] if result.attached_pronouns else ''}")
        print(f"Label        : {result.label}")
        print(
            f"Attached     : {result.attached_pronoun_count}   "
            f"Independent  : {result.independent_pronoun_count}   "
            f"Demonstrative: {result.demonstrative_count}   "
            f"Relative     : {result.relative_reference_count}"
        )
        print(
            f"Re-mentions  : {result.lexical_remention_count}  |  "
            f"Cohesion     : {result.cohesion_score:.4f}  |  "
            f"Density      : {result.reference_density:.4f} per 100 words"
        )
        print(f"Words        : {result.word_count}  |  Sentences  : {result.sentence_count}")
        if result.lexical_rementions:
            print(f"Re-mentioned : {', '.join(result.lexical_rementions[:10])}")
    return 0


def _cmd_wordplay(args: argparse.Namespace) -> int:
    """Handle the ``wordplay`` sub-command — jinās / saj' / pun detection."""
    from aranorm.wordplay import wordplay

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    result = wordplay(text)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"Label            : {result.label}")
        print(f"Paronomasia pairs: {len(result.paronomasia_pairs)}")
        print(f"Jinās tām pairs  : {len(result.tamm_pairs)}")
        print(f"Saj' lines       : {result.saj_lines}")
        print(f"Pun words        : {len(result.pun_words)}")
        print(f"Wordplay density : {result.wordplay_density:.4f} per 100 words")
        print(f"Words            : {result.word_count}")
        for pair in result.paronomasia_pairs:
            print(f"  - {pair[0]} ⬌ {pair[1]}")
        for word in result.pun_words:
            print(f"  pun: {word}")
    return 0


def _cmd_chunk(args: argparse.Namespace) -> int:
    """Handle the ``chunk`` sub-command — LLM-ready chunking with exact source spans."""
    from aranorm.chunking import chunk

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    chunks = chunk(
        text,
        max_tokens=args.max_tokens,
        overlap_tokens=args.overlap_tokens,
        respect_sentences=not args.no_sentences,
    )
    if args.json:
        print(json.dumps([c.to_dict() for c in chunks], ensure_ascii=False, indent=2))
    else:
        print(f"Chunks           : {len(chunks)}")
        print(f"Max tokens       : {args.max_tokens}")
        print(f"Overlap tokens   : {args.overlap_tokens}")
        print(f"Respect sentences: {not args.no_sentences}")
        for c in chunks:
            print(f"[{c.index}] chars=[{c.char_start}:{c.char_end}] tokens={c.token_count} last={c.is_last}")
            print(f"    {c.text}")
    return 0


def _cmd_diagnose(args: argparse.Namespace) -> int:
    """Handle the ``diagnose`` sub-command — pre-flight text check + recommendation."""
    from aranorm.diagnose import diagnose

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    result = diagnose(text)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
        return 0
    fixable = result.fixable_findings
    informational = result.informational_findings
    print(f"Findings       : {len(result.findings)} total ({len(fixable)} fixable, {len(informational)} informational)")
    print(f"Clean          : {'yes' if result.is_clean else 'no'}")
    print(f"Arabic content : {'yes' if result.has_arabic else 'no'}")
    print(f"Recommendation : {result.recommendation}")
    if not result.recommendation_verified:
        print("                 (best-effort: Arabizi letters outside the transliteration map survive)")
    for finding in result.findings:
        tag = "fixable" if finding.fixable else "info"
        print(f"  - [{tag}] {finding.kind} x{finding.count}: {finding.detail}")
        if finding.example:
            print(f"      example: {finding.example!r}")
        if finding.remedy:
            print(f"      remedy : {finding.remedy}")
    return 0


def _cmd_extract(args: argparse.Namespace) -> int:
    """Handle the ``extract`` sub-command — pull entities out of Arabic text."""
    from aranorm.extract import extract

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    kinds = tuple(k.strip() for k in args.kinds.split(",") if k.strip())
    result = extract(text, *kinds)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
        return 0
    print(f"Entities : {result.count}")
    if result.is_empty:
        print("None found.")
        return 0
    for kind, entities in result.by_kind().items():
        print(f"  {kind}:")
        for entity in entities:
            print(f"    {entity.value!r} @ [{entity.start}:{entity.end}]")
            if entity.context != entity.value:
                print(f"      context: {entity.context!r}")
    return 0


def _cmd_redact(args: argparse.Namespace) -> int:
    """Handle the ``redact`` sub-command — mask entities with AI-friendly tokens."""
    from aranorm.redact import redact

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    kinds = tuple(k.strip() for k in args.kinds.split(",") if k.strip())
    result = redact(text, *kinds, replacement=args.replacement)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
        return 0
    print(f"Redacted : {result.count}")
    print(result.redacted)
    if result.tokens:
        print("Replacements:")
        for token in result.tokens:
            print(f"  {token.kind}: {token.original!r} -> {token.token} @ [{token.start}:{token.end}]")
    return 0


def _cmd_explain(args: argparse.Namespace) -> int:
    """Handle the ``explain`` sub-command — per-processor normalization trace."""
    from aranorm.explain import explain_normalization

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    if not text.strip():
        print("Error: explain needs a text argument, --file, or stdin input", file=sys.stderr)
        return 2
    result = explain_normalization(text, preset=args.preset)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
        return 0
    print(f"Preset : {result.preset}")
    print(f"Steps  : {result.total_step_count} total, {result.changed_step_count} changed")
    print(f"Dialect: {result.dialect or '-'}")
    for step in result.steps:
        if args.changed_only and not step.changed:
            continue
        flag = "changed" if step.changed else "unchanged"
        print(f"  [{step.stage}.{step.name}] {flag} ({step.summary})")
        if step.changed:
            print(f"      before: {step.before}")
            print(f"      after : {step.after}")
    if result.msa_text is not None:
        print(f"MSA text   : {result.msa_text}")
    if result.coda_text is not None:
        print(f"CODA text  : {result.coda_text}")
    if result.stop_words_summary is not None:
        found = result.stop_words_summary["found"]
        print(f"Stop words : found {len(found)} -> {', '.join(found) if found else '-'}")
        print(f"             removed text: {result.stop_words_summary['removed_text']}")
    print(f"Final  : {result.final_text}")
    return 0


def _cmd_buckwalter(args: argparse.Namespace) -> int:
    """Handle the ``buckwalter`` sub-command — ASCII <-> Arabic transliteration."""
    from aranorm.transliteration import from_buckwalter, to_buckwalter

    text = args.text
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    if not text:
        text = sys.stdin.read()
    if not text.strip():
        print("Error: buckwalter needs a text argument, --file, or stdin input", file=sys.stderr)
        return 2
    direction = "decode" if args.decode else "encode"
    output = from_buckwalter(text) if args.decode else to_buckwalter(text)
    if args.json:
        payload = {
            "direction": direction,
            "input": text,
            "output": output,
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0
    if direction == "decode":
        print(f"Buckwalter input : {text}")
        print(f"Arabic output    : {output}")
    else:
        print(f"Arabic input     : {text}")
        print(f"Buckwalter output: {output}")
    return 0


def _cmd_snapshot(args: argparse.Namespace) -> int:
    """Handle the ``snapshot`` sub-command — save or restore config snapshots."""
    from aranorm import ArabicNormalizationPipeline, PipelineConfig
    from aranorm.core.snapshot import PipelineSnapshot, snapshot_pipeline

    if args.snapshot_command == "save":
        try:
            pipeline = ArabicNormalizationPipeline(PipelineConfig(preset=args.preset))
            snapshot = snapshot_pipeline(pipeline.config)
            snapshot.save(args.output)
        except (OSError, ValueError, TypeError) as error:
            print(f"Error: could not save snapshot: {error}", file=sys.stderr)
            return 1
        if args.json:
            print(snapshot.to_json())
        else:
            print(f"Saved pipeline snapshot to {args.output}")
            print(f"AraNorm version: {snapshot.aranorm_version}")
            print(f"Preset: {snapshot.config.get('preset')}")
            if snapshot.stage_order:
                print(f"Stages: {len(snapshot.stage_order)}")
        return 0

    if args.snapshot_command == "restore":
        try:
            snapshot = PipelineSnapshot.load(args.input)
        except (OSError, ValueError, TypeError) as error:
            print(f"Error: could not load snapshot: {error}", file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps(snapshot.to_dict(), ensure_ascii=False, indent=2))
        else:
            print(f"Snapshot     : {args.input}")
            print(f"AraNorm      : {snapshot.aranorm_version}")
            print(f"Preset       : {snapshot.config.get('preset')}")
            print(f"Schema       : {snapshot.schema_version}")
            print(f"Stage order  : {', '.join(snapshot.stage_order)}")
            if snapshot.metadata:
                print(f"Metadata     : {snapshot.metadata}")
        return 0

    print("Error: a snapshot sub-command is required.", file=sys.stderr)
    return 2


def _cmd_lemmatize(args: argparse.Namespace) -> int:
    """Handle the ``lemmatize`` sub-command — word-level lemmatization."""
    from aranorm.lemmatization import available_lemmatizers, get_lemmatizer, lemmatize_detailed

    if args.list_backends:
        print(
            json.dumps(available_lemmatizers(), ensure_ascii=False, indent=2)
            if args.json
            else "\n".join(
                f"{name:<10} {'installed' if ok else 'not installed'}" for name, ok in available_lemmatizers().items()
            )
        )
        return 0

    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    elif not args.text:
        text = sys.stdin.read()
    else:
        text = args.text

    words = text.split()
    if not words:
        print("Error: no input text given.", file=sys.stderr)
        return 1

    if args.json:
        results = [lemmatize_detailed(w, backend=args.backend) for w in words]
        print(json.dumps([r.to_dict() for r in results], ensure_ascii=False, indent=2))
        return 0

    lemmatizer = get_lemmatizer(args.backend)
    if len(words) == 1:
        print(lemmatizer.lemmatize(words[0]))
        return 0
    print(lemmatizer.lemmatize_text(text))
    return 0


def _cmd_stem(args: argparse.Namespace) -> int:
    """Handle the ``stem`` sub-command — word-level light stemming."""
    from aranorm.stemming import available_stemmers, get_stemmer, stem_detailed

    if args.list_backends:
        print(
            json.dumps(available_stemmers(), ensure_ascii=False, indent=2)
            if args.json
            else "\n".join(
                f"{name:<10} {'installed' if ok else 'not installed'}" for name, ok in available_stemmers().items()
            )
        )
        return 0

    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read().rstrip("\n")
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
    elif not args.text:
        text = sys.stdin.read()
    else:
        text = args.text

    words = text.split()
    if not words:
        print("Error: no input text given.", file=sys.stderr)
        return 1

    if args.detail or args.json:
        results = [stem_detailed(w, backend=args.backend) for w in words]
        if args.json:
            print(json.dumps([r.to_dict() for r in results], ensure_ascii=False, indent=2))
        else:
            for r in results:
                extras = ""
                if r.root:
                    extras += f"  root={r.root}"
                if r.prefix is not None or r.suffix is not None:
                    extras += f"  prefix={r.prefix!r} suffix={r.suffix!r}"
                print(f"{r.word} -> {r.stem}  [{r.backend}]{extras}")
        return 0

    stemmer = get_stemmer(args.backend)
    if len(words) == 1:
        print(stemmer.stem(words[0]))
        return 0
    print(stemmer.stem_text(text))
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    """Parse arguments and dispatch to the appropriate handler."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    _handlers = {
        "normalize": _cmd_normalize,
        "stopwords": _cmd_stopwords,
        "analyze": _cmd_analyze,
        "info": _cmd_info,
        "dialect": _cmd_dialect,
        "keywords": _cmd_keywords,
        "compare": _cmd_compare,
        "similar": _cmd_similar,
        "diff": _cmd_diff,
        "tokenize": _cmd_tokenize,
        "sentiment": _cmd_sentiment,
        "version": _cmd_version,
        "describe": _cmd_describe,
        "capabilities": _cmd_capabilities,
        "chunk": _cmd_chunk,
        "plugins": _cmd_plugins,
        "readability": _cmd_readability,
        "summarize": _cmd_summarize,
        "detect": _cmd_detect,
        "batch": _cmd_batch,
        "corpus": _cmd_corpus,
        "overlap": _cmd_overlap,
        "batchreport": _cmd_batchreport,
        "dedupe": _cmd_dedupe,
        "search": _cmd_search,
        "cluster": _cmd_cluster,
        "topicsreport": _cmd_topicsreport,
        "timeline": _cmd_timeline,
        "sentimentreport": _cmd_sentimentreport,
        "emotionsreport": _cmd_emotionsreport,
        "entitiesreport": _cmd_entitiesreport,
        "readabilityreport": _cmd_readabilityreport,
        "dialectreport": _cmd_dialectreport,
        "stylereport": _cmd_stylereport,
        "keywordreport": _cmd_keywordreport,
        "complexityreport": _cmd_complexityreport,
        "qualityreport": _cmd_qualityreport,
        "summaryreport": _cmd_summaryreport,
        "spellingreport": _cmd_spellingreport,
        "fillersreport": _cmd_fillersreport,
        "loansreport": _cmd_loansreport,
        "rootsreport": _cmd_rootsreport,
        "idiomsreport": _cmd_idiomsreport,
        "datesreport": _cmd_datesreport,
        "figuratereport": _cmd_figuratereport,
        "numbersreport": _cmd_numbersreport,
        "pronounsreport": _cmd_pronounsreport,
        "rhythmreport": _cmd_rhythmreport,
        "quotreport": _cmd_quotreport,
        "ngrams": _cmd_ngrams,
        "collocations": _cmd_collocations,
        "concordance": _cmd_concordance,
        "spelling": _cmd_spelling,
        "quality": _cmd_quality,
        "profile": _cmd_profile,
        "serve": _cmd_serve,
        "stream": _cmd_stream,
        "spec": _cmd_spec,
        "entities": _cmd_entities,
        "topics": _cmd_topics,
        "pronouns": _cmd_pronouns,
        "idioms": _cmd_idioms,
        "snapshot": _cmd_snapshot,
        "freqprofile": _cmd_freqprofile,
        "coherence": _cmd_coherence,
        "style": _cmd_style,
        "emotions": _cmd_emotions,
        "textprofile": _cmd_textprofile,
        "rhythm": _cmd_rhythm,
        "figurate": _cmd_figurate,
        "numbers": _cmd_numbers,
        "dates": _cmd_dates,
        "quotation": _cmd_quotation,
        "loans": _cmd_loans,
        "roots": _cmd_roots,
        "contrast": _cmd_contrast,
        "report": _cmd_report,
        "fillers": _cmd_fillers,
        "complexity": _cmd_complexity,
        "rquestions": _cmd_rquestions,
        "anaphora": _cmd_anaphora,
        "wordplay": _cmd_wordplay,
        "diagnose": _cmd_diagnose,
        "extract": _cmd_extract,
        "redact": _cmd_redact,
        "sentences": _cmd_sentences,
        "explain": _cmd_explain,
        "buckwalter": _cmd_buckwalter,
        "lemmatize": _cmd_lemmatize,
        "stem": _cmd_stem,
    }

    handler = _handlers.get(args.command)
    if handler is None:
        parser.print_help()
        return 1

    try:
        return handler(args)
    except KeyboardInterrupt:
        return 130
    except Exception as exc:  # noqa: BLE001
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
