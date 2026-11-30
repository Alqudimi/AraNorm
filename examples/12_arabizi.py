"""Example 12: Arabizi (Arabic chat alphabet) handling.

Demonstrates Latin-script Arabic conversion, Arabizi stop-word removal,
chat abbreviation expansion, and mixed Arabizi/Arabic normalization.
"""

from aranorm import ArabicNormalizationPipeline, PipelineConfig, StopWordsConfig
from aranorm.core.stop_words_registry import StopWordsRegistry
from aranorm.processors.arabizi_processor import ArabiziProcessor
from aranorm.processors.arabizi_stop_processor import ArabiziStopProcessor
from aranorm.processors.platform_processors import ChatNormalizer, WhatsAppNormalizer

# ── 1. Standalone Arabizi transliteration ──────────────────────────────────────
arabizi = ArabiziProcessor()
tokens = ["mar7aba", "7abibi", "2ana", "3ndi", "kifak", "5bar", "ktir"]
print("Token conversion (2→ء, 3→ع, 5→خ, 7→ح, sh/kh/gh digraphs):")
for token in tokens:
    print(f"  {token:10} → {arabizi.transform(token)}")
print()

# ── 2. Whole-message Arabizi through the pipeline ─────────────────────────────
pipeline = ArabicNormalizationPipeline(PipelineConfig(handle_arabizi=True))
result = pipeline.process("mar7aba 7abibi, kifak? 2ana tamam, 3ndi 5bar ktir")
print("Pipeline (handle_arabizi=True):")
print(f"  Input:  {result.original_text}")
print(f"  Output: {result.normalized_text}")
print()

# ── 3. Mixed Arabizi + Arabic script in one message ───────────────────────────
mixed = "أهلاً 7abibi! kifak 2ana 3ndi 5bar ktir"
result = pipeline.process(mixed)
print("Mixed script:")
print(f"  Input:  {mixed}")
print(f"  Output: {result.normalized_text}")
print()

# ── 4. Arabizi stop words (2na, 3ndy, m3, kda …) ──────────────────────────────
registry = StopWordsRegistry()
stop_words = registry.get_words("arabizi")
print(f"Arabizi stop-word list: {len(stop_words)} tokens " f"(e.g. {sorted(stop_words)[:5]})")
stopper = ArabiziStopProcessor()
raw = "2na 3ndy 7aga m3ak kda wla zay"
print(f"  Before: {raw}")
print(f"  After:  {stopper.process(raw)}")
print()

# ── 5. Arabizi stops inside a stop-words pipeline ─────────────────────────────
configured = ArabicNormalizationPipeline(
    PipelineConfig(
        handle_arabizi=True,
        stop_words_config=StopWordsConfig(mode="remove", scope="universal", remove_arabizi=True),
    )
)
result = configured.process("2na 3ndy 7aga 5ales m3ak")
print("Pipeline stop-words (remove_arabizi=True):")
print(f"  Output:      {result.stop_words_removed}")
print(f"  Found stops: {sorted(result.stop_words_found)}")
print()

# ── 6. Chat abbreviations (btw, plz, gm …) and WhatsApp cleanup ───────────────
chat = ChatNormalizer()
print("Chat abbreviations:")
print(f"  {chat.transform('btw ana plz asap ههههه gm')}")

whatsapp = WhatsAppNormalizer()
print("WhatsApp formatting + abbreviations:")
print(f"  {whatsapp.transform('*مهم* _حقا_ [صوت] thx gn')}")
