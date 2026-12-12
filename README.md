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
                       │   /api/projects /api/tracks /api/videos      │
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
3. **Recommendation.** The model predicts valence and arousal for each catalog track: 15–20 CC BY 4.0 tracks plus 2–3 CC BY-NC tracks, each represented by a fixed 45-second excerpt. Tracks are ranked by Euclidean distance to the target and filtered by license and intended use (personal / non-commercial / commercial). For commercial use, BY-NC tracks are excluded.
4. **RAG.** Official Creative Commons pages (license deeds, legal code, FAQ, attribution guidance) are split into chunks, embedded with Gemini and stored in Qdrant. Answers are based only on the retrieved passages and cite their sources.
5. **Agent.** A LangGraph agent with four tools:
   - `recommend_music` (prediction; calls `/api/predict` over HTTP)
   - `search_license_knowledge` (retrieval)
   - `create_video` (action; FFmpeg render plus attribution)
   - `save_project` (action; MongoDB)

   It picks only the tools a request needs. For a soundtrack request, its reply explains each pick with the model's predicted emotion and the retrieved license conditions. Every request, tool call and reply is stored.

---

## Tech stack

Python 3.13 · FastAPI · scikit-learn · opensmile · LangGraph + `langchain-google-genai` · Gemini API (`gemini-3.5-flash`, `gemini-embedding-001`) · Qdrant · MongoDB · FFmpeg · React + Vite + TypeScript · Docker Compose

---

## Progress

| Milestone | Scope | Status |
|---|---|---|
| M0 Environment | Toolchain; opensmile and Gemini capability checks; Docker | ✅ Done |
| M1 Data & model | DEAM preparation, EDA, model comparison and tuning (notebook) | ⏳ Next |
| M2 Backend core | `/predict`, catalog, recommendation, `/qa` (RAG), MongoDB | ☐ |
| M3 Agent & video | LangGraph tools, FFmpeg rendering, attribution | ☐ |
| M4 Frontend | Studio (with saved-projects sidebar) and License pages | ☐ |
| M5 Deployment | Dockerfiles, Compose, Docker Hub images, fresh-environment test | ☐ |
| M6 Evaluation & report | RAG and agent evaluation, report, demo video | ☐ |

Verified so far:
- opensmile 2.6.0 extracts 88 eGeMAPS features, with identical results across runs.
- `gemini-3.5-flash` and its fallback `gemini-3.5-flash-lite` both handle image input and tool calling.
- `gemini-embedding-001` returns 3072-dimension vectors.
- Docker Engine 29.10 and Compose v5.8 run containers.

---

## Repository layout

```
notebooks/   data preparation, EDA and model development (Task 2a/2b)
ml/          shared feature extraction and catalog build scripts
catalog/     catalog metadata (audio files are not committed)
rag/         license documents and index builder
backend/     FastAPI app, agent, tests
frontend/    React app
scripts/     environment check scripts
eval/        RAG and agent evaluation
docs/        planned extensions beyond the current scope
```

The implementation plan is in [`PROJECT_PLAN.md`](PROJECT_PLAN.md).

---

## Getting started (development)

Requirements: Python 3.13, Node 24, FFmpeg, Docker Desktop.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install google-genai python-dotenv opensmile pillow
Copy-Item .env.example .env   # then set GEMINI_API_KEY
.\.venv\Scripts\python.exe scripts\m0_check_opensmile.py
.\.venv\Scripts\python.exe scripts\m0_check_gemini.py
```

A single-command Docker Compose deployment will be added in milestone M5.

### Configuration

| Variable | Default | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | — | Required. Gemini API key |
| `GEMINI_MODEL` | `gemini-3.5-flash` | Chat, vision and tool-calling model |
| `GEMINI_FALLBACK_MODEL` | `gemini-3.5-flash-lite` | Used when the main model is overloaded (HTTP 503) |
| `GEMINI_EMBEDDING_MODEL` | `gemini-embedding-001` | RAG embeddings |

---

## Data and licensing

- **DEAM** (training): <https://cvml.unige.ch/databases/DEAM/>. Released under CC BY-NC for non-commercial research. It is not included in this repository or in the Docker images; download it from the official site.
- **Catalog music**: CC BY 4.0 tracks by Kevin MacLeod (incompetech.com) and Scott Buckley, plus a few CC BY-NC tracks used to demonstrate license filtering. Per-track credits will be listed in `ATTRIBUTION.md`.
- **Creative Commons documents** (RAG): the license legal code is dedicated to the public domain (CC0), and other creativecommons.org content is licensed under CC BY 4.0.
- License checks in this app are an aid only, **not legal advice**.
