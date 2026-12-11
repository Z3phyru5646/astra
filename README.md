# mini-infer

**LLM inference engine built from scratch** — paged KV cache, continuous batching, chunked prefill, prefix caching, speculative decoding, CUDA graph, tensor parallelism, and OpenAI-compatible HTTP serving. Each mechanism has a dedicated benchmark with quantitative results. Core serving path reaches **100% of HF baseline throughput** at batch=8; concurrent HTTP throughput scales **3.9× (1→8 clients, 55.7→219.1 tok/s)**. Ships with dry-run mode (no model weights needed), `/healthz`, Docker, and CI.

> LLM inference engine built from scratch. Core serving path (PagedAttention + Continuous Batching + OpenAI HTTP API) reaches **100%** of HF Transformers throughput on Qwen2.5-7B.

[![CI](https://github.com/psmarter/mini-infer/actions/workflows/smoke.yml/badge.svg)](https://github.com/psmarter/mini-infer/actions/workflows/smoke.yml)
[![lint](https://github.com/psmarter/mini-infer/actions/workflows/lint.yml/badge.svg)](https://github.com/psmarter/mini-infer/actions/workflows/lint.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![PyTorch](https://img.shields.io/badge/PyTorch-2.1%2B-orange)
![CUDA](https://img.shields.io/badge/CUDA-12.1-green)
![License](https://img.shields.io/badge/license-MIT-blue)

---

## 🌟 NEW: ASTRA Adaptive Inference Engine

**Two novel research contributions** built on top of mini-infer's core:

### 1. Unified Cost-Aware Multi-Objective Controller
Jointly coordinates **batching, KV allocation, speculative decoding, and chunked prefill** with explicit overhead accounting. Unlike LaTune, Nightjar, BanditSpec, or AdaSpec which optimize single knobs independently, ASTRA:
- Models cross-layer interactions (e.g., speculation consumes memory that batching needs)
- Charges every strategy switch for its real cost (monitoring, planning, KV migration, draft/target sync)
- Optimizes for **latency OR throughput OR memory headroom** based on explicit objective weights
- Implements "know when NOT to optimize" — only switches when predicted gain > measured overhead + safety margin

### 2. Lightweight Digital Twin Predictor
Online workload forecasting with **explicit uncertainty quantification** for proactive control:
- Multi-horizon prediction (1s, 5s, 30s) with calibrated confidence intervals
- Detects impending memory pressure, latency SLO violations, and throughput drops **before** they happen
- Runs inline during inference (< 1ms overhead)
- Couples forecast with cost-aware planner to quantify early intervention value

### Catppuccin Mocha Dashboard
Beautiful real-time web UI showing scheduler state, KV cache, controller decisions, forecasts, and latency/throughput/memory trends.

---

```bash
pip install -e ".[serve,dev]"
mini-infer-serve --dry-run --port 8000
curl http://localhost:8000/healthz   # → {"status":"ok","model":"dry",...}
```

### ASTRA

```bash
pip install -e ".[astra]"

# Launch with dashboard
astra-infer --model Qwen/Qwen2.5-7B-Instruct --dashboard

# Run benchmark with explicit objective
astra-infer --model Qwen/Qwen2.5-7B-Instruct --benchmark --objective max_throughput

# Standard inference
astra-infer --model Qwen/Qwen2.5-7B-Instruct
```

---

## Core Results

**Main serving path (`mini-infer-serve` default)**

| Technique | Key Result |
|---|---|
| **Continuous Batching HTTP API** (AsyncEngine + OpenAI compatible) | Concurrency 1→8 throughput **55.7→219.1 tok/s** (3.9×, Qwen2.5-7B, RTX 4090) |
| **True PagedAttention** (`flash_attn` `block_table`) | batch=8 throughput reaches **100%** of HF Transformers (406 tok/s) |
| **Chunked Prefill** | Mixed serving ITL spike reduced by **57%–67%** |
| **Prefix Caching** (block-level hash + LRU) | Shared-prefix TTFT **−22%** |

**Standalone benchmark experiments (feature-complete, not wired into default serving path)**

| Technique | Key Result |
|---|---|
| **Speculative Decoding** (0.5B draft + 7B target) | Acceptance rate **55.85%** |
| **CUDA Graph** (`decode_batch` static capture) | 1.5B bs=1 decode latency **−28.9%** |
| **Flash Decoding** (Triton split-K) | seq=4096 latency **3.31×** vs standard Triton, SM utilization 9%→103% |
| **Tensor Parallelism** (NCCL all-reduce, Megatron-LM style) | TP=2 greedy output **exact match** with single GPU (see Note ¹) |
| **PD Disaggregation** (dual-process single-node) | 3-stage TTFT breakdown: prefill 12.3ms / transfer ≈14.7ms / decode 519ms |

**Prototype implementations (correctness-first, with explicit scope boundaries)**

Full benchmark data and reproduction commands are in [docs/benchmarks.md](docs/benchmarks.md).

| Mainline Throughput Evolution | Chunked Prefill ITL |
|:-----------:|:--------------:|
| ![throughput](assets/charts/01_throughput_evolution.png) | ![chunked_prefill](assets/charts/05_chunked_prefill.png) |

| Flash Decoding (`seq_len` sweep) | CUDA Graph Decode Latency |
|:-------------------------------:|:---------------------:|
| ![flash_decode](assets/charts/04_flash_decode.png) | ![cuda_graph](assets/charts/02_cuda_graph.png) |

> ¹ **TP Note**: At the 1.5B model scale, 2-GPU NCCL all-reduce communication overhead exceeds compute savings, so throughput does not increase; the verified acceptance criterion is exact greedy output match with a single GPU. TP is intended for horizontal scaling of larger models that exceed single-GPU VRAM.

---

## Quick Start

```bash
git clone https://github.com/psmarter/mini-infer && cd mini-infer
pip install -e ".[serve,dev]"

# Verify serving endpoints immediately without model weights
mini-infer-serve --dry-run --port 8000

# Real model (requires Qwen2.5-7B-Instruct)
mini-infer-serve --model /path/to/Qwen2.5-7B --port 8000

# Enable CUDA Graph
mini-infer-serve --model /path/to/Qwen2.5-7B --use-cuda-graph --port 8000
```

```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"mini-infer","messages":[{"role":"user","content":"Hello"}],"stream":false}'
```

Full Python examples (streaming / multi-turn chat) are in [`examples/openai_client.py`](examples/openai_client.py).

---

## ASTRA Adaptive Engine Guide

### CLI Arguments

```bash
astra-infer --help
```

Key flags:
| Flag | Description | Default |
|---|---|---|
| `--objective` | Optimization objective: `balanced` / `min_latency` / `max_throughput` / `memory_headroom` | `balanced` |
| `--no-adaptive` | Disable adaptive controller | Enabled |
| `--no-proactive` | Disable proactive prediction | Enabled |
| `--enable-speculation` | Enable speculative decoding | Disabled |
| `--draft-model` | Draft model for speculative decoding | `Qwen/Qwen2.5-0.5B-Instruct` |
| `--spec-K` | Draft tokens per step | `4` |
| `--dashboard` | Launch Web Dashboard | False |
| `--benchmark` | Run benchmark suite | False |

### Interactive Mode Commands

```
> /objective max_throughput    # Switch optimization objective
> /adaptive off                # Disable adaptive control
> /proactive on                # Enable proactive prediction
> status                       # Show engine status
> quit                         # Exit
```

### Dashboard

After launching with `--dashboard`, visit `http://localhost:8080`. Features include:
- **Live Scheduler State**: `waiting` / `running` / `prefilling` / `swapped` queues
- **KV Cache Visualization**: block utilization and memory pressure trends
- **Controller Decision History**: gain, cost, confidence, and reasoning per decision
- **Digital Twin Forecasts**: multi-horizon predictions, uncertainty quantification, and proactive recommendations
- **Latency / Throughput / Memory / Speculation Charts**: real-time rendering via Chart.js

---

## Directory Structure

```
mini_infer/
├─ core/        # EngineConfig, Request, SamplingParams
├─ runtime/     # LLMEngine, Scheduler, AsyncEngine, SpecEngine, PDEngine
├─ cache/       # KVCacheManager (BlockTable + Prefix Cache)
├─ modeling/    # ModelRunner
├─ kernels/     # PagedAttention, Triton decode, Flash Decoding
├─ parallel/    # TP, Replica, PP
├─ serving/     # FastAPI server, OpenAI schema
├─ adaptive/    # 🌟 ASTRA Adaptive Engine
│   ├─ controller.py       # Unified cost-aware multi-objective controller
│   ├─ digital_twin.py     # Lightweight digital twin predictor
│   ├─ telemetry.py        # Telemetry collector
│   ├─ engine.py           # ASTRAEngine integration
│   ├─ dashboard.html      # Catppuccin Mocha dashboard
│   ├─ dashboard_server.py # WebSocket server
│   └─ cli.py              # astra-infer entrypoint

benchmarks/     # One benchmark script per capability (21 scripts)
tests/          # 287 collected items (with parameterization); most support dry_run without model weights
```

`make test-fast` runs the full CPU dry-run test suite (~10s); `make test` includes GPU-specific tests.

---

## Documentation

| Document | Contents |
|---|---|
| [docs/architecture.md](docs/architecture.md) | Package structure, module overview, request lifecycle |
| [docs/benchmarks.md](docs/benchmarks.md) | Benchmark data and reproduction commands for all features |
| [docs/faq.md](docs/faq.md) | FAQ: installation, environment, CUDA Graph |
| [docs/roadmap.md](docs/roadmap.md) | Future extensions and known gaps |

---

## Comparison with vLLM

| Dimension | mini-infer | vLLM |
|---|---|---|
| **Goal** | Implement and measure core inference mechanisms from scratch | Production-grade: high throughput, multi-model, SLO guarantees |
| **PagedAttention** | Same approach as vLLM (`flash_attn` `block_table`) | Same approach, more mature |
| **Model Coverage** | Qwen2.5 / DeepSeek-V2 | Dozens of architectures, auto-adapted |
| **Scheduler** | Hand-built, 4 queues + chunked prefill | Full SLO and KV-sharing awareness |
| **Deployment** | Single-node prototype | K8s, multi-node RDMA, full monitoring |

---

## Environment

| Dependency | Version |
|---|---|
| Python | 3.10+ |
| PyTorch | 2.1.2+cu121 |
| transformers | 4.43.4 |
| flash-attn | 2.5.9.post1 (`block_size` must be a multiple of 256) |
| CUDA | 12.1 / RTX 4090 |

### Additional ASTRA Dependencies

```bash
pip install -e ".[astra]"
# fastapi, uvicorn, numpy, scipy
```

---

## License

MIT
