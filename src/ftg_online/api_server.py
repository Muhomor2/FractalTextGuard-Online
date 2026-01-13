from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

from .config import MAX_TEXT_CHARS
from .core_runner import run_core_analyzer

app = FastAPI(title="FractalTextGuard-Online", version="0.1.0")


class AnalyzeIn(BaseModel):
    text: str


@app.post("/v1/analyze")
async def analyze(payload: AnalyzeIn, request: Request):
    text = payload.text or ""
    if len(text) > MAX_TEXT_CHARS:
        raise HTTPException(status_code=413, detail=f"Text too long (> {MAX_TEXT_CHARS} chars).")
    try:
        report, _core_id = run_core_analyzer(text)
        return {"ok": True, "report": report}
    except ValueError as e:
        return JSONResponse(status_code=400, content={"ok": False, "error": str(e)})


@app.get("/", response_class=HTMLResponse)
async def ui():
    html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8"/>
  <title>FractalTextGuard Online</title>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 16px; max-width: 980px; }}
    textarea {{ width: 100%; box-sizing: border-box; }}
    .row {{ display: flex; gap: 8px; flex-wrap: wrap; margin: 8px 0; }}
    button {{ padding: 10px 12px; cursor: pointer; }}
    .muted {{ opacity: 0.8; font-size: 0.95em; }}
    .warn {{ color: #8a5a00; }}
    .ok {{ color: #1a7f37; }}
    .bad {{ color: #b42318; }}
    #progress {{ display:none; margin: 10px 0; padding: 10px; border: 1px solid #ddd; border-radius: 8px; }}
    .bar {{ height: 10px; width: 100%; background: #eee; border-radius: 999px; overflow: hidden; }}
    .bar > div {{ height: 100%; width: 100%; animation: ind 1.2s infinite linear; transform-origin: left; background: #999; }}
    @keyframes ind {{ 0% {{ transform: scaleX(0.15);}} 50% {{transform: scaleX(0.65);}} 100% {{transform: scaleX(0.15);}} }}
    .grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 10px; }}
    .card {{ border: 1px solid #ddd; border-radius: 10px; padding: 10px; }}
    .verdict {{ font-weight: bold; font-size: 1.1em; }}
    pre {{ white-space: pre-wrap; word-break: break-word; }}
  </style>
</head>
<body>
  <h2>FractalTextGuard-Online (Research UI)</h2>
  <p class="muted">
    ⚠️ Research-only. Not for accusations/legal decisions. Short texts are unstable; neurodivergent/non-native styles may trigger false positives.
  </p>

  <div class="row muted">
    <div>Token estimate: <span id="tok">0</span> <span id="tokHint"></span></div>
  </div>

  <textarea id="t" rows="10" placeholder="Paste text here..."></textarea>

  <div class="row">
    <button onclick="runAnalyze()">Analyze</button>
    <button onclick="loadEx('short')">Example: short (warning)</button>
    <button onclick="loadEx('academic')">Example: academic</button>
    <button onclick="loadEx('repetitive')">Example: repetitive</button>
    <button onclick="exportJSON()">Export JSON</button>
  </div>

  <div id="progress">
    <div class="bar"><div></div></div>
    <div class="muted" style="margin-top:6px;">Analyzing... may take up to 60 seconds</div>
  </div>

  <div id="result" class="grid" style="display:none;">
    <div class="card">
      <div class="verdict">Verdict: <span id="v"></span></div>
      <div class="muted">Confidence: <span id="c"></span></div>
      <div class="muted">Notes: <span id="n"></span></div>
    </div>
    <div class="card">
      <div><b>Key metrics</b></div>
      <div class="muted" id="m"></div>
    </div>
    <div class="card" style="grid-column: 1 / -1;">
      <details>
        <summary><b>Raw JSON</b></summary>
        <pre id="raw"></pre>
      </details>
    </div>
  </div>

  <div class="card" style="margin-top:10px;">
    <b>Status</b>
    <pre id="out" class="muted"></pre>
  </div>

<script>
  let lastData = null;

  function tokenEstimate(text) {{
    const s = (text || "").trim();
    if (!s) return 0;
    return s.split(/\s+/).length;
  }}

  function updateTok() {{
    const text = document.getElementById("t").value;
    const tok = tokenEstimate(text);
    document.getElementById("tok").textContent = tok.toString();
    const hint = document.getElementById("tokHint");
    if (tok < 1000) {{
      hint.textContent = "⚠️ recommended: > 1000 tokens";
      hint.className = "warn";
    }} else {{
      hint.textContent = "✅";
      hint.className = "ok";
    }}
  }}

  document.getElementById("t").addEventListener("input", updateTok);
  updateTok();

  function setProgress(on) {{
    document.getElementById("progress").style.display = on ? "block" : "none";
  }}

  async function postJSON(url, data) {{
    const res = await fetch(url, {{
      method: "POST",
      headers: {{"Content-Type":"application/json"}},
      body: JSON.stringify(data)
    }});
    const txt = await res.text();
    let obj = null;
    try {{ obj = JSON.parse(txt); }} catch(e) {{}}
    if (!res.ok) {{
      const msg = obj && (obj.detail || obj.error) ? (obj.detail || obj.error) : txt;
      throw new Error(msg || ("HTTP " + res.status));
    }}
    return obj;
  }}

  function safeGet(o, path, defv=null) {{
    try {{
      return path.split(".").reduce((a,k)=>a && a[k], o) ?? defv;
    }} catch(e) {{ return defv; }}
  }}

  function showResult(data) {{
    lastData = data;
    document.getElementById("result").style.display = "grid";

    // Try multiple likely places for verdict
    const verdict = safeGet(data, "report.verdict", null) ||
                    safeGet(data, "report.summary.verdict", null) ||
                    safeGet(data, "verdict", null) ||
                    "UNKNOWN";

    const conf = safeGet(data, "report.confidence", null) ||
                 safeGet(data, "confidence", null) ||
                 "n/a";

    const notes = safeGet(data, "warning", null) || safeGet(data, "note", null) || "";

    const vEl = document.getElementById("v");
    vEl.textContent = verdict;

    vEl.className = (verdict === "HEALTHY") ? "ok" : (verdict === "CRITICAL" ? "bad" : "warn");

    document.getElementById("c").textContent = String(conf);
    document.getElementById("n").textContent = String(notes);

    // Show metrics if present
    const H = safeGet(data, "report.metrics.H", safeGet(data, "report.analysis.result.dfa_primary.H", null));
    const D = safeGet(data, "report.metrics.D_box", safeGet(data, "report.analysis.result.box_counting_graph.D_hat", null));
    const ent = safeGet(data, "report.metrics.entropy", null);
    const rep = safeGet(data, "report.metrics.repeat_rate", null);

    const parts = [];
    if (H !== null) parts.push("H (Hurst): " + H);
    if (D !== null) parts.push("D_box: " + D);
    if (ent !== null) parts.push("Entropy: " + ent);
    if (rep !== null) parts.push("Repeat rate: " + rep);
    document.getElementById("m").textContent = parts.length ? parts.join(" | ") : "Metrics not exposed in this report schema.";

    document.getElementById("raw").textContent = JSON.stringify(data, null, 2);
  }}

  async function runAnalyze() {{
    const out = document.getElementById("out");
    out.textContent = "";
    const text = document.getElementById("t").value;
    if (!text.trim()) {{ out.textContent = "Error: No text provided"; return; }}

    setProgress(true);
    try {{
      const data = await postJSON("/v1/analyze", {{text}});
      out.textContent = "OK";
      showResult(data);
    }} catch (e) {{
      out.textContent = "Error: " + e.message;
    }} finally {{
      setProgress(false);
    }}
  }}

  function exportJSON() {{
    if (!lastData) {{
      document.getElementById("out").textContent = "Nothing to export yet (run Analyze first).";
      return;
    }}
    const blob = new Blob([JSON.stringify(lastData, null, 2)], {{type:"application/json"}});
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "ftg_analysis_" + new Date().toISOString().replaceAll(":","-") + ".json";
    a.click();
    URL.revokeObjectURL(url);
  }}

  function loadEx(kind) {{
    const ex = {{
      short: "Short text example. Too short for stable DFA/LRD estimates. Expect WARNING and wide uncertainty.",
      academic: "This is a longer academic-style example text. It contains structured phrasing, citations-like patterns, and consistent terminology across paragraphs. The goal is to observe how long-range structure metrics behave on longer coherent writing that maintains thematic consistency and logical flow. Academic texts typically exhibit certain fractal properties due to their hierarchical structure, from paragraph organization to sentence construction. This extended example should provide sufficient tokens for more stable Hurst exponent estimation while demonstrating the kind of structured writing that fractal analysis aims to characterize. The repetitive use of technical vocabulary and formal register creates patterns that may be detectable through long-range dependence analysis.",
      repetitive: "A A A A A A A. Repetition repetition repetition. Same same same. This pattern is intentionally repetitive to trigger repetition/compressibility signals. The same words appear again and again. Repetitive patterns like this should show clear signatures in entropy measurements and box-counting dimensions. Repetition repetition repetition creates obvious structure that fractal analysis should easily detect."
    }};
    document.getElementById("t").value = ex[kind] || "";
    updateTok();
  }}
</script>
</body>
</html>"""
    resp = HTMLResponse(content=html)
    resp.headers["Content-Security-Policy"] = "default-src 'self' 'unsafe-inline'"
    return resp


def main():
    import uvicorn
    uvicorn.run("ftg_online.api_server:app", host="127.0.0.1", port=8000, reload=False)
