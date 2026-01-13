import argparse
import json
import platform
import sys
import time
from pathlib import Path
from typing import Dict, Any, List

from ..core_runner import run_core_analyzer
from ..config import FTG_CORE_PATH


def main():
    ap = argparse.ArgumentParser(description="FractalTextGuard-Online benchmark runner")
    ap.add_argument("--cases", required=True, help="Directory with .txt cases")
    ap.add_argument("--out", default="bench_report.json")
    ap.add_argument("--seed", type=int, default=1337, help="Reserved for synthetic generators (if you add them).")
    args = ap.parse_args()

    cases_dir = Path(args.cases)
    if not cases_dir.is_dir():
        raise SystemExit(f"Cases dir not found: {cases_dir}")

    files = sorted([p for p in cases_dir.glob("*.txt") if p.is_file()])

    env = {
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "ftg_core_path": FTG_CORE_PATH,
        "seed": args.seed,
    }

    results: List[Dict[str, Any]] = []
    for fp in files:
        text = fp.read_text(encoding="utf-8", errors="replace")
        t0 = time.time()
        try:
            report, core_id = run_core_analyzer(text)
            dt_ms = int((time.time() - t0) * 1000)
            results.append({
                "file": fp.name,
                "ok": True,
                "duration_ms": dt_ms,
                "core": core_id,
                "verdict": report.get("verdict", report.get("summary", {}).get("verdict")),
                "report": report,
            })
        except Exception as e:
            dt_ms = int((time.time() - t0) * 1000)
            results.append({
                "file": fp.name,
                "ok": False,
                "duration_ms": dt_ms,
                "error": str(e),
            })

    out = {"env": env, "results": results}
    Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"OK: wrote {args.out} ({len(results)} cases)")


if __name__ == "__main__":
    main()
