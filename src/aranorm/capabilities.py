"""Machine-readable capability manifest for AraNorm (since 1.22.0).

One call describes the entire library: version, every CLI command, every
one-shot analysis function, pipeline stages, presets, lemmatization and
stemming backends, exception types and the AI-facing resources (``llms.txt``,
``llms-full.txt``).  The manifest is deterministic — no timestamps, no
randomness, no environment-dependent ordering — so an AI agent can call
``aranorm.capabilities()`` once and reason about the whole toolkit, and a test
suite can assert exact equality between two manifests.

CLI quick start::

    aranorm capabilities          # human-readable summary
    aranorm capabilities --json   # the full manifest as JSON

Python quick start::

    import aranorm, json

    manifest = aranorm.capabilities()
    print(manifest.library["version"], manifest.counts["cli_commands"])
    print(json.dumps(manifest.to_dict(), ensure_ascii=False)[:200])

The manifest is versioned through :data:`MANIFEST_SCHEMA_VERSION`; consumers
should tolerate unknown keys — only additions have been made so far.
"""

from __future__ import annotations

import dataclasses
import inspect
from typing import Any, Dict, Tuple

from aranorm.transliteration import ARABIC_TO_BUCKWALTER
from aranorm.extract import EXTRACT_KINDS
from aranorm.redact import REDACT_TOKENS
from aranorm.tokenization import TOKEN_KINDS
from aranorm.analysis.entity_analyzer import ENTITY_TYPES
from aranorm.analysis.topic_classifier import ALL_TOPICS
from aranorm.stages.dialect_id import ALL_DIALECT_LABELS

MANIFEST_SCHEMA_VERSION = "1.0"

_PYPI_URL = "https://pypi.org/project/aranorm/"
_GITHUB_URL = "https://github.com/Alqudimi/AraNorm"
_DOCS_URL = _GITHUB_URL + "/tree/main/docs"
_LLMSTXT_URL = _GITHUB_URL + "/blob/main/llms.txt"
_LLMSTXT_FULL_URL = _GITHUB_URL + "/blob/main/llms-full.txt"
_AI_GUIDE_URL = _GITHUB_URL + "/blob/main/docs/ai-assistants.md"
_FAQ_URL = _GITHUB_URL + "/blob/main/docs/FAQ.md"

_LIBRARY_SUMMARY = (
    "AraNorm: a composable Arabic text normalization, analysis and morphology stack "
    "(normalize, analyze, explain, extract, tokenize, lemmatize, stem, "
    "transliterate; 66 CLI commands; Python >= 3.9, MIT)."
)

_QUICK_START_CODE = (
    "import aranorm\n"
    "result = aranorm.normalize('شلونك حبيبي؟', preset='standard')\n"
    "sentiment = aranorm.analyze_sentiment('هذا المنتج رائع جداً')\n"
    "manifest = aranorm.capabilities()  # this manifest"
)

# Curated one-line summary for every CLI sub-command.  The drift-prevention
# test (tests/test_capabilities.py) asserts that this mapping covers exactly
# the same command names as ``aranorm.cli._build_parser()`` — a new CLI
# command must be added here (and to the parser) in the same change.
_CLI_COMMAND_SUMMARIES: Dict[str, str] = {
    "analyze": "Text statistics and readability",
    "anaphora": "Arabic anaphora and cross-sentence cohesion analysis",
    "batch": "Bulk normalize with export (CSV/JSON/JSONL)",
    "batchreport": "Corpus-wide batch report: quality bands, language/dialect mix, spelling issues",
    "topicsreport": "Corpus-wide topic classification: per-document verdicts, distribution, dominant topic",
    "timeline": "Corpus-wide temporal timeline: year/month distributions, peak year, earliest/latest span",
    "sentimentreport": (
        "Corpus-wide sentiment: per-document verdicts, label distribution, " "dominant tone, triage entry points"
    ),
    "emotionsreport": (
        "Corpus-wide emotions: per-document verdicts, emotion totals, " "verdict distribution, dominant emotion"
    ),
    "entitiesreport": (
        "Corpus-wide entities: per-document typed spans, type totals, " "ranked mentions, dominant type"
    ),
    "readabilityreport": (
        "Corpus-wide readability: per-document difficulty scores, label totals, " "dominant label, easiest/hardest"
    ),
    "dialectreport": (
        "Corpus-wide dialect identification: per-document verdicts, label totals, " "register split, dominant label"
    ),
    "stylereport": (
        "Corpus-wide style: per-document register verdicts, label totals, " "register split, dominant label"
    ),
    "keywordreport": (
        "Corpus-wide keywords: per-document keyword verdicts, ranked vocabulary table, " "shared terms, dominant term"
    ),
    "complexityreport": (
        "Corpus-wide morphological complexity: per-document verdicts, label totals, "
        "dominant label, most/least complex triage"
    ),
    "qualityreport": (
        "Corpus-wide quality assessment: per-document verdicts, band totals, "
        "component means, weakest/strongest component, best/worst triage"
    ),
    "summaryreport": (
        "Corpus-wide extractive summarization: per-document summaries, aggregate "
        "compression, most verbose/succinct triage, dominant keywords"
    ),
    "spellingreport": (
        "Corpus-wide spelling: per-document verdicts, error rate, dominant "
        "corrections, most error prone/cleanest triage"
    ),
    "fillersreport": (
        "Corpus-wide filler noise: per-document verdicts, noise rate, dominant "
        "fillers/repetitions, most padded/cleanest triage"
    ),
    "loansreport": (
        "Corpus-wide loanwords & Latin fragments: per-document verdicts, foreign load, "
        "dominant loans/fragments, most foreign/purest triage"
    ),
    "rootsreport": (
        "Corpus-wide root derivation: per-document verdicts, distinct-root vocabulary, "
        "dominant roots, richest/most-repetitive triage"
    ),
    "idiomsreport": (
        "Corpus-wide idioms & fixed expressions: per-document verdicts, dominant "
        "idioms/categories, most idiomatic/plainest triage"
    ),
    "datesreport": (
        "Corpus-wide temporal coverage: per-document date verdicts, calendar mix, "
        "dominant years, coverage window, most/least dated triage"
    ),
    "figuratereport": (
        "Corpus-wide rhetorical figures: per-document figure verdicts, figure-type mix, "
        "label distribution, most figurative/most literal triage"
    ),
    "numbersreport": (
        "Corpus-wide quantification: per-document number verdicts, category mix, "
        "dominant expressions, corpus density, most/least quantified triage"
    ),
    "pronounsreport": (
        "Corpus-wide attached pronouns: per-document pronoun verdicts, role mix, "
        "dominant forms, corpus density, most/least pronoun-rich triage"
    ),
    "rhythmreport": (
        "Corpus-wide rhythm and cadence: per-document rhythm verdicts, label mix, "
        "dominant saj rhymes, mean rhythm index, most/least rhythmic triage"
    ),
    "quotreport": (
        "Corpus-wide quotations and direct speech: per-document quotation verdicts, label mix, "
        "dominant conventions, recurring quoted passages, most/least quoted triage, unclosed marks"
    ),
    "dedupe": "Find exact & near-duplicate documents across a collection (Jaccard over canonical word shingles)",
    "search": "BM25 search: rank a corpus against a query (canonical-key scoring, best-first hits with snippets)",
    "cluster": (
        "Group a corpus into deterministic vocabulary clusters "
        "(Jaccard over canonical content-word sets, singletons included)"
    ),
    "buckwalter": "Arabic to Buckwalter transliteration and back (standard ASCII scheme)",
    "capabilities": "Machine-readable capability manifest for AI agents and integrations",
    "chunk": "Split long Arabic text into LLM-ready chunks (sentence-aware, optional overlap)",
    "collocations": "Statistically significant adjacent word pairs (PMI)",
    "concordance": "Keyword-in-context (KWIC) lines with char offsets",
    "coherence": "Deterministic Arabic text coherence score",
    "compare": "Compare two Arabic texts for similarity",
    "complexity": "Morphological complexity and word-length profile",
    "contrast": "Detect Arabic antonym pairs (تضاد / طباق)",
    "corpus": "Corpus-level stop-word & keyword analysis",
    "overlap": "Pairwise lexical overlap & per-document distinctiveness across documents",
    "dates": "Extract Arabic calendar dates (Hijri + Gregorian) and convert to ISO",
    "diagnose": "Diagnose Arabic text: flag issues and recommend a normalization call",
    "describe": "Show versioned pipeline metadata",
    "detect": "Detect script / language of text",
    "dialect": "Identify dialect of Arabic text",
    "diff": "Token-level diff between two Arabic texts",
    "emotions": "Detect emotions (Plutchik-style) in Arabic text",
    "entities": "Extract named entities from Arabic text",
    "explain": "Per-processor before/after trace of normalization on real input",
    "extract": "Extract urls, emails, html, mentions, hashtags, emojis, arabizi and numbers from Arabic text",
    "figurate": "Detect Arabic rhetorical figures (simile, antithesis, ...)",
    "fillers": "Detect filler phrases and word repetition",
    "freqprofile": "Vocabulary frequency and diversity profile",
    "idioms": "Detect Arabic idioms and fixed expressions",
    "info": "Library version and data stats",
    "keywords": "Extract keywords from Arabic text",
    "lemmatize": "Lemmatize Arabic words (builtin / alma / camel / farasa backends)",
    "loans": "Detect Arabicised loanwords and Latin-script fragments",
    "normalize": "Normalize Arabic text",
    "ngrams": "Recurring content n-gram phrases (bigrams, trigrams, ...)",
    "numbers": "Extract and classify Arabic numbers, percentages, currencies",
    "plugins": "Discover processor plugins",
    "profile": "Corpus-level batch analysis report",
    "pronouns": "Decompose Arabic clitics and attached pronouns",
    "quality": "Composite Arabic text quality score",
    "quotation": "Analyze Arabic quotation environments (direct speech, reports)",
    "readability": "Compute readability score for text",
    "redact": "Mask urls, emails, html, mentions, hashtags, emojis, arabizi and numbers with AI-friendly tokens",
    "report": (
        "One-call composite full-picture digest "
        "(topic, sentiment, emotion, entities, keywords, readability, style, summary)"
    ),
    "rhythm": "Arabic rhythmic patterns (saj', balance, repetition)",
    "roots": "Arabic trilateral-root derivation density profile",
    "rquestions": "Detect rhetorical and interrogative questions in Arabic text",
    "sentiment": "Analyze sentiment of Arabic text",
    "serve": "Run the optional HTTP normalization service",
    "similar": "Pairwise similarity matrix over a collection of Arabic texts",
    "snapshot": "Save or restore a pipeline configuration snapshot",
    "spec": "Create, validate, or run a portable pipeline specification",
    "spelling": "Arabic spelling report for text",
    "stem": "Stem Arabic words (builtin / tashaphyne / arlstem / arlstem2 / farasa backends)",
    "stopwords": "Analyze stop words in text",
    "stream": "Run resumable file-to-file normalization",
    "style": "Arabic register (formal / informal / digital) analysis",
    "summarize": "Summarize Arabic text (extractive)",
    "textprofile": "Composite one-pass text profiling report",
    "tokenize": "Tokenize Arabic text into words or sentences",
    "sentences": "Split Arabic text into offset-addressable sentences (with optional tokens)",
    "topics": "Classify the topic of Arabic text",
    "version": "Print the library version and exit",
    "wordplay": "Detect Arabic wordplay (jinās, saj', puns)",
}

# The canonical pipeline stages, in execution order.  Each entry pairs the
# stage name with the class that implements it in ``aranorm.stages``.
_PIPELINE_STAGES: Tuple[Tuple[str, str], ...] = (
    ("cleaner", "ContentCleaner"),
    ("normalizer", "OrthographicNormalizer"),
    ("morphological", "MorphologicalProcessor"),
    ("dialect_id", "DialectIdentifier"),
    ("dialect_norm", "DialectNormalizer"),
    ("stop_words_stage", "StopWordsStage"),
)

# Curated preset descriptions; the drift-prevention test asserts that the
# names here match ``aranorm.Preset`` exactly.
_PRESET_DESCRIPTIONS: Dict[str, str] = {
    "light": "Minimal safe cleanup — whitespace, punctuation and digits only",
    "standard": "Balanced normalization for most pipelines — orthography + punctuation + spacing",
    "deep": "Aggressive normalization — adds non-Arabic removal and heavy cleanup",
    "social_media": "Social-media aware — keeps emojis/hashtags/mentions handling and lenient cleanup",
}


@dataclasses.dataclass(frozen=True)
class _Entry:
    """One named capability with a one-line summary."""

    name: str
    summary: str

    def to_dict(self) -> Dict[str, str]:
        return {"name": self.name, "summary": self.summary}


@dataclasses.dataclass(frozen=True)
class _StageEntry:
    """One pipeline stage with its implementing class."""

    name: str
    class_name: str
    summary: str

    def to_dict(self) -> Dict[str, str]:
        return {"name": self.name, "class": self.class_name, "summary": self.summary}


@dataclasses.dataclass(frozen=True)
class CapabilitiesManifest:
    """The full, deterministic capability manifest of the installed AraNorm."""

    library: Dict[str, str]
    install: Dict[str, str]
    counts: Dict[str, int]
    cli: Tuple[_Entry, ...]
    one_shot_analysis: Tuple[_Entry, ...]
    pipeline_stages: Tuple[_StageEntry, ...]
    presets: Tuple[_Entry, ...]
    lemmatization: Dict[str, Any]
    stemming: Dict[str, Any]
    transliteration: Dict[str, Any]
    extraction: Dict[str, Any]
    redaction: Dict[str, Any]
    tokenization: Dict[str, Any]
    summarization: Dict[str, Any]
    insights: Dict[str, Any]
    dialect_id: Dict[str, Any]
    assessment: Dict[str, Any]
    wordplay: Dict[str, Any]
    understanding: Dict[str, Any]
    style: Dict[str, Any]
    rhetoric: Dict[str, Any]
    lexis: Dict[str, Any]
    discourse: Dict[str, Any]
    signals: Dict[str, Any]
    textmetrics: Dict[str, Any]
    textanalysis: Dict[str, Any]
    reporting: Dict[str, Any]
    chunking: Dict[str, Any]
    corpus: Dict[str, Any]
    ngrams: Dict[str, Any]
    batch: Dict[str, Any]
    dedupe: Dict[str, Any]
    search: Dict[str, Any]
    cluster: Dict[str, Any]
    topics: Dict[str, Any]
    timeline: Dict[str, Any]
    corpus_sentiment: Dict[str, Any]
    corpus_emotions: Dict[str, Any]
    corpus_entities: Dict[str, Any]
    corpus_readability: Dict[str, Any]
    corpus_dialects: Dict[str, Any]
    corpus_style: Dict[str, Any]
    corpus_keywords: Dict[str, Any]
    corpus_complexity: Dict[str, Any]
    corpus_quality: Dict[str, Any]
    corpus_summarize: Dict[str, Any]
    corpus_spelling: Dict[str, Any]
    corpus_fillers: Dict[str, Any]
    corpus_loanwords: Dict[str, Any]
    corpus_roots: Dict[str, Any]
    corpus_idioms: Dict[str, Any]
    corpus_dates: Dict[str, Any]
    corpus_figurative: Dict[str, Any]
    corpus_numbers: Dict[str, Any]
    corpus_pronouns: Dict[str, Any]
    corpus_quotations: Dict[str, Any]
    corpus_rhythm: Dict[str, Any]
    exceptions: Tuple[str, ...]
    ai: Dict[str, str]

    def to_dict(self) -> Dict[str, Any]:
        """Return the manifest as a plain, JSON-serializable dictionary."""
        return {
            "manifest_schema_version": MANIFEST_SCHEMA_VERSION,
            "library": dict(self.library),
            "install": dict(self.install),
            "counts": dict(self.counts),
            "cli": [entry.to_dict() for entry in self.cli],
            "one_shot_analysis": [entry.to_dict() for entry in self.one_shot_analysis],
            "pipeline_stages": [entry.to_dict() for entry in self.pipeline_stages],
            "presets": [entry.to_dict() for entry in self.presets],
            "lemmatization": dict(self.lemmatization),
            "stemming": dict(self.stemming),
            "transliteration": dict(self.transliteration),
            "extraction": dict(self.extraction),
            "redaction": dict(self.redaction),
            "tokenization": dict(self.tokenization),
            "summarization": dict(self.summarization),
            "insights": dict(self.insights),
            "dialect_id": dict(self.dialect_id),
            "assessment": dict(self.assessment),
            "wordplay": dict(self.wordplay),
            "understanding": dict(self.understanding),
            "style": dict(self.style),
            "rhetoric": dict(self.rhetoric),
            "lexis": dict(self.lexis),
            "discourse": dict(self.discourse),
            "signals": dict(self.signals),
            "textmetrics": dict(self.textmetrics),
            "textanalysis": dict(self.textanalysis),
            "reporting": dict(self.reporting),
            "chunking": dict(self.chunking),
            "corpus": dict(self.corpus),
            "ngrams": dict(self.ngrams),
            "batch": dict(self.batch),
            "dedupe": dict(self.dedupe),
            "search": dict(self.search),
            "cluster": dict(self.cluster),
            "topics": dict(self.topics),
            "timeline": dict(self.timeline),
            "corpus_sentiment": dict(self.corpus_sentiment),
            "corpus_emotions": dict(self.corpus_emotions),
            "corpus_entities": dict(self.corpus_entities),
            "corpus_readability": dict(self.corpus_readability),
            "corpus_dialects": dict(self.corpus_dialects),
            "corpus_style": dict(self.corpus_style),
            "corpus_keywords": dict(self.corpus_keywords),
            "corpus_complexity": dict(self.corpus_complexity),
            "corpus_quality": dict(self.corpus_quality),
            "corpus_summarize": dict(self.corpus_summarize),
            "corpus_spelling": dict(self.corpus_spelling),
            "corpus_fillers": dict(self.corpus_fillers),
            "corpus_loanwords": dict(self.corpus_loanwords),
            "corpus_roots": dict(self.corpus_roots),
            "corpus_idioms": dict(self.corpus_idioms),
            "corpus_dates": dict(self.corpus_dates),
            "corpus_figurative": dict(self.corpus_figurative),
            "corpus_numbers": dict(self.corpus_numbers),
            "corpus_pronouns": dict(self.corpus_pronouns),
            "corpus_rhythm": dict(self.corpus_rhythm),
            "corpus_quotations": dict(self.corpus_quotations),
            "exceptions": list(self.exceptions),
            "ai": dict(self.ai),
        }


def _first_doc_line(obj: Any) -> str:
    """Return the first non-empty line of ``obj``'s docstring ('' if absent)."""
    doc = inspect.getdoc(obj) or ""
    for line in doc.splitlines():
        stripped = line.strip()
        if stripped:
            return stripped
    return ""


def capabilities() -> CapabilitiesManifest:
    """Build the deterministic capability manifest of the installed library.

    Every field is derived from the *installed* package at call time (version,
    exports, backends), except for the curated CLI command summaries and stage
    descriptions, which are static text guarded by drift-prevention tests.

    Returns
    -------
    CapabilitiesManifest
        Frozen manifest; call ``.to_dict()`` for a JSON-serializable payload.
    """
    import aranorm
    from aranorm import available_lemmatizers, available_stemmers
    from aranorm import exceptions as _exceptions

    one_shots = tuple(
        _Entry(name=name, summary=_first_doc_line(getattr(aranorm, name)))
        for name in sorted(n for n in dir(aranorm) if n.startswith("analyze_"))
    )

    cli_entries = tuple(
        _Entry(name=name, summary=_CLI_COMMAND_SUMMARIES[name]) for name in sorted(_CLI_COMMAND_SUMMARIES)
    )

    from aranorm import stages as _stages

    stage_entries = tuple(
        _StageEntry(name=stage_name, class_name=class_name, summary=_first_doc_line(getattr(_stages, class_name)))
        for stage_name, class_name in _PIPELINE_STAGES
    )

    preset_entries = tuple(
        _Entry(name=name, summary=_PRESET_DESCRIPTIONS[name]) for name in sorted(_PRESET_DESCRIPTIONS)
    )

    exception_names = tuple(sorted(getattr(_exceptions, "__all__", [])))

    manifest = CapabilitiesManifest(
        library={
            "name": "AraNorm",
            "version": aranorm.__version__,
            "summary": _LIBRARY_SUMMARY,
            "license": "MIT",
            "author": "Abdulaziz Mohammed Alqudimi",
            "email": "eng7mi@gmail.com",
            "python_requires": ">=3.9",
            "homepage": _GITHUB_URL,
            "pypi": _PYPI_URL,
            "documentation": _DOCS_URL,
        },
        install={"pip": "pip install aranorm"},
        counts={
            "public_exports": len(aranorm.__all__),
            "cli_commands": len(cli_entries),
            "one_shot_analysis_functions": len(one_shots),
            "analysis_toolkit_names": len(getattr(aranorm.analysis, "__all__", ())),
            "pipeline_stages": len(stage_entries),
            "presets": len(preset_entries),
            "lemmatization_backends_available": sum(1 for ok in available_lemmatizers().values() if ok),
            "stemming_backends_available": sum(1 for ok in available_stemmers().values() if ok),
            "exception_types": len(exception_names),
        },
        cli=cli_entries,
        one_shot_analysis=one_shots,
        pipeline_stages=stage_entries,
        presets=preset_entries,
        lemmatization={
            "default_backend": "builtin",
            "available_backends": available_lemmatizers(),
        },
        stemming={
            "default_backend": "builtin",
            "available_backends": available_stemmers(),
        },
        transliteration={
            "scheme": "buckwalter",
            "characters_mapped": len(ARABIC_TO_BUCKWALTER),
            "functions": ["to_buckwalter", "from_buckwalter"],
        },
        extraction={
            "kinds": list(EXTRACT_KINDS),
            "function": "extract",
        },
        redaction={
            "kinds": list(EXTRACT_KINDS),
            "function": "redact",
            "default_tokens": dict(REDACT_TOKENS),
        },
        tokenization={
            "kinds": list(TOKEN_KINDS),
            "functions": ["tokenize", "sentences"],
            "offset_addressable": True,
        },
        summarization={
            "function": "summarize",
            "method": "tfidf_extractive",
            "position_bias": True,
            "parameters": ["ratio", "max_sentences", "min_sentences", "position_weight"],
        },
        insights={
            "functions": ["sentiment", "keywords"],
            "sentiment_method": "lexicon_with_negation_and_intensifiers",
            "sentiment_labels": ["positive", "negative", "neutral"],
            "keywords_method": "stopword_filtered_tf_or_tfidf",
            "keywords_parameters": ["top_n", "min_freq", "min_word_length", "reference_corpus"],
        },
        dialect_id={
            "function": "dialect",
            "labels": sorted(ALL_DIALECT_LABELS),
            "method": "weighted_lexical_markers",
            "confidence_cap": 0.95,
            "msa_fallback_confidence": 0.4,
            "unknown_input_label": "UNK",
            "optional_model": "camel_tools",
        },
        assessment={
            "functions": ["readability", "emotions"],
            "readability_method": "multi_metric_composite_0_100",
            "readability_labels": ["very_easy", "easy", "moderate", "complex", "very_complex"],
            "readability_parameters": ["max_easy_sentence", "max_easy_word"],
            "emotions_method": "plutchik_style_lexicon_8_buckets",
            "emotions_buckets": ["joy", "sadness", "anger", "fear", "surprise", "disgust", "trust", "hope"],
            "emotions_prefix_matching": True,
        },
        wordplay={
            "functions": ["wordplay"],
            "method": "lexicon_and_pattern_wordplay_detection",
            "labels": ["playful", "moderate", "literal"],
            "kinds": ["paronomasia", "jinas_tam", "saj", "pun"],
            "density_unit": "mentions_per_100_words",
            "offsets": True,
            "deterministic": True,
        },
        understanding={
            "functions": ["entities", "topics"],
            "entity_types": list(ENTITY_TYPES),
            "topics": list(ALL_TOPICS),
            "method": "rules_and_lexicons_deterministic",
            "offset_addressable": True,
        },
        style={
            "functions": ["style"],
            "labels": ["formal", "semi_formal", "informal", "mixed", "digital"],
            "signal_families": ["formal_markers", "colloquial_markers", "digital_signals"],
            "method": "weighted_lexicon_and_pattern_register_scoring",
            "index_range": [-1.0, 1.0],
            "deterministic": True,
        },
        rhetoric={
            "functions": ["figurate", "rhythm"],
            "figurate_figures": ["tashbih", "tibaq", "taraduf", "takrir"],
            "figurate_labels": ["rich", "moderate", "plain"],
            "rhythm_labels": ["rhythmic", "semi_rhythmic", "flat"],
            "method": "rule_and_lexicon_rhetoric_and_cadence_scoring",
            "index_range": [0.0, 1.0],
            "offset_addressable": True,
            "deterministic": True,
        },
        lexis={
            "functions": ["loans", "roots", "fillers", "complexity"],
            "loans_labels": ["pure_arabic", "loanwords", "mixed"],
            "roots_labels": ["root_rich", "balanced", "sparse"],
            "fillers_labels": ["clean", "repetitive", "filler_heavy"],
            "complexity_labels": ["simple", "moderate", "complex"],
            "method": "dictionary_and_rule_lexical_texture_profiling",
            "offset_addressable": True,
            "deterministic": True,
        },
        discourse={
            "functions": ["anaphora", "coherence", "rquestions", "quotation"],
            "anaphora_labels": ["tightly-cohesive", "moderate", "loose"],
            "coherence_labels": ["strong", "moderate", "weak", "fragmented"],
            "rquestions_labels": ["interrogative-rich", "moderate", "plain"],
            "quotation_labels": ["quoted", "partially_quoted", "plain"],
            "method": "rule_reference_chain_and_cross_sentence_discourse_analysis",
            "offset_addressable": True,
            "deterministic": True,
        },
        signals={
            "functions": ["dates", "numbers", "pronouns", "spelling"],
            "date_kinds": ["hijri", "gregorian", "numeric"],
            "numeric_categories": [
                "western_digits",
                "arabic_indic_digits",
                "written_numbers",
                "percentage",
                "currency",
                "time_expression",
                "ordinal",
            ],
            "pronouns_labels": ["pronoun-rich", "moderate", "sparse"],
            "spelling_categories": ["hamza", "waw", "alef", "typo"],
            "method": "rule_and_dictionary_concrete_signal_extraction_with_offset_spans",
            "offset_addressable": True,
            "deterministic": True,
        },
        textmetrics={
            "functions": ["profile", "quality", "wordfreq", "idioms"],
            "profile_axes": 22,
            "quality_labels": ["excellent", "good", "fair", "poor"],
            "diversity_metrics": ["type_token_ratio", "corrected_ttr", "root_ttr", "lexical_density", "zipf_exponent"],
            "method": "rule_and_dictionary_composite_profiling_scoring_and_frequency_analysis",
            "offset_addressable": True,
            "deterministic": True,
        },
        textanalysis={
            "functions": ["textanalysis", "contrast"],
            "complexity_labels": ["simple", "moderate", "complex"],
            "contrast_labels": ["contrastive", "moderate", "neutral"],
            "dialect_hints": ["EGY", "GLF", "LEV", "IRQ", "NOR"],
            "method": "rule_and_dictionary_composite_text_statistics_and_antonym_detection",
            "offset_addressable": True,
            "deterministic": True,
        },
        reporting={
            "functions": ["report"],
            "composed_surfaces": [
                "textanalysis",
                "sentiment",
                "emotions",
                "entities",
                "topics",
                "keywords",
                "readability",
                "style",
                "summarize",
            ],
            "method": "rule_and_dictionary_composite_digest_over_established_one_call_surfaces",
            "deterministic": True,
        },
        chunking={
            "functions": ["chunk"],
            "defaults": {"max_tokens": 512, "overlap_tokens": 0, "respect_sentences": True},
            "method": "sentence_boundary_chunking_with_sliding_window_overlap_and_exact_source_spans",
            "offset_addressable": True,
            "empty_input": "empty list",
            "deterministic": True,
        },
        corpus={
            "functions": [
                "corpus",
                "overlap",
                "corpus_compare",
                "corpus_stopwords",
                "diff",
                "diff_from_normalization",
                "matrix",
            ],
            "defaults": {
                "corpus": {"top_n": 20},
                "corpus_stopwords": {
                    "min_doc_frequency": 2,
                    "max_doc_frequency_ratio": 0.85,
                    "min_word_length": 2,
                    "top_n": 100,
                    "exclude_known_stop_words": False,
                },
                "matrix": {"score_key": "overall_similarity"},
            },
            "engines": ["CorpusAnalyzer", "CorpusStopWordsBuilder", "TextDiffReport", "TextSimilarityMatrix"],
            "method": "corpus_level_stop_word_statistics_jaccard_overlap_token_level_diff_and_pairwise_similarity",
            "serialization": "to_dict_and_to_json_with_sorted_set_fields",
            "empty_input": "empty result with zero document_count",
            "deterministic": True,
        },
        ngrams={
            "functions": ["ngrams", "collocations", "concordance"],
            "defaults": {
                "ngrams": {"n": 2, "top_n": 20, "ignore_stopwords": True},
                "collocations": {"top_n": 10, "min_count": 2, "exclude_stopwords": True},
                "concordance": {"width": 5, "max_lines": 20},
            },
            "engines": ["NGramAnalyzer"],
            "method": "canonical_key_ngram_counting_pmi_collocation_scoring_and_kwic_concordance",
            "canonical_key": "diacritics_removed_hamza_alef_normalized_taa_marbuta_folded",
            "offset_addressable": True,
            "serialization": "to_dict_and_to_json",
            "empty_input": "zero tokens / zero pairs / match_count 0",
            "deterministic": True,
        },
        batch={
            "functions": ["batch"],
            "engines": [
                "BatchAnalyzer",
                "CorpusAnalyzer",
                "QualityScoreAnalyzer",
                "SpellingAnalyzer",
                "LanguageDetector",
            ],
            "quality_bands": {"excellent": ">= 90", "good": ">= 75", "fair": ">= 55", "poor": "< 55"},
            "distributions": {
                "language": "script-level labels (arabic / latin / mixed)",
                "dialect": "raw detector labels (arabic / arabizi / latin / mixed / numeric / unknown)",
            },
            "method": "corpus_level_aggregate_quality_language_dialect_spelling_and_lexical_diversity_profiling",
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0",
            "deterministic": True,
        },
        dedupe={
            "functions": ["dedupe"],
            "engines": ["DedupeAnalyzer"],
            "defaults": {"threshold": 0.85, "ngram_size": 3},
            "method": (
                "exact_sequence_shortcut_plus_exact_jaccard_over_canonical_word_shingles"
                "_with_loss_free_length_pruning_and_union_find_clustering"
            ),
            "canonical_key": "diacritics_removed_hamza_alef_normalized_taa_marbuta_folded",
            "pair_kinds": {"exact": "score == 1.0 (identical canonical sequences)", "near": "threshold <= score < 1.0"},
            "pruning": "loss_free (Jaccard <= min/max, identical results to brute-force all-pairs)",
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0",
            "deterministic": True,
        },
        search={
            "functions": ["search"],
            "engines": ["SearchAnalyzer"],
            "defaults": {"top_n": 5, "k1": 1.5, "b": 0.75, "include_stopwords": False},
            "method": (
                "okapi_bm25_over_canonical_tokens_lucene_idf_variant"
                "_deduplicated_stop_filtered_query_terms_best_first_ranking"
            ),
            "canonical_key": "diacritics_removed_hamza_alef_normalized_taa_marbuta_folded",
            "ranking": "descending_score_ascending_index_tie_order_top_n_truncation_with_full_matched_docs_count",
            "snippets": "original_text_window_around_best_matched_term_re_anchored_offsets",
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty result with texts_count 0",
            "deterministic": True,
        },
        cluster={
            "functions": ["cluster"],
            "engines": ["ClusterAnalyzer"],
            "defaults": {"threshold": 0.2, "keep_stopwords": False},
            "method": (
                "exact_jaccard_over_canonical_content_word_sets"
                "_stop_words_dropped_definite_article_prefixes_folded"
                "_union_find_full_partition_singletons_included"
            ),
            "canonical_key": "diacritics_removed_hamza_alef_normalized_taa_marbuta_folded",
            "clustering": "every_text_assigned_size_descending_representative_ascending_order",
            "terms": "shared_content_vocabulary_ranked_by_frequency_then_alphabetical_top_five",
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0",
            "deterministic": True,
        },
        topics={
            "functions": ["corpus_topics"],
            "engines": ["TopicCorpusAnalyzer", "TopicClassifier"],
            "defaults": {"topics": "all 13 built-in lexicons", "min_word_length": 3},
            "method": (
                "lexicon_evidence_scoring_per_document_zero_drift_with_analyze_topics"
                "_first_occurrence_distribution_and_dominant_topic"
            ),
            "per_document": "primary_topic_primary_score_confidence_top3_matched_lexicon_count",
            "aggregates": "distribution_dominant_topic_classified_unclassified_recommendations",
            "unclassified": "primary_topic_general_with_zero_evidence_honestly_reported",
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0 and dominant_topic None",
            "deterministic": True,
        },
        timeline={
            "functions": ["timeline"],
            "engines": ["TimelineAnalyzer", "DateAnalyzer"],
            "defaults": {"calendars": "hijri_gregorian_numeric", "granularity": "year_and_month"},
            "method": (
                "date_extraction_per_document_zero_drift_with_analyze_dates"
                "_chronological_year_month_distributions_peak_year_and_honest_undated_split"
            ),
            "per_document": "date_count_hijri_gregorian_numeric_years_iso_dates",
            "aggregates": "year_counts_month_counts_earliest_latest_peak_year_dated_undated_recommendations",
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0 and peak_year None",
            "deterministic": True,
        },
        corpus_sentiment={
            "functions": ["corpus_sentiment"],
            "engines": ["SentimentCorpusAnalyzer", "SentimentAnalyzer"],
            "defaults": {"lexicon": "builtin_msa_dialect", "negation_window": 3},
            "method": (
                "lexicon_scoring_per_document_zero_drift_with_analyze_sentiment"
                "_first_occurrence_label_distribution_and_dominant_label"
            ),
            "per_document": "score_label_confidence_positive_negative_intensifiers_negated_words",
            "aggregates": (
                "label_counts_dominant_label_mean_score_most_positive_most_negative" "_toned_toneless_recommendations"
            ),
            "toneless": "zero_polarity_words_honestly_reported_without_tone_evidence",
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0 and dominant_label None",
            "deterministic": True,
        },
        corpus_emotions={
            "functions": ["corpus_emotions"],
            "engines": ["EmotionCorpusAnalyzer", "EmotionAnalyzer"],
            "defaults": {"lexicon": "builtin_plutchik_eight_buckets", "prefix_matching": True},
            "method": (
                "lexicon_matching_per_document_zero_drift_with_analyze_emotions"
                "_first_occurrence_verdict_distribution_and_dominant_emotion"
            ),
            "per_document": "dominant_emotion_confidence_counts_matched_words_total_matches",
            "aggregates": (
                "emotion_counts_verdict_counts_dominant_emotion_most_emotional" "_emotional_unevidenced_recommendations"
            ),
            "unevidenced": "zero_emotion_matches_honestly_reported_without_emotion_evidence",
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0 and dominant_emotion None",
            "deterministic": True,
        },
        corpus_entities={
            "functions": ["corpus_entities"],
            "engines": ["EntityCorpusAnalyzer", "EntityAnalyzer"],
            "defaults": {"detectors": "person_location_organization_money_date_phone", "spans": "character_offsets"},
            "method": (
                "rule_based_detection_per_document_zero_drift_with_analyze_entities"
                "_ranked_surface_type_mention_table_and_dominant_type"
            ),
            "per_document": "entities_by_type_entity_count_per_type_counts_coverage_ratio",
            "aggregates": (
                "type_counts_top_entities_dominant_type_most_entities" "_evidenced_unevidenced_recommendations"
            ),
            "unevidenced": "zero_entities_honestly_reported_without_entity_evidence",
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0 and dominant_type None",
            "deterministic": True,
        },
        corpus_readability={
            "functions": ["corpus_readability"],
            "engines": ["ReadabilityCorpusAnalyzer", "ArabicReadabilityAnalyzer"],
            "defaults": {
                "score": "fars_0_100_higher_is_easier",
                "labels": "very_easy_easy_moderate_complex_very_complex",
            },
            "method": (
                "rule_based_scoring_per_document_zero_drift_with_analyze_readability"
                "_canonical_label_counts_mean_score_with_spread_and_dominant_label"
            ),
            "per_document": "score_readability_label_sentence_word_vocabulary_complexity_metrics_detail_subscores",
            "aggregates": (
                "label_counts_mean_score_score_std_mean_sentence_length_mean_type_token_ratio"
                "_dominant_label_easiest_hardest_evidenced_unevidenced_recommendations"
            ),
            "unevidenced": "empty_or_wordless_documents_honestly_reported_without_readability_evidence",
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0 and dominant_label None",
            "deterministic": True,
        },
        corpus_dialects={
            "functions": ["corpus_dialects"],
            "engines": ["DialectCorpusAnalyzer", "DialectIdentifier"],
            "defaults": {
                "labels": "egy_glf_lev_irq_nor_tun_msa_yem_sdn_mtn",
                "engine": "deterministic_weighted_lexical_markers",
            },
            "method": (
                "weighted_lexical_marker_classification_per_document_zero_drift_with_dialect"
                "_canonical_label_counts_register_split_and_dominant_label"
            ),
            "per_document": "dialect_label_confidence_is_msa",
            "aggregates": (
                "label_counts_msa_count_dialectal_count_assumed_msa_count_mean_confidence"
                "_dominant_label_most_confident_evidenced_unevidenced_recommendations"
            ),
            "unevidenced": "empty_or_non_arabic_documents_honestly_reported_without_dialect_evidence",
            "assumed_msa": "no_marker_msa_default_at_confidence_0_40_flagged_as_assumed_not_measured",
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0 and dominant_label None",
            "deterministic": True,
        },
        corpus_style={
            "functions": ["corpus_style"],
            "engines": ["StyleCorpusAnalyzer", "StyleAnalyzer"],
            "defaults": {
                "labels": "formal_semi_formal_informal_mixed_digital",
                "engine": "deterministic_lexicon_and_pattern_register_scorer",
            },
            "method": (
                "lexicon_and_pattern_register_scoring_per_document_zero_drift_with_style"
                "_canonical_label_counts_register_split_and_dominant_label"
            ),
            "per_document": "label_style_index_signals_evidence_counts",
            "aggregates": (
                "label_counts_formal_side_casual_side_mixed_count_assumed_digital_count_mean_index"
                "_dominant_label_most_formal_most_casual_evidenced_unevidenced_recommendations"
            ),
            "unevidenced": "documents_without_any_matched_marker_or_signal_honestly_reported_without_register_evidence",
            "assumed_digital": "zero_evidence_documents_read_digital_at_index_0_0_the_engine_neutral_band_default",
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0 and dominant_label None",
            "deterministic": True,
        },
        corpus_keywords={
            "functions": ["corpus_keywords"],
            "engines": ["KeywordCorpusAnalyzer", "KeywordExtractor"],
            "defaults": {
                "top_n": 10,
                "min_freq": 1,
                "min_word_length": 3,
                "engine": "stop_word_filtered_tf_scoring_with_conservative_clitic_grouping",
            },
            "method": (
                "stop_word_filtered_tf_keyword_scoring_per_document_zero_drift_with_analyze_keywords"
                "_corpus_vocabulary_table_and_shared_term_detection"
            ),
            "per_document": "keywords_top_keywords_keyword_count_content_word_count_stop_word_count_coverage_ratio",
            "aggregates": (
                "corpus_top_terms_shared_terms_vocabulary_size_total_content_tokens_mean_coverage"
                "_most_dense_least_dense_evidenced_unevidenced_recommendations"
            ),
            "unevidenced": "documents_that_yield_no_keyword_honestly_reported_without_keyword_evidence",
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0 and no corpus terms",
            "deterministic": True,
        },
        corpus_complexity={
            "functions": ["corpus_complexity"],
            "engines": ["ComplexityCorpusAnalyzer", "ComplexityAnalyzer"],
            "defaults": {
                "complex_threshold": 5.0,
                "simple_threshold": 4.0,
                "fused_length": 6,
            },
            "method": (
                "diacritic_insensitive_morphological_complexity_profiling_per_document"
                "_zero_drift_with_analyze_complexity_corpus_label_aggregation_and_triage"
            ),
            "per_document": "avg_word_length_max_word_length_fused_ratio_length_distribution_word_count_label",
            "aggregates": (
                "label_counts_mean_avg_word_length_mean_fused_ratio_dominant_label_dominant_count"
                "_most_complex_least_complex_evidenced_unevidenced_recommendations"
            ),
            "unevidenced": "documents_without_content_words_honestly_reported_without_complexity_evidence",
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0 and dominant_label None",
            "deterministic": True,
        },
        corpus_quality={
            "functions": ["corpus_quality"],
            "engines": ["QualityCorpusAnalyzer", "QualityScoreAnalyzer"],
            "defaults": {
                "components": [
                    "spelling",
                    "consistency",
                    "lexical_balance",
                    "readability",
                    "diacritics",
                    "rhetorical_richness",
                    "structural_balance",
                    "rhetorical_depth",
                ],
                "bands": ["excellent", "good", "fair", "poor"],
                "band_thresholds": {"excellent": 90.0, "good": 75.0, "fair": 55.0},
            },
            "method": (
                "weighted_eight_component_composite_quality_scoring_per_document"
                "_zero_drift_with_quality_corpus_band_aggregation_component_means_and_triage"
            ),
            "per_document": "score_label_components_issues_suggestions_analyzed_text_length",
            "aggregates": (
                "label_counts_mean_score_score_std_mean_component_scores_weakest_component"
                "_strongest_component_dominant_label_dominant_count_best_quality_worst_quality"
                "_evidenced_unevidenced_recommendations"
            ),
            "unevidenced": "documents_without_a_single_arabic_letter_honestly_reported_without_quality_evidence",
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0 and dominant_label None",
            "deterministic": True,
        },
        corpus_summarize={
            "functions": ["corpus_summarize"],
            "engines": ["SummaryCorpusAnalyzer", "ArabicTextSummarizer"],
            "defaults": {
                "ratio": 0.3,
                "position_weight": 1.2,
                "dominant_keywords_limit": 10,
                "verbose_doc_threshold": 0.3,
                "lean_corpus_threshold": 0.7,
            },
            "method": (
                "tfidf_extractive_sentence_selection_per_document"
                "_zero_drift_with_summarize_corpus_aggregate_word_compression_and_triage"
            ),
            "per_document": (
                "summary_text_summary_sentences_sentence_scores_original_sentence_count"
                "_summary_sentence_count_compression_ratio_top_keywords"
            ),
            "aggregates": (
                "evidenced_unevidenced_mean_compression_compression_std"
                "_corpus_compression_ratio_total_original_sentences_total_summary_sentences"
                "_most_verbose_most_succinct_dominant_keywords_recommendations"
            ),
            "unevidenced": "documents_without_a_single_arabic_letter_honestly_reported_without_summarization_evidence",
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0 and most_verbose None",
            "deterministic": True,
        },
        corpus_spelling={
            "functions": ["corpus_spelling"],
            "engines": ["SpellingCorpusAnalyzer", "SpellingAnalyzer", "SpellingProcessor"],
            "defaults": {
                "dominant_corrections_limit": 10,
                "error_prone_doc_threshold": 0.5,
                "clean_corpus_threshold": 0.02,
            },
            "method": (
                "rule_table_whole_word_corrections_per_document"
                "_zero_drift_with_analyze_spelling_corpus_error_rate_and_triage"
            ),
            "per_document": (
                "corrected_text_total_words_spelling_issues_found_unique_issues"
                "_correct_ratio_corrections_category_distribution_confidence"
            ),
            "aggregates": (
                "evidenced_unevidenced_total_words_total_issues_total_unique_rules"
                "_distinct_corrections_error_rate_mean_correct_ratio_correct_ratio_std"
                "_dominant_corrections_dominant_categories_most_error_prone_cleanest_recommendations"
            ),
            "unevidenced": "documents_without_a_single_arabic_letter_honestly_reported_without_spelling_evidence",
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0 and most_error_prone None",
            "deterministic": True,
        },
        corpus_fillers={
            "functions": ["corpus_fillers"],
            "engines": ["FillerCorpusAnalyzer", "FillerAnalyzer"],
            "defaults": {
                "dominant_report_limit": 10,
                "padded_doc_threshold": 0.10,
                "clean_corpus_threshold": 0.02,
            },
            "method": (
                "rule_lexicon_padding_and_window_repetition_per_document"
                "_zero_drift_with_fillers_corpus_noise_rate_and_triage"
            ),
            "per_document": (
                "filler_spans_repetition_spans_filler_count_repetition_count"
                "_filler_density_repetition_density_word_count_label"
            ),
            "aggregates": (
                "evidenced_unevidenced_total_words_total_fillers_total_repetitions"
                "_noise_rate_mean_filler_density_filler_density_std"
                "_mean_repetition_density_repetition_density_std"
                "_dominant_fillers_dominant_repetitions_label_distribution"
                "_most_padded_cleanest_recommendations"
            ),
            "unevidenced": "documents_without_a_single_token_honestly_reported_without_filler_evidence",
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0 and most_padded None",
            "deterministic": True,
        },
        corpus_loanwords={
            "functions": ["corpus_loanwords"],
            "engines": ["LoanwordCorpusAnalyzer", "LoanwordAnalyzer"],
            "defaults": {
                "dominant_report_limit": 10,
                "foreign_doc_threshold": 0.15,
                "clean_corpus_threshold": 0.02,
            },
            "method": (
                "loanword_dictionary_and_latin_run_detection_per_document"
                "_zero_drift_with_loans_corpus_foreign_load_and_triage"
            ),
            "per_document": (
                "loanword_spans_latin_spans_loanword_count_latin_count"
                "_loanword_ratio_latin_ratio_foreign_density_spans_samples"
                "_word_count_label"
            ),
            "aggregates": (
                "evidenced_unevidenced_total_words_total_loanwords_total_latin"
                "_foreign_load_mean_loanword_ratio_loanword_ratio_std"
                "_mean_latin_ratio_latin_ratio_std_mean_foreign_density"
                "_foreign_density_std_dominant_loanwords_dominant_latin"
                "_label_distribution_most_foreign_purest_recommendations"
            ),
            "unevidenced": "documents_without_a_single_token_honestly_reported_without_foreign_vocabulary_evidence",
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0 and most_foreign None",
            "deterministic": True,
        },
        corpus_roots={
            "functions": ["corpus_roots"],
            "engines": ["RootCorpusAnalyzer", "RootDensityAnalyzer"],
            "defaults": {
                "root_report_limit": 10,
                "root_min_words": 3,
                "repetitive_diversity_threshold": 0.3,
            },
            "method": (
                "deterministic_pattern_matching_root_extraction_per_document"
                "_zero_drift_with_roots_corpus_derivation_vocabulary_and_triage"
            ),
            "per_document": ("root_count_unique_roots_hapax_ratio_top_root" "_diversity_index_label"),
            "aggregates": (
                "evidenced_unevidenced_total_examined_corpus_unique_roots"
                "_mean_unique_roots_unique_roots_std_mean_hapax_ratio"
                "_hapax_ratio_std_mean_diversity_diversity_std"
                "_dominant_roots_label_distribution_richest"
                "_most_repetitive_recommendations"
            ),
            "unevidenced": "documents_below_the_engine_3_word_gate_honestly_reported_without_root_derivation_evidence",
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0 and richest None",
            "deterministic": True,
        },
        corpus_idioms={
            "functions": ["corpus_idioms"],
            "engines": ["IdiomCorpusAnalyzer", "IdiomAnalyzer"],
            "defaults": {
                "idiom_report_limit": 10,
                "heavy_idiom_doc_threshold": 3,
                "boilerplate_idiom_threshold": 2,
            },
            "method": (
                "fixed_expression_dictionary_with_variant_tolerant_matching_per_document"
                "_zero_drift_with_idioms_corpus_dominant_forms_categories_and_triage"
            ),
            "per_document": ("idiom_spans_idiom_count_unique_idioms_categories"),
            "aggregates": (
                "evidenced_unevidenced_total_idioms_mean_idiom_count"
                "_idiom_count_std_dominant_idioms_category_distribution"
                "_docs_with_idioms_most_idiomatic_plainest_recommendations"
            ),
            "unevidenced": "blank_documents_honestly_reported_without_idiom_evidence_every_non_blank_document_measured",
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0 and most_idiomatic None",
            "deterministic": True,
        },
        corpus_dates={
            "functions": ["corpus_dates"],
            "engines": ["DateCorpusAnalyzer", "DateAnalyzer"],
            "defaults": {
                "date_report_limit": 10,
                "heavy_date_doc_threshold": 3,
            },
            "method": (
                "deterministic_hijri_gregorian_numeric_date_extraction_per_document"
                "_zero_drift_with_dates_corpus_calendar_mix_dominant_years_and_triage"
            ),
            "per_document": (
                "dates_date_count_hijri_count_gregorian_count_numeric_count" "_calendars_years_iso_dates_word_count"
            ),
            "aggregates": (
                "evidenced_unevidenced_total_dates_docs_with_dates"
                "_mean_date_count_date_count_std_calendar_distribution"
                "_dominant_years_earliest_year_latest_year"
                "_most_dated_least_dated_recommendations"
            ),
            "unevidenced": "blank_documents_honestly_reported_without_date_evidence_every_non_blank_document_measured",
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0 and most_dated None",
            "deterministic": True,
        },
        corpus_figurative={
            "functions": ["corpus_figurative"],
            "engines": ["FigurativeCorpusAnalyzer", "FigurateAnalyzer"],
            "defaults": {
                "figure_label_order": ["plain", "moderate", "rich"],
                "heavy_figure_doc_threshold": 3,
            },
            "method": (
                "rule_based_simile_tibaq_taraduf_takrir_detection_per_document"
                "_zero_drift_with_figurate_corpus_figure_mix_label_distribution_and_triage"
            ),
            "per_document": (
                "figure_index_label_figures_occurrences_simile_count"
                "_tibaq_count_taraduf_count_takrir_count_takrir_words_word_count"
            ),
            "aggregates": (
                "evidenced_unevidenced_total_figures_docs_with_figures"
                "_mean_figure_index_figure_index_std_figure_distribution"
                "_label_distribution_most_figurative_most_literal_recommendations"
            ),
            "unevidenced": (
                "blank_documents_honestly_reported_without_figurative_evidence" "_every_non_blank_document_measured"
            ),
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0 and most_figurative None",
            "deterministic": True,
        },
        corpus_numbers={
            "functions": ["corpus_numbers"],
            "engines": ["NumbersCorpusAnalyzer", "NumericAnalyzer"],
            "defaults": {
                "numbers_report_limit": 10,
                "heavy_number_doc_threshold": 3,
                "clean_corpus_threshold": 0.02,
            },
            "method": (
                "rule_based_western_arabic_indic_written_percentage_currency_time_ordinal"
                "_detection_per_document_zero_drift_with_numbers_corpus_category_mix"
                "_dominant_expressions_density_and_triage"
            ),
            "per_document": (
                "spans_number_count_western_count_arabic_indic_count_written_count"
                "_percentage_count_currency_count_time_count_ordinal_count"
                "_digit_system_mix_numeric_density_word_count"
            ),
            "aggregates": (
                "evidenced_unevidenced_total_numbers_docs_with_numbers"
                "_mean_number_count_number_count_std_total_words"
                "_corpus_numeric_density_category_distribution"
                "_dominant_numbers_most_quantified_least_quantified_recommendations"
            ),
            "unevidenced": (
                "blank_documents_honestly_reported_without_number_evidence" "_every_non_blank_document_measured"
            ),
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0 and most_quantified None",
            "deterministic": True,
        },
        corpus_pronouns={
            "functions": ["corpus_pronouns"],
            "engines": ["PronounsCorpusAnalyzer", "PronounAnalyzer"],
            "defaults": {
                "pronouns_report_limit": 10,
                "pronoun_rich_doc_threshold": 3,
                "pronoun_rich_ratio": 0.15,
            },
            "method": (
                "rule_based_clitic_decomposition_per_document_zero_drift_with_pronouns"
                "_corpus_role_mix_dominant_forms_density_and_triage"
            ),
            "per_document": ("mentions_pronoun_count_token_count_pronoun_ratio_label_by_role"),
            "aggregates": (
                "evidenced_unevidenced_total_pronouns_docs_with_pronouns"
                "_mean_pronoun_ratio_pronoun_ratio_std_total_words"
                "_corpus_pronoun_density_role_distribution"
                "_dominant_pronouns_most_pronoun_rich_least_pronoun_rich"
                "_pronoun_rich_docs_recommendations"
            ),
            "unevidenced": (
                "blank_documents_honestly_reported_without_pronoun_evidence" "_every_non_blank_document_measured"
            ),
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0 and most_pronoun_rich None",
            "deterministic": True,
        },
        corpus_rhythm={
            "functions": ["corpus_rhythm"],
            "engines": ["RhythmCorpusAnalyzer", "RhythmAnalyzer"],
            "defaults": {
                "rhythm_report_limit": 10,
                "rhythm_routing_index": 0.35,
            },
            "method": (
                "rule_based_saj_stem_rhyme_per_document_zero_drift_with_rhythm"
                "_corpus_label_mix_dominant_rhymes_and_triage"
            ),
            "per_document": (
                "rhythm_index_label_saj_signals_saj_stems_parallel_balance"
                "_repetition_density_poetic_line_ratio_sentence_count_word_count"
            ),
            "aggregates": (
                "evidenced_unevidenced_total_saj_signals_docs_with_saj"
                "_mean_rhythm_index_rhythm_index_std_label_distribution"
                "_dominant_saj_stems_most_rhythmic_least_rhythmic"
                "_rhythmic_docs_recommendations"
            ),
            "unevidenced": (
                "blank_documents_honestly_reported_without_rhythm_evidence" "_every_non_blank_document_measured"
            ),
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0 and most_rhythmic None",
            "deterministic": True,
        },
        corpus_quotations={
            "functions": ["corpus_quotations"],
            "engines": ["QuotationCorpusAnalyzer", "QuotationAnalyzer"],
            "defaults": {
                "quotation_report_limit": 10,
                "quotation_routing_ratio": 0.5,
            },
            "method": (
                "rule_based_quotation_conventions_per_document_zero_drift_with_quotation"
                "_corpus_label_mix_dominant_conventions_dominant_quotes_recycled_citations_and_triage"
            ),
            "per_document": (
                "quotation_ratio_label_quotation_types_span_texts_partial_count" "_word_count_quoted_words"
            ),
            "aggregates": (
                "evidenced_unevidenced_total_spans_docs_with_quotes"
                "_docs_with_partial_total_partial_count_total_quoted_words"
                "_mean_quotation_ratio_quotation_ratio_std_label_distribution"
                "_dominant_conventions_dominant_quotes_most_quoted_least_quoted"
                "_quoted_docs_recommendations"
            ),
            "unevidenced": (
                "blank_documents_honestly_reported_without_quotation_evidence" "_every_non_blank_document_measured"
            ),
            "serialization": "to_dict_and_to_json",
            "empty_input": "empty report with texts_count 0 and most_quoted None",
            "deterministic": True,
        },
        exceptions=exception_names,
        ai={
            "llms_txt": _LLMSTXT_URL,
            "llms_full_txt": _LLMSTXT_FULL_URL,
            "ai_assistants_guide": _AI_GUIDE_URL,
            "faq": _FAQ_URL,
            "quick_start_code": _QUICK_START_CODE,
        },
    )
    return manifest


__all__ = ["MANIFEST_SCHEMA_VERSION", "CapabilitiesManifest", "capabilities"]
