# Visual-to-Soundtrack

*Emotion-aware soundtrack recommendation for visuals*

Upload an image, describe the mood and how the work will be used, and Visual-to-Soundtrack recommends background music whose **predicted emotion** matches the image. It checks whether each track's Creative Commons license allows that use, explains the decision with cited license text, and renders the image and chosen track into an MP4 with an attribution file.

Course project for **SWE402 Data Mining**.

---

## Architecture

```
┌────────────┐  /api   ┌──────────────────────────────────────────────┐
│  frontend  │ ──────► │  backend (FastAPI)                           │
│ React+nginx│         │   /api/predict  music-emotion model (joblib) │
└────────────┘         │   /api/qa       RAG ───────────────► qdrant  │
                       │   /api/agent    LangGraph agent ─► Gemini API│
                       │   /api/projects /api/tracks /api/moods       │
                       │   /api/health                                │
                       │   FFmpeg (image + music → MP4)               │
                       └───────────────────────┬──────────────────────┘
                                               ▼
                                             mongo
```

| Container | Role |
|---|---|
| `frontend` | React + Vite + TypeScript UI served by nginx; proxies `/api` to the backend |
| `backend` | FastAPI: prediction, RAG, agent, media rendering |
| `mongo` | Application data: projects, agent runs, predictions |
| `qdrant` | Vector database for the license-document index |

Offline steps, which are not part of the running app: DEAM feature extraction, model training (notebook), catalog feature extraction, and document collection.

---

## How it works

1. **Music emotion model (data mining core).** We train regression models on the DEAM dataset (about 1,744 45-second clips with human-rated static *valence* and *arousal*). Features are 88 openSMILE eGeMAPSv02 functionals. DEAM audio and catalog audio both go through the same extraction function, so training and inference use identical features. Data is split by artist, and Dummy, Ridge and Random Forest regressors are compared with cross-validation and tuning.
2. **Image → target emotion.** Gemini analyses the image and picks mood words from a fixed vocabulary. Each word has a preset valence/arousal coordinate, and their average is the target. A mood the user states explicitly overrides the image.
3. **Recommendation.** The catalog has 15–20 CC BY 4.0 tracks plus 2–3 CC BY-NC 4.0 tracks, each represented by a fixed 45-second excerpt. Tracks whose license does not allow the intended use (personal / non-commercial / commercial) are filtered out first, so BY-NC tracks are excluded for commercial use. The model then predicts valence and arousal for the remaining tracks, the predictions are clipped to [-1, 1], and tracks are ranked by Euclidean distance to the target.
4. **RAG.** Official Creative Commons pages (license deeds, legal code, FAQ, attribution guidance) are split into chunks and embedded offline with Gemini. The precomputed vectors ship with the image and are loaded into Qdrant on first start. The licence texts are nearly identical, so when a question names a licence, retrieval takes three passages from that licence's own deed and legal code and two from general guidance (FAQ, attribution guide); without this, a CC BY question retrieved three CC BY-NC passages out of five. Statements about what a license allows cite retrieved CC passages. Statements about what this app lets you export cite the app's own export rules, which are labelled separately.
5. **Agent.** A LangGraph agent with four tools:
   - `recommend_music` (prediction; calls `/api/predict` over HTTP)
   - `search_license_knowledge` (retrieval)
   - `create_video` (action; FFmpeg render plus attribution)
   - `save_project` (action; MongoDB)

   It picks only the tools a request needs. For a soundtrack request, its reply explains each pick with the model's predicted emotion and the retrieved license conditions. Every request, tool call and reply is stored.
6. **Frontend.** One Studio page. The user's image is the preview of the finished video: the chosen track's title and the waveform of its analysed excerpt (decoded in the browser) sit over it. An emotion map shows the mood vocabulary, every catalog track at its predicted emotion (from `/api/predict`), how the image reads, and the target. The agent's reply is shown with its sources and a timeline of its tool calls. The page takes its colours from the image: K-Means (k = 4) over a downsampled copy of its pixels gives the ground and accent colours. A License assistant page and a Saved projects page complete the app.

---

## Tech stack

Python 3.13 · FastAPI · scikit-learn · opensmile · LangGraph + `langchain-google-genai` · Gemini API (`gemini-3.5-flash-lite`, `gemini-embedding-001`) · Qdrant · MongoDB · FFmpeg · React + Vite + TypeScript · Docker Compose

---

## Progress

| Milestone | Scope | Status |
|---|---|---|
| M0 Environment | Toolchain; opensmile and Gemini capability checks; Docker | ✅ Done |
| M1 Data & model | DEAM preparation, EDA, model comparison and tuning (notebook) | ✅ Done (the `/api/predict` example is added in M2) |
| M2 Backend core | `/api/predict`, catalog, recommendation, `/api/qa` (RAG), MongoDB | ✅ Done |
| M3 Agent & video | LangGraph tools, FFmpeg rendering, attribution | ✅ Done |
| M4 Frontend | Studio page, License assistant, Saved projects | ✅ Done |
| M5 Data mining & evaluation | Algorithm and feature-set selection on the development set, offline recommendation evaluation, catalog vs DEAM comparison, larger catalog, RAG and agent evaluation | ⏳ Next |
| M6 Deployment | Dockerfiles, Compose, Docker Hub images, fresh-environment test | ☐ |
| M7 Report & submission | Architecture diagram, report, demo video | ☐ |

Verified so far:
- opensmile 2.6.0 extracts 88 eGeMAPS features, with identical results across runs.
- The default chat model is `gemini-3.5-flash-lite`: it handles image input, tool calling and structured output, answers in about 2 seconds, and has a larger free-tier quota. `gemini-3.5-flash` took 15–110 seconds per answer in testing and quickly hit the free-tier limit (HTTP 429), so it is only the last fallback. On 429 or 5xx errors, direct Gemini calls (image analysis, RAG answers) retry with backoff and then move to the next model. A failed agent run is repeated with the next model only if no action tool has succeeded yet (and never after hitting the step limit); once a video or saved record exists, the run is not repeated and the completed steps are reported.
- `gemini-embedding-001` returns 3072-dimension vectors; the RAG index stores 768-dimension vectors (264 chunks from 14 Creative Commons pages). The free tier allows about 100 embedded texts per minute, so the index is built offline and only loaded at start-up.
- A request for a model may be served by a newer version (for example `gemini-3.5-flash` by `gemini-3.6-flash`); the served version is recorded with each answer.
- Agent scenarios (`eval/agent_scenarios.py`): licence question only, soundtrack request (non-commercial), the same target for commercial use (BY-NC tracks excluded and explained), video export, and a request without an image. The script checks the tools used and their order, that every licence among the picks is backed by a cited lookup, the saved record and the video files; 15/15 runs passed (3 rounds). A full soundtrack request takes about 15–45 seconds.
- Docker Engine 29.10 and Compose v5.8 run containers.

Model results (DEAM, 1,744 clips; test set = about 20% of artist groups, never used for training, tuning or model selection; scale [-1, 1]):

| Target | Selected model | Test MAE | Test R² | Pearson r | Mean-baseline MAE |
|---|---|---|---|---|---|
| Valence | Random Forest | 0.171 | 0.462 | 0.680 | 0.249 |
| Arousal | Random Forest | 0.176 | 0.503 | 0.709 | 0.280 |

All 19 clips by Kevin MacLeod, the catalog's main composer, are in the test set: MAE 0.144 for valence and 0.239 for arousal.

Full analysis: [`notebooks/VisualToSoundtrack_DEAM.ipynb`](notebooks/VisualToSoundtrack_DEAM.ipynb). Figures and result tables: `docs/`.

---

## Repository layout

```
notebooks/   data preparation, EDA and model development (Task 2a/2b)
ml/          shared feature extraction and catalog build scripts
catalog/     track sources and licenses (sources.json) and the built catalog with features (catalog.json); audio is not committed
rag/         Creative Commons pages, index builder and precomputed chunk embeddings
backend/     FastAPI app, agent, tests
frontend/    React app
scripts/     environment check scripts
eval/        RAG and agent evaluation
docs/        figures and result tables, planned extensions beyond the current scope
```

The implementation plan is in [`PROJECT_PLAN.md`](PROJECT_PLAN.md).

---

## Getting started (development)

Requirements: Python 3.13, Node 24, FFmpeg, Docker Desktop.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r ml\requirements.txt
Copy-Item .env.example .env   # then set GEMINI_API_KEY
.\.venv\Scripts\python.exe scripts\m0_check_opensmile.py
.\.venv\Scripts\python.exe scripts\m0_check_gemini.py
```

Reproduce the data mining work (needs the DEAM audio, annotations and metadata from the official site, extracted under `data/raw/deam/`). The notebook's last cell (B.5) calls the running backend. The backend loads the model once at start-up, so when the notebook saves a new model (B.4), restart the backend before running B.5:

```powershell
.\.venv\Scripts\python.exe ml\extract_deam_features.py data\raw\deam data\processed\deam_egemaps.csv
.\.venv\Scripts\jupyter nbconvert --to notebook --execute --inplace notebooks\VisualToSoundtrack_DEAM.ipynb
```

Run the backend locally (databases in Docker, API on the host). Catalog audio is not stored in Git: after a fresh clone, run `.\.venv\Scripts\python.exe ml\build_catalog.py` once to download it (the Docker image already contains it):

```powershell
docker compose -f docker-compose.dev.yml up -d
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
cd backend; ..\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

Run the frontend (Vite proxies `/api` to port 8000):

```powershell
npm --prefix frontend install
npm --prefix frontend run dev
```

Then open <http://localhost:5173> for the app, or <http://localhost:8000/docs> for the API. From the repository root, rebuild the RAG index with `.\.venv\Scripts\python.exe rag\build_index.py` (needs `GEMINI_API_KEY`; the precomputed index is already in the repository). Run the tests with `..\.venv\Scripts\python.exe -m pytest` inside `backend/`. With the backend running, `.\.venv\Scripts\python.exe eval\agent_scenarios.py` runs the five agent scenarios against the live API and writes `eval/results/agent_scenarios.json`.

A single-command Docker Compose deployment will be added in milestone M6.

### Configuration

| Variable | Default | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | — | Required. Gemini API key |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite` | Chat, vision and tool-calling model |
| `GEMINI_FALLBACK_MODELS` | `gemini-3.1-flash-lite,gemini-3.5-flash` | Tried in order when a model keeps failing (HTTP 429/5xx) after retries |
| `GEMINI_EMBEDDING_MODEL` | `gemini-embedding-001` | RAG embeddings |

---

## Data and licensing

- **DEAM** (training): <https://cvml.unige.ch/databases/DEAM/>. Released under CC BY-NC for non-commercial research. It is not included in this repository or in the Docker images; download it from the official site.
- **Catalog music**: CC BY 4.0 tracks by Kevin MacLeod (incompetech.com) and Scott Buckley, plus a few CC BY-NC 4.0 tracks used to demonstrate license filtering. Per-track credits will be listed in `ATTRIBUTION.md`.
- **Fonts**: Instrument Serif and Instrument Sans (SIL Open Font License 1.1), self-hosted through Fontsource.
- **Creative Commons documents** (RAG): the license legal code is dedicated to the public domain (CC0), and other creativecommons.org content is licensed under CC BY 4.0.
- License checks in this app are an aid only, **not legal advice**.
