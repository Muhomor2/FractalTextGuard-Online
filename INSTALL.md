# Installation Guide

## Prerequisites

- Python 3.10 or higher
- FractalTextGuard Core (offline analyzer)

## Step 1: Install FractalTextGuard-Online

```bash
git clone https://github.com/Muhomor2/FractalTextGuard-Online.git
cd FractalTextGuard-Online
pip install -e .
```

Or from archive:
```bash
unzip FractalTextGuard-Online_v0.1.0.zip
cd FractalTextGuard-Online_v0.1.0
pip install -e .
```

## Step 2: Configure Core Path

Set environment variable pointing to your FractalTextGuard Core:
```bash
export FTG_CORE_PATH="/absolute/path/to/fractaltextguard_core.py"
```

Or edit `src/ftg_online/config.py` directly.

## Step 3: Test Installation

```bash
# Test basic functionality
python -c "from ftg_online.config import FTG_CORE_PATH; print('Core path:', FTG_CORE_PATH)"

# Run benchmark on provided cases
ftg-bench --cases ./cases --out test_report.json
```

## Step 4: Start API Server

```bash
ftg-api
```

Then open: http://127.0.0.1:8000/

## Advanced Configuration

### Environment Variables

- `FTG_CORE_PATH`: Path to offline Core script (required)
- `FTG_CORE_TIMEOUT_SEC`: Core execution timeout (default: 60)
- `FTG_MAX_TEXT_CHARS`: Maximum input text size (default: 200000)
- `FTG_MAX_STDOUT_BYTES`: Maximum Core output size (default: 10MB)

### Production Deployment

For production use, consider:
- Rate limiting (slowapi or nginx)
- HTTPS termination
- Authentication if needed
- Log monitoring
- Resource limits (Docker/systemd)

## Troubleshooting

### Common Issues

1. **"FTG_CORE_PATH is not set"**
   - Solution: Set environment variable or edit config.py

2. **"Core failed (exit=1)"**
   - Check Core dependencies and CLI interface
   - Verify Core accepts `--input <file> --json`

3. **Timeout errors**
   - Increase `FTG_CORE_TIMEOUT_SEC` for large texts
   - Check system resources

### Debug Mode

```bash
uvicorn ftg_online.api_server:app --reload --log-level debug
```
