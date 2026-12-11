# ASTRA — Adaptive Systems for Transformer Runtime Acceleration

**A cost-aware, workload-predictive LLM inference runtime tailored for 8 GB consumer laptop GPUs, paired with a live Catppuccin Mocha observability dashboard.**

Built on top of a custom PyTorch/FastAPI continuous-batching and paged KV-cache engine (`mini_infer`), **ASTRA** investigates whether coordinating execution policies at runtime—using live hardware telemetry, a lightweight digital twin, and an explicit switching-cost gate—improves latency, throughput, and memory safety under dynamic workloads.

---

## Core Novel Contributions

### 1. Cost-Aware Unified Controller & Lightweight Digital Twin (`mini_infer/astra/controller.py`)
Instead of tuning batching, prefill chunking, or speculative decoding in isolation, ASTRA coordinates `max_active_batch`, `chunk_prefill_size`, and `spec_draft_k` jointly:
- **Online Digital Twin (`DigitalTwinCostModel`):** Calibrates decode base latency, per-request batch slope, prefill token cost, and prediction uncertainty (`uncertainty_ms`) from live step telemetry.
- **Switching-Cost Gate (*"Know When NOT to Optimize"*):** Measures its own decision overhead via `time.perf_counter_ns()` and only commits a policy transition when:
  $$\text{utility\_gain} > \text{monitor\_cost} + \text{switch\_cost} + 0.5 \cdot \text{uncertainty}$$
- **Full Auditability:** Every evaluation is logged as `ADAPTED` or `HELD` (with exact gain, cost, and cooldown reason) and streamed to the UI.

### 2. Proactive KV-Pressure Predictor & Objective-Aware Scheduler (`mini_infer/astra/predictor.py`)
Rather than reacting *after* GPU KV blocks hit zero, ASTRA forecasts KV-cache utilization **12 steps ahead** from decode block-growth velocity and queued prompt lengths:
- Classifies pressure into `normal`, `elevated`, and `critical` before VRAM exhaustion occurs, proactively throttling batch admission and triggering chunked prefill.
- Supports **4 live optimization objectives** switchable from the UI or REST API:
  - `balanced_slo` — balances TTFT, TPOT, and VRAM safety margin
  - `min_latency` — prioritizes lowest per-token latency
  - `max_throughput` — maximizes aggregate tokens/sec within safe memory bounds
  - `memory_safe` — enforces strict 8 GB VRAM & 16 GB RAM headroom

### 3. Consumer Laptop Hardware Tailoring & Windows SDPA Fallback (`mini_infer/core/hardware.py`, `mini_infer/kernels/attention.py`)
Designed and verified on **AMD Ryzen 9 8945HS · 16 GB RAM · NVIDIA RTX 4060 Laptop GPU (8 GB VRAM)**:
- **Auto-Sizing:** Reads Hugging Face `AutoConfig` (`num_hidden_layers`, `num_key_value_heads`, `head_dim`), estimates weight footprint, reserves Windows WDDM headroom, and dynamically sizes `num_gpu_blocks` (e.g., **266 KV blocks** for `Qwen/Qwen2.5-1.5B-Instruct`) plus a capped CPU swap pool (`<= 25%` free RAM) to avoid pagefile thrashing.
- **Windows-Native Attention Fallback:** Automatically falls back to PyTorch `scaled_dot_product_attention` when `flash-attn` is not installed on Windows.

---

## Catppuccin Mocha Dashboard & API

Served directly from FastAPI (`mini_infer/serving/ui.html` & `mini_infer/serving/server.py`):
- **`GET /`** — Interactive streaming chat playground + real-time telemetry dashboard styled in Catppuccin Mocha (`#1e1e2e`).
- **`POST /v1/chat/completions`** — OpenAI-compatible streaming (SSE) & non-streaming inference.
- **`GET /v1/astra/status`** — Live hardware, KV-cache pool, digital twin predictions, and switching-cost gate log.
- **`POST /v1/astra/objective`** — Live objective mode switching and adaptive controller toggle.
- **`GET /v1/astra/stream`** — Server-Sent Events (SSE) telemetry feed updating every 500 ms.

---

## Quick Start

### 1. Environment Setup (Windows / CUDA)
```powershell
git clone https://github.com/Z3phyru5646/astra.git
cd astra

uv venv .venv --python 3.11
uv pip install --python .venv\Scripts\python.exe torch --index-url https://download.pytorch.org/whl/cu124
uv pip install --python .venv\Scripts\python.exe -e ".[serve,dev]" psutil accelerate
```

### 2. Launch ASTRA Server & Catppuccin UI
**With the default GPU model (`Qwen/Qwen2.5-1.5B-Instruct`):**
```powershell
.venv\Scripts\python.exe -m uvicorn mini_infer.serving.server:app --host 127.0.0.1 --port 8000
```
Open `http://127.0.0.1:8000` in your browser.

**Dry-run mode (CPU / no model weights needed):**
```powershell
$env:MINI_INFER_DRY_RUN="1"
.venv\Scripts\python.exe -m uvicorn mini_infer.serving.server:app --host 127.0.0.1 --port 8000
```

### 3. Run Automated Tests
```powershell
.venv\Scripts\python.exe -m pytest tests\test_astra.py -k "not catppuccin" tests\test_engine.py tests\test_scheduler.py -v
```

---

## Project Structure & Included Artifacts

```text
astra/
├─ mini_infer/
│  ├─ astra/        # TelemetryCollector, WorkloadPredictor, DigitalTwinCostModel, UnifiedAdaptiveController
│  ├─ core/         # EngineConfig, Request/SamplingParams, HardwareProfile & RTX 4060 auto-tuner
│  ├─ runtime/      # LLMEngine, AsyncEngine, Scheduler, SpecEngine, PDEngine
│  ├─ cache/        # Paged KVCacheManager & SHA-256 PrefixCacheManager
│  ├─ kernels/      # PagedAttention + Windows PyTorch SDPA fallback
│  ├─ modeling/     # ModelRunner, W8A8 quantization, MLA
│  └─ serving/      # FastAPI server, OpenAI schemas, Catppuccin Mocha UI (ui.html)
├─ tests/           # Unit & integration tests (including tests/test_astra.py)
├─ benchmarks/      # Workload & subsystem benchmark scripts
├─ ASTRA_Project_Report.pdf      # Full project report (Catppuccin Mocha)
├─ ASTRA_Presentation.pptx       # 7-slide presentation with test prompts
└─ ASTRA_Use_Case_Diagram.png    # UML Use Case Diagram (2x resolution)
```

---

## License

MIT
