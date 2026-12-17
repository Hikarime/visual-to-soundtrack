"""Screen chat models through OpenRouter on the agent scenarios (PROJECT_PLAN.md §4.6).

For each model: start the API on a spare port with LLM_PROVIDER=openrouter and that model alone (no fallback,
so failures show), run eval/agent_scenarios.py once per scenario, record pass rate, latency and the cost
OpenRouter reports for the key (the change in the key's total spend, so other use of the key at the same time
would be counted too). Needs MongoDB and Qdrant running, and GEMINI_API_KEY (embeddings) plus
OPENROUTER_API_KEY in .env. Do not run it while another scenario run is in progress (scenarios 7/8 check that
nothing else changes files or project records).

    .venv\\Scripts\\python.exe eval\\model_screen.py anthropic/claude-haiku-5.5 google/gemini-3.8-flash
    .venv\\Scripts\\python.exe eval\\model_screen.py --report

Outputs eval/results/<name>/<model>.json (scenario results) and summary.json (default name: model_screen).
"""

from __future__ import annotations

import argparse
import json
import os
import socket
import statistics
import subprocess
import sys
import time
from pathlib import Path

import httpx
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "eval" / "results" / "model_screen"
PORT = 8002
PY = sys.executable


def key_usage(key: str) -> float | None:
    """Total spend on the OpenRouter key in USD, as OpenRouter reports it."""
    try:
        resp = httpx.get("https://openrouter.ai/api/v1/key", headers={"Authorization": f"Bearer {key}"}, timeout=20)
        resp.raise_for_status()
        return float(resp.json()["data"]["usage"])
    except (httpx.HTTPError, KeyError, TypeError, ValueError):
        return None


def wait_ready(proc: subprocess.Popen, timeout: float = 120) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if proc.poll() is not None:
            raise RuntimeError(f"API exited with code {proc.returncode}")
        try:
            if httpx.get(f"http://127.0.0.1:{PORT}/api/tracks", timeout=5).status_code == 200:
                return
        except httpx.HTTPError:
            pass
        time.sleep(2)
    raise RuntimeError("API did not become ready")


def screen(model: str, repeat: int, key: str) -> dict:
    with socket.socket() as s:
        if s.connect_ex(("127.0.0.1", PORT)) == 0:
            raise RuntimeError(f"port {PORT} is in use")
    # The agent's prediction tool calls this same server; the key whose spend is measured is the one it uses.
    env = {**os.environ, "LLM_PROVIDER": "openrouter", "OPENROUTER_MODEL": model, "OPENROUTER_FALLBACK_MODELS": "",
           "OPENROUTER_API_KEY": key, "API_BASE_URL": f"http://127.0.0.1:{PORT}"}
    proc = subprocess.Popen([PY, "-m", "uvicorn", "app.main:app", "--app-dir", "backend", "--host", "127.0.0.1",
                             "--port", str(PORT)], cwd=ROOT, env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    out = OUT / f"{model.replace('/', '__')}.json"
    try:
        wait_ready(proc)
        before = key_usage(key)
        done = subprocess.run([PY, str(ROOT / "eval" / "agent_scenarios.py"), "--repeat", str(repeat),
                               "--api", f"http://127.0.0.1:{PORT}", "--out", str(out),
                               "--label", f"openrouter:{model}"], cwd=ROOT)
        after = key_usage(key)
    finally:
        proc.terminate()
        proc.wait(timeout=30)
    cost = None if before is None or after is None else after - before
    if done.returncode != 0:  # e.g. the image analysis failed while creating a project: no results file
        return {"model": model, "passed": 0, "runs": 0, "median_s": None, "max_s": None,
                "cost_usd": None if cost is None else round(cost, 4),
                "failed_checks": [f"scenario run aborted (exit code {done.returncode})"]}
    return summarise(model, out, cost)


def summarise(model: str, path: Path, cost: float | None) -> dict:
    runs = [x for r in json.loads(path.read_text(encoding="utf-8"))["runs"] for x in r]
    seconds = [x["seconds"] for x in runs]
    failed = sorted({k for x in runs for k, v in x["checks"].items() if not v})
    return {"model": model, "passed": sum(x["passed"] for x in runs), "runs": len(runs),
            "median_s": round(statistics.median(seconds), 1), "max_s": round(max(seconds), 1),
            "cost_usd": None if cost is None else round(cost, 4), "failed_checks": failed}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("models", nargs="*")
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--report", action="store_true", help="print the saved summary")
    ap.add_argument("--name", default="model_screen", help="results folder under eval/results")
    args = ap.parse_args()
    global OUT
    OUT = ROOT / "eval" / "results" / args.name
    summary_path = OUT / "summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else {}
    if not args.report:
        # same precedence as the backend's settings: process environment first, then .env
        key = os.environ.get("OPENROUTER_API_KEY") or dotenv_values(ROOT / ".env").get("OPENROUTER_API_KEY")
        if not key:
            sys.exit("OPENROUTER_API_KEY is not set")
        OUT.mkdir(parents=True, exist_ok=True)
        for model in args.models:
            print(f"== {model}")
            summary[model] = screen(model, args.repeat, key)
            summary_path.write_text(json.dumps(summary, indent=1), encoding="utf-8")
    for row in summary.values():
        print(f"{row['model']:34} {row['passed']}/{row['runs']}  median {row['median_s']}s  max {row['max_s']}s  "
              f"cost ${row['cost_usd']}  failed: {', '.join(row['failed_checks']) or '-'}")


if __name__ == "__main__":
    main()
