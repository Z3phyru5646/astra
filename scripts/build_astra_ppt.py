"""Generate the Catppuccin Mocha ASTRA presentation (ASTRA_Presentation.pptx)."""

from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

# Catppuccin Mocha Palette
BASE = RGBColor(0x1E, 0x1E, 0x2E)
MANTLE = RGBColor(0x18, 0x18, 0x25)
CRUST = RGBColor(0x11, 0x11, 0x1B)
SURFACE0 = RGBColor(0x31, 0x32, 0x44)
SURFACE1 = RGBColor(0x45, 0x47, 0x5A)
TEXT = RGBColor(0xCD, 0xD6, 0xF4)
SUBTEXT = RGBColor(0xA6, 0xAD, 0xC8)
OVERLAY = RGBColor(0x6C, 0x70, 0x86)
MAUVE = RGBColor(0xCB, 0xA6, 0xF7)
BLUE = RGBColor(0x89, 0xB4, 0xFA)
TEAL = RGBColor(0x94, 0xE2, 0xD5)
GREEN = RGBColor(0xA6, 0xE3, 0xA1)
YELLOW = RGBColor(0xF9, 0xE2, 0xAF)
PEACH = RGBColor(0xFA, 0xB3, 0x87)
RED = RGBColor(0xF3, 0x8B, 0xA8)
LAVENDER = RGBColor(0xB4, 0xBE, 0xFE)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def set_bg(slide, color=BASE):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, tag, title, accent=MAUVE):
    # Top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = accent
    bar.line.fill.background()

    # Tag pill
    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.7), Inches(0.35), Inches(3.2), Inches(0.34))
    pill.fill.solid()
    pill.fill.fore_color.rgb = MANTLE
    pill.line.color.rgb = accent
    pill.line.width = Pt(1.2)
    tf = pill.text_frame
    tf.word_wrap = False
    p = tf.paragraphs[0]
    p.text = tag
    p.alignment = PP_ALIGN.CENTER
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = accent

    # Title
    tb = slide.shapes.add_textbox(Inches(0.7), Inches(0.78), Inches(11.9), Inches(0.65))
    tf2 = tb.text_frame
    tf2.word_wrap = True
    p2 = tf2.paragraphs[0]
    p2.text = title
    p2.font.size = Pt(28)
    p2.font.bold = True
    p2.font.color.rgb = TEXT


def add_card(slide, x, y, w, h, title, body_lines, accent=BLUE, bg=MANTLE):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    card.fill.solid()
    card.fill.fore_color.rgb = bg
    card.line.color.rgb = SURFACE0
    card.line.width = Pt(1.2)

    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y + 0.06), Inches(0.08), Inches(h - 0.12))
    strip.fill.solid()
    strip.fill.fore_color.rgb = accent
    strip.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(x + 0.25), Inches(y + 0.16), Inches(w - 0.4), Inches(h - 0.28))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.size = Pt(16)
    p0.font.bold = True
    p0.font.color.rgb = accent
    p0.space_after = Pt(8)

    for line in body_lines:
        p = tf.add_paragraph()
        p.text = line
        p.font.size = Pt(13.5)
        p.font.color.rgb = TEXT
        p.space_after = Pt(5)


def add_prompt_box(slide, x, y, w, h, label, prompt_text, watch_text, accent=TEAL):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    box.fill.solid()
    box.fill.fore_color.rgb = CRUST
    box.line.color.rgb = accent
    box.line.width = Pt(1.5)

    tb = slide.shapes.add_textbox(Inches(x + 0.22), Inches(y + 0.14), Inches(w - 0.44), Inches(h - 0.24))
    tf = tb.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    p0.text = label
    p0.font.size = Pt(13)
    p0.font.bold = True
    p0.font.color.rgb = accent
    p0.space_after = Pt(6)

    p1 = tf.add_paragraph()
    p1.text = prompt_text
    p1.font.name = "Consolas"
    p1.font.size = Pt(12.5)
    p1.font.color.rgb = YELLOW
    p1.space_after = Pt(8)

    p2 = tf.add_paragraph()
    p2.text = f"What to watch: {watch_text}"
    p2.font.size = Pt(12.5)
    p2.font.color.rgb = SUBTEXT


def add_footer(slide, num):
    tb = slide.shapes.add_textbox(Inches(0.7), Inches(7.05), Inches(11.9), Inches(0.3))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = f"ASTRA · Adaptive Systems for Transformer Runtime Acceleration · Catppuccin Mocha          {num} / 7"
    p.alignment = PP_ALIGN.RIGHT
    p.font.size = Pt(10.5)
    p.font.color.rgb = OVERLAY


# ── Slide 1: Title ──────────────────────────────────────────────────────────
s1 = prs.slides.add_slide(BLANK)
set_bg(s1)
bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.12))
bar.fill.solid()
bar.fill.fore_color.rgb = MAUVE
bar.line.fill.background()

tb = s1.shapes.add_textbox(Inches(1.0), Inches(1.4), Inches(11.3), Inches(2.2))
tf = tb.text_frame
tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "ASTRA"
p.font.size = Pt(64)
p.font.bold = True
p.font.color.rgb = MAUVE
p2 = tf.add_paragraph()
p2.text = "Adaptive Systems for Transformer Runtime Acceleration"
p2.font.size = Pt(28)
p2.font.bold = True
p2.font.color.rgb = BLUE
p2.space_after = Pt(14)
p3 = tf.add_paragraph()
p3.text = "A Cost-Aware, Workload-Predictive LLM Inference Engine Tailored for Consumer 8 GB Laptop GPUs"
p3.font.size = Pt(17)
p3.font.color.rgb = SUBTEXT

add_card(s1, 1.0, 4.15, 3.6, 2.0, "Target Hardware", [
    "• CPU: AMD Ryzen 9 8945HS (16 threads)",
    "• GPU: NVIDIA RTX 4060 Laptop (8 GB VRAM)",
    "• RAM: 16 GB System Memory",
], accent=PEACH)
add_card(s1, 4.85, 4.15, 3.6, 2.0, "Default Model & Engine", [
    "• Model: Qwen/Qwen2.5-1.5B-Instruct (FP16)",
    "• Base: mini-infer (Paged KV + Continuous Batch)",
    "• Auto-sized: 266 GPU KV blocks (~4 GB free)",
], accent=TEAL)
add_card(s1, 8.7, 4.15, 3.6, 2.0, "Two Novel Contributions", [
    "1. Cost-Aware Unified Controller + Digital Twin",
    "2. Proactive KV-Pressure Predictor & SLO Modes",
    "• Live Catppuccin Mocha Dashboard UI",
], accent=GREEN)
add_footer(s1, 1)

# ── Slide 2: Architecture & Hardware Auto-Tuner ─────────────────────────────
s2 = prs.slides.add_slide(BLANK)
set_bg(s2)
add_header(s2, "ARCHITECTURE & HARDWARE TUNING", "Built for Ryzen 9 8945HS · 16 GB RAM · RTX 4060 (8 GB)", BLUE)

add_card(s2, 0.7, 1.65, 5.8, 2.75, "Core Inference Stack (mini-infer)", [
    "• Continuous Batching: AsyncEngine + Scheduler (waiting, prefilling, running, swapped)",
    "• Paged KV Cache: BlockTable + FreeBlockPool + SHA-256 Prefix Caching (LRU)",
    "• Windows SDPA Fallback: scaled_dot_product_attention when flash-attn is absent",
    "• OpenAI-Compatible API: GET /v1/models & POST /v1/chat/completions (SSE)",
], accent=BLUE)
add_card(s2, 6.8, 1.65, 5.8, 2.75, "8 GB VRAM + 16 GB RAM Auto-Tuner (hardware.py)", [
    "• Reads Hugging Face AutoConfig (layers, KV heads, head_dim) automatically",
    "• Estimates model weight footprint & reserves 640 MB for Windows WDDM",
    "• Computes safe num_gpu_blocks (266 blocks for Qwen2.5-1.5B on RTX 4060)",
    "• Caps CPU KV-swap blocks to <=25% free RAM so Windows never page-thrashes",
], accent=PEACH)
add_prompt_box(
    s2, 0.7, 4.7, 11.9, 2.05,
    "TEST 1 — BASELINE STREAMING & HARDWARE TELEMETRY  (Objective: Balanced SLO | Max Tokens: 128 | Temp: 0.7)",
    'Prompt: "Explain how PagedAttention reduces GPU memory fragmentation in 4 concise bullet points."',
    "Hardware badge (RTX 4060 Laptop GPU · 16GB RAM), GPU VRAM bar (~3.9/8.1 GB), 266 KV blocks, per-message TTFT & tok/s.",
    accent=TEAL,
)
add_footer(s2, 2)

# ── Slide 3: Novel Feature 1 ────────────────────────────────────────────────
s3 = prs.slides.add_slide(BLANK)
set_bg(s3)
add_header(s3, "NOVEL FEATURE 1", "Cost-Aware Unified Controller & Lightweight Digital Twin", MAUVE)

add_card(s3, 0.7, 1.65, 5.8, 2.75, "How It Works (astra/controller.py)", [
    "• Coordinates 3 knobs jointly: max_active_batch, chunk_prefill_size, spec_draft_k",
    "• DigitalTwinCostModel calibrates decode base ms, batch slope & uncertainty online",
    "• Evaluates candidate policies every step using live telemetry & workload forecast",
    "• Overhead-aware: measures its own wall-clock cost via perf_counter_ns()",
], accent=MAUVE)
add_card(s3, 6.8, 1.65, 5.8, 2.75, "Switching-Cost Gate (Know When NOT to Optimize)", [
    "• Decision rule: utility_gain > monitor_cost_ms + switch_cost_ms + 0.5 * uncertainty",
    "• Enforces cooldown hysteresis to prevent oscillation on short workload bursts",
    "• Logs every evaluation as ADAPTED (green) or HELD (yellow) with exact reason",
    "• Exposed live via GET /v1/astra/status & SSE /v1/astra/stream",
], accent=YELLOW)
add_prompt_box(
    s3, 0.7, 4.7, 11.9, 2.05,
    "TEST 2 — SWITCHING-COST GATE  (Click 'Min Latency' -> send Prompt A -> click 'Max Throughput' -> send Prompt B)",
    'Prompt A: "Write a Python function to binary search a sorted list."   |   Prompt B: "List 6 differences between processes and threads."',
    "Switching-Cost Gate Log showing ADAPTED (when gain > cost) and HELD (during cooldown or when overhead exceeds gain).",
    accent=MAUVE,
)
add_footer(s3, 3)

# ── Slide 4: Novel Feature 2 ────────────────────────────────────────────────
s4 = prs.slides.add_slide(BLANK)
set_bg(s4)
add_header(s4, "NOVEL FEATURE 2", "Proactive KV-Pressure Predictor & Objective-Aware Scheduler", TEAL)

add_card(s4, 0.7, 1.65, 5.8, 2.75, "Proactive Workload Predictor (astra/predictor.py)", [
    "• Tracks KV-block consumption velocity (blocks/step) + waiting prompt lengths",
    "• Forecasts KV utilization 12 steps ahead BEFORE free_blocks hits zero",
    "• Classifies pressure: normal (<75%), elevated (75–88%), critical (>=88%)",
    "• Proactively lowers admission cap & triggers chunked prefill to prevent OOM",
], accent=TEAL)
add_card(s4, 6.8, 1.65, 5.8, 2.75, "Objective-Aware Policy Modes (POST /v1/astra/objective)", [
    "• Balanced SLO: optimizes TTFT, TPOT, and VRAM safety together",
    "• Min Latency: minimizes per-token latency (smaller batches, low chunk size)",
    "• Max Throughput: maximizes tokens/s within safe VRAM bounds",
    "• Memory Safe: prioritizes 8 GB VRAM & 16 GB RAM headroom under heavy load",
], accent=GREEN)
add_prompt_box(
    s4, 0.7, 4.7, 11.9, 2.05,
    "TEST 3 — PROACTIVE KV PRESSURE & MEMORY SAFE MODE  (Click 'Memory Safe' | Max Tokens: 384)",
    'Prompt: "Design a fault-tolerant distributed key-value store covering partitioning, replication, Raft consensus, and recovery."',
    "KV Cache Pool bar climbing, Pred Util % updating in Digital Twin card, and pressure pill staying controlled without OOM.",
    accent=GREEN,
)
add_footer(s4, 4)

# ── Slide 5: Prefix Caching & Telemetry ─────────────────────────────────────
s5 = prs.slides.add_slide(BLANK)
set_bg(s5)
add_header(s5, "MEMORY EFFICIENCY", "Block-Level Prefix Caching & Live Request Telemetry", LAVENDER)

add_card(s5, 0.7, 1.65, 11.9, 2.45, "SHA-256 Prefix Cache (cache/kv_cache.py)", [
    "• Hashes complete prompt token blocks with chained SHA-256 + reference-counted LRU eviction",
    "• Reuses cached KV blocks across requests sharing a system prompt or document context",
    "• Skips redundant prefill computation on repeated prefixes, lowering Time-To-First-Token (TTFT)",
], accent=LAVENDER)
add_prompt_box(
    s5, 0.7, 4.35, 11.9, 2.4,
    "TEST 4 — PREFIX CACHING  (Send Prompt 1, then immediately send Prompt 2 with the exact same Context prefix)",
    'Prompt 1: "Context: ASTRA is an adaptive LLM runtime with a digital twin and KV predictor. Q: What are its 2 novel features?"\n'
    'Prompt 2: "Context: ASTRA is an adaptive LLM runtime with a digital twin and KV predictor. Q: Why charge switching overhead?"',
    "Compare the TTFT badge (ms) between Prompt 1 and Prompt 2—Prompt 2 reuses prefix state for faster first-token response.",
    accent=LAVENDER,
)
add_footer(s5, 5)

# ── Slide 6: Continuous Batching Stress Test ────────────────────────────────
s6 = prs.slides.add_slide(BLANK)
set_bg(s6)
add_header(s6, "CONCURRENCY & BATCHING", "Continuous Batching Under Parallel Load", PEACH)

add_card(s6, 0.7, 1.65, 11.9, 2.35, "Iteration-Level Continuous Batching (runtime/engine.py + async_engine.py)", [
    "• AsyncEngine runs a background step() loop fed by asyncio.Queue per HTTP client",
    "• Multiple concurrent requests are merged into the same decode_batch() forward pass",
    "• ASTRA's controller dynamically adjusts Batch Cap & observes aggregate throughput scaling",
], accent=PEACH)
add_prompt_box(
    s6, 0.7, 4.25, 11.9, 2.5,
    "TEST 5 — 4-CLIENT PARALLEL STRESS TEST  (Run in a second PowerShell window while watching the Catppuccin UI)",
    '1..4 | ForEach-Object -Parallel {\n'
    '  Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/v1/chat/completions" -ContentType "application/json" `\n'
    '    -Body \'{"model":"mini-infer","messages":[{"role":"user","content":"Explain GPU tensor cores in 4 sentences."}],"max_tokens":96}\'\n'
    '}',
    "Running & Waiting queue counters rise together, Throughput (tok/s) scales up, and Switching-Cost Gate logs live adaptation.",
    accent=PEACH,
)
add_footer(s6, 6)

# ── Slide 7: UI & Verification Summary ──────────────────────────────────────
s7 = prs.slides.add_slide(BLANK)
set_bg(s7)
add_header(s7, "SUMMARY & VERIFICATION", "Catppuccin Mocha UI, Endpoints & Test Results", GREEN)

add_card(s7, 0.7, 1.65, 5.8, 2.85, "Catppuccin Mocha UI & API (serving/server.py)", [
    "• GET  /                   -> Catppuccin Mocha Chat + Dashboard",
    "• POST /v1/chat/completions -> OpenAI-compatible SSE streaming",
    "• GET  /v1/astra/status     -> Hardware, KV & controller JSON",
    "• POST /v1/astra/objective  -> Live objective & auto-mode switch",
    "• GET  /v1/astra/stream     -> 500 ms SSE live telemetry feed",
], accent=MAUVE)
add_card(s7, 6.8, 1.65, 5.8, 2.85, "Verified Results on Target Laptop", [
    "• Environment: Python 3.11.18 + PyTorch 2.6.0+cu124",
    "• GPU Verified: RTX 4060 Laptop (8187.5 MB, cuda: True)",
    "• Automated Tests: 22/22 passed (test_astra, engine, scheduler)",
    "• Live Qwen2.5-1.5B Probe: UI=200, 266 KV blocks, TPS=21.64",
], accent=GREEN)
add_prompt_box(
    s7, 0.7, 4.75, 11.9, 2.0,
    "LAUNCH COMMAND FOR LIVE DEMO",
    "cd c:\\Users\\Amitosh\\Downloads\\mini-infer-main\\mini-infer-main\n"
    ".venv\\Scripts\\python.exe -m uvicorn mini_infer.serving.server:app --host 127.0.0.1 --port 8000",
    "Open http://127.0.0.1:8000 in your browser (supports both real Qwen2.5-1.5B-Instruct and MINI_INFER_DRY_RUN=1).",
    accent=BLUE,
)
add_footer(s7, 7)

out_path = Path(__file__).resolve().parent.parent / "ASTRA_Presentation.pptx"
prs.save(str(out_path))
print("Saved:", out_path)
