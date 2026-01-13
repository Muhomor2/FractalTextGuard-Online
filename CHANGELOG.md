# Changelog

All notable changes to FractalTextGuard-Online will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-01-13

### Added
- Initial release of FractalTextGuard-Online research platform
- FastAPI-based REST API with `/v1/analyze` endpoint
- Enhanced Web UI with:
  - Real-time token counting with warnings for <1000 tokens
  - Progress indicators for long-running analyses
  - Structured result display (verdict, confidence, metrics)
  - Export functionality for JSON reports
  - Example text loading (short, academic, repetitive patterns)
- Subprocess isolation for Core execution (security)
- SHA256 integrity checking for Core binary
- Configurable limits (timeout, text size, stdout size)
- Comprehensive error handling and validation
- Benchmark runner with environmental tracking
- Ethics documentation and limitations warnings
- Test cases for different text patterns

### Security
- Content Security Policy headers
- No shell injection (shell=False in subprocess)
- Input validation and size limits
- Timeout protection against DoS
- No data storage by default

### Documentation
- README.md with clear installation and usage
- ETHICS.md with research-only guidelines
- LIMITATIONS.md with technical constraints
- CITATION.cff for academic citation
