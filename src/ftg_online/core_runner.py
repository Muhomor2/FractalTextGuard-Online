import hashlib
import json
import subprocess
import sys
from pathlib import Path
from typing import Dict, Any, Tuple

from .config import FTG_CORE_PATH, CORE_TIMEOUT_SEC, MAX_TEXT_CHARS, MAX_STDOUT_BYTES


def _sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _core_identity() -> Dict[str, str]:
    if not FTG_CORE_PATH or not Path(FTG_CORE_PATH).exists():
        return {"path": FTG_CORE_PATH or "", "sha256": "", "version": ""}

    core_hash = _sha256_file(FTG_CORE_PATH)
    version = ""

    # Best-effort scan for __version__ without importing core
    try:
        txt = Path(FTG_CORE_PATH).read_text(encoding="utf-8", errors="ignore")
        marker = "__version__"
        if marker in txt:
            line = next((ln for ln in txt.splitlines() if marker in ln and "=" in ln), "")
            version = line.split("=", 1)[1].strip().strip('"').strip("'")[:32]
    except Exception:
        pass

    return {"path": FTG_CORE_PATH, "sha256": core_hash, "version": version}


def run_core_analyzer(text: str) -> Tuple[Dict[str, Any], Dict[str, str]]:
    """Runs Core via subprocess and returns (report_json, core_identity).
    Core CLI must support: --input <file> --json
    """
    if not FTG_CORE_PATH or not Path(FTG_CORE_PATH).exists():
        raise ValueError("FTG_CORE_PATH is not set or invalid. Set env FTG_CORE_PATH to Core .py path.")

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Empty text.")

    if len(text) > MAX_TEXT_CHARS:
        raise ValueError(f"Text too large: {len(text)} chars > MAX_TEXT_CHARS={MAX_TEXT_CHARS}")

    core_id = _core_identity()

    tmp = Path("._ftg_online_input.txt")
    try:
        tmp.write_text(text, encoding="utf-8")

        cmd = [sys.executable, FTG_CORE_PATH, "--input", str(tmp), "--json"]

        p = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
            timeout=CORE_TIMEOUT_SEC,
        )

        out = p.stdout or b""
        if len(out) > MAX_STDOUT_BYTES:
            raise ValueError(f"Core stdout too large: {len(out)} bytes > MAX_STDOUT_BYTES={MAX_STDOUT_BYTES}")

        if p.returncode != 0:
            err = (p.stderr or b"").decode("utf-8", errors="replace")[:2000]
            raise ValueError(f"Core failed (exit={p.returncode}): {err}")

        try:
            report = json.loads(out.decode("utf-8", errors="strict"))
        except Exception:
            snippet = out[:200].decode("utf-8", errors="replace")
            raise ValueError(f"Core output is not valid JSON. Head: {snippet}")

        if not isinstance(report, dict):
            raise ValueError("Core JSON is not an object.")

        report.setdefault("core", core_id)
        report.setdefault("online", {"mode": "subprocess", "timeout_sec": CORE_TIMEOUT_SEC})

        return report, core_id

    except subprocess.TimeoutExpired:
        raise ValueError(f"Core timed out after {CORE_TIMEOUT_SEC} seconds.")
    finally:
        try:
            tmp.unlink()
        except Exception:
            pass
