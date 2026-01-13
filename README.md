# FractalTextGuard-Online (Research Platform)

**FractalTextGuard-Online** is an optional API/UI/benchmark layer for **FractalTextGuard Core (offline)**.  
This repository **does not include** the mathematical core detector. It calls Core via **subprocess** to preserve isolation.

## ⚠️ Important Warnings & Limitations

FractalTextGuard is an **experimental research tool**, not a reliable AI-detector for high-stakes decisions
(academic misconduct accusations, legal disputes, punitive actions).

- Metrics (DFA/Hurst/LRD, entropy, box-counting proxies) are **unstable on short texts**. Recommended minimum: **>= 1000 tokens** (or large documents / corpora).
- **Human writing styles vary widely**: neurodivergent authors (autism/ADHD/dyslexia), non-native speakers, and highly formal/technical writing may trigger **false WARNING/CRITICAL**.
- Differences are often clearer at **corpus-level**, not single-document certainty.
- **Never use as sole evidence**. Combine with human review and complementary signals.

## Architecture (Safety)

- **Core (Offline)**: deterministic, strict-offline, minimal dependencies.
- **Online (This repo)**: FastAPI + minimal UI + benchmarks.
- Communication: **subprocess only** (no shared imports).

## Install

```bash
pip install -e .
```

## Run API

```bash
export FTG_CORE_PATH="/absolute/path/to/fractaltextguard_core.py"
uvicorn ftg_online.api_server:app --host 127.0.0.1 --port 8000
```

Open UI: http://127.0.0.1:8000/

## Bench

Put test texts into `cases/*.txt`, then:

```bash
export FTG_CORE_PATH="/absolute/path/to/fractaltextguard_core.py"
ftg-bench --cases ./cases --out bench_report.json
```

## License

See LICENSE.md. Non-commercial research/education by default.
