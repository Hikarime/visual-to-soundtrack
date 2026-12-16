"""Execute the data mining notebook in place, with a backend that serves the freshly saved model.

The backend loads the model once at start-up, so the notebook's API example (B.8) must talk to a backend
started after the model is saved (B.7). This script runs the cells in order and, just before the first
cell that calls the API, starts a temporary backend on port 8001 for it.

Usage (needs the DEAM data and MERT features, see README):
    .venv\\Scripts\\python.exe ml\\run_notebook.py
"""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "notebooks" / "VisualToSoundtrack_DEAM.ipynb"
PORT = 8001


def start_backend() -> subprocess.Popen:
    with socket.socket() as probe:
        if probe.connect_ex(("127.0.0.1", PORT)) == 0:
            sys.exit(f"port {PORT} is already in use; stop that server first, so the example talks to the new model")
    proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(PORT)],
                            cwd=ROOT / "backend", stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    for _ in range(120):
        if proc.poll() is not None:
            sys.exit(f"backend exited during start-up:\n{proc.stderr.read()[-2000:]}")
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{PORT}/api/health", timeout=10)
            return proc
        except OSError:
            time.sleep(1)
    proc.kill()
    sys.exit("backend did not start within two minutes")


def main() -> None:
    os.environ["VTS_API"] = f"http://127.0.0.1:{PORT}"  # inherited by the kernel
    nb = nbformat.read(NOTEBOOK, as_version=4)
    client = NotebookClient(nb, timeout=3600, kernel_name="python3", resources={"metadata": {"path": str(NOTEBOOK.parent)}})
    backend = None
    try:
        with client.setup_kernel():
            for index, cell in enumerate(nb.cells):
                if cell.cell_type != "code":
                    continue
                if backend is None and "/api/predict" in cell.source:
                    backend = start_backend()
                print(f"cell {index}", flush=True)
                client.execute_cell(cell, index)
    finally:
        if backend is not None:
            backend.terminate()
            backend.wait(timeout=30)
    nbformat.write(nb, NOTEBOOK)
    print("notebook executed:", NOTEBOOK.relative_to(ROOT))


if __name__ == "__main__":
    main()
