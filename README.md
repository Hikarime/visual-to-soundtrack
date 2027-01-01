# Visual-to-Soundtrack

*Emotion-aware soundtrack recommendation for visuals*

Upload an image, describe the mood and how the work will be used, and Visual-to-Soundtrack recommends background music whose **predicted emotion** matches the image. It checks whether each track's Creative Commons license allows that use, explains the decision with cited license text, and renders the image and chosen track into an MP4 with an attribution file.

Course project for **SWE402 Data Mining**.

---

## Architecture

```
browser
   │  http://localhost:8080
   ▼
┌──────────────────────────┐
│ frontend (nginx + React) │
└──┬───────────────────────┘
   │  /api, /docs
   ▼
┌────────────────────────────────────────────────────────────────┐
│ backend (FastAPI)                                              │
│                                                                │
│ /api/projects  image analysis: weighted mood words             ├─► LLM API
│                target and project                              ├─► mongo
│                uploaded image                                  ├─► media volume
│                                                                │
│ /api/agent     LangGraph agent                                 ├─► LLM API
│   ├─ recommend_music ──────────► /api/predict, joblib model    │
│   ├─ search_license_knowledge ─► RAG, shared with /api/qa      ├─► qdrant, LLM API
│   ├─ save_project ─────────────► project record                ├─► mongo
│   └─ create_video ─────────────► FFmpeg, MP4 and credits       ├─► media volume, mongo
│                                                                │
│ /api/predict, /api/qa, /api/agent: requests and results        ├─► mongo
└────────────────────────────────────────────────────────────────┘
```

The LLM API is a hosted service outside Docker: DeepSeek, Gemini or OpenRouter. Gemini also embeds the questions for the search in Qdrant.

| Container | Role |
|---|---|
| `frontend` | React + Vite + TypeScript UI served by nginx; proxies `/api` and `/docs` to the backend |
| `backend` | FastAPI: prediction, RAG, agent, media rendering |
| `mongo` | Application data: projects, agent runs, predictions, license answers |
| `qdrant` | Vector database for the license-document index |

Offline steps, which are not part of the running app: DEAM feature extraction, model training (notebook), catalog feature extraction, and document collection.

---

## How it works

1. **Music emotion model (data mining core).** We train regression models on the DEAM dataset (1,744 45-second clips with human-rated static *valence* and *arousal*). Two kinds of features are compared: 88 hand-crafted openSMILE eGeMAPSv02 functionals, and a 768-value representation from MERT-v1-95M, a music model pretrained without labels (one layer, averaged over time). DEAM audio and catalog audio go through the same extraction functions, so training and inference use identical features. Data is split by artist; Ridge, Random Forest and SVR regressors are tuned and compared, against a mean (Dummy) baseline, with grouped cross-validation on the development set, which also chooses the feature set and MERT layer. The chosen setup (eGeMAPS + MERT; Ridge for valence, SVR for arousal) is retrained on all clips for the app.
2. **Image → target emotion.** The chat model analyses the image and picks mood words from a fixed vocabulary. Each word has a preset valence/arousal coordinate, and their weighted average is the target (the model gives each word a weight from 0 to 1 for how strongly it applies). A mood the user states explicitly overrides the image, and the user can move the target on the emotion map (or nudge it calmer, more energetic, brighter or more melancholic); the original reading is kept and can be restored.
3. **Recommendation.** The catalog has 34 CC BY 4.0 tracks plus 3 CC BY-NC 4.0 tracks, chosen to cover calm and energetic, sad and happy music, each represented by a fixed 45-second excerpt. Tracks whose license does not allow the intended use (personal / non-commercial / commercial) are filtered out first, so BY-NC tracks are excluded for commercial use. The model then predicts valence and arousal for the remaining tracks, the predictions are clipped to [-1, 1], and tracks are ranked by Euclidean distance to the target.
4. **RAG.** Official Creative Commons pages (license deeds, legal code, FAQ, attribution guidance) are split into chunks and embedded offline with Gemini. The precomputed vectors ship with the image and are loaded into Qdrant on first start. The licence texts are nearly identical, so when a question names a licence, retrieval takes passages from that licence's own deed and legal code (three for one licence, two each for two licences) and the rest from general guidance (FAQ, attribution guide). The front matter that every legal code repeats is kept once, as general guidance, so it does not take a licence's own slots. The model is told to cite a retrieved CC passage for every statement about what a license allows, and the app's own export rules, labelled separately, for what this app lets you export; citation numbers without a retrieved passage are removed, and answers without support are marked as not confirmed.
5. **Agent.** A LangGraph agent with four tools:
   - `recommend_music` (prediction; calls `/api/predict` over HTTP)
   - `search_license_knowledge` (retrieval)
   - `create_video` (action; FFmpeg render: a slow push-in over the image, fitted on a blurred copy of itself when it is not 16:9, fades, and an end credit with title, artist, licence and source; plus an attribution file, which also carries the image's own credit when it is known, as for the samples). The end credit needs an FFmpeg build that can draw text, as in the Docker image; with a local FFmpeg that cannot (some Windows builds), the video is exported without it and the attribution file and the reply say so.
   - `save_project` (action; MongoDB)

   It picks only the tools a request needs. For a soundtrack request, its reply explains each pick with the model's predicted emotion and the retrieved license conditions. Completed requests are stored with their tool calls and reply (a failed log write is reported in the server log and does not fail the request).
6. **Frontend.** One Studio page. The user's image is the preview of the finished video: the chosen track's title and the waveform of its analysed excerpt (decoded in the browser) sit over it. An emotion map shows the mood vocabulary, every catalog track at its predicted emotion (from `/api/predict`), how the image reads, and the target; clicking it proposes a new target, and the matches are found again for it. The agent's reply is shown with its sources and a timeline of its tool calls (licence lookups can run at the same time). Only matches saved for the current target can be exported. The page takes its colours from the image: K-Means (k = 4) over a downsampled copy of its pixels gives the ground and accent colours. A License assistant page and a Saved projects page complete the app.

---

## Tech stack

Python 3.13 · FastAPI · scikit-learn · opensmile · LangGraph + `langchain-openai` / `langchain-google-genai` · LLM API: DeepSeek API (`deepseek-flash`), the Gemini API (`gemini-3.5-flash-lite`) or OpenRouter (`anthropic/claude-sonnet-5.5`) · Gemini embeddings (`gemini-embedding-001`) · Qdrant · MongoDB · FFmpeg · React + Vite + TypeScript · Docker Compose

---

## Status

The application, the data mining work and the evaluation are complete, and the images on Docker Hub are the current version.

| Part | Scope |
|---|---|
| Data & model | DEAM preparation, exploratory analysis, algorithm, feature-set and hyperparameter selection on the development set, test-set and offline recommendation evaluation (notebook); comparison with published DEAM results (`docs/related_results.md`) |
| Backend | `/api/predict`, catalog, recommendation, `/api/qa` (RAG), LangGraph agent, FFmpeg rendering, MongoDB |
| Frontend | Studio page with target adjustment on the emotion map, License assistant, Saved projects |
| Evaluation | RAG questions, agent scenarios, chat-model selection, swap test, publisher-tag check, image-reading check (OASIS), one worked example (`eval/results/worked_example.md`) |
| Deployment | Dockerfiles, Compose, public multi-architecture images, release checks in a fresh folder |

Measured and verified:
- Extracting the MERT features for all 1,744 DEAM clips took about 20 minutes on the development laptop's RTX 5060 GPU (from the timestamps of the saved feature files); on CPU it takes much longer.
- The chat model (agent, licence answers, image analysis) was chosen on the agent scenarios (`eval/results/agent_review.md`): eight models were screened through OpenRouter, the four that passed every run were compared over three rounds, and the best of them, `anthropic/claude-sonnet-5.5` (24/24 runs on an earlier build, with the checks of that time), was then compared with `deepseek-flash` on the native DeepSeek API. DeepSeek matched it (24/24 runs; the same RAG answer score; the two runs used different builds) in about 44% less time (12.2 s against 21.8 s at the median for a full soundtrack request in each model's reviewed run, not counting the 2–5 s image analysis when the image is uploaded) and a small fraction of the cost (measured as the change in each account's balance, image analysis included: all DeepSeek requests of its first comparison together, 24 scenario runs, 48 RAG answers and three sample images, cost ¥0.18, about $0.025; Sonnet's 24 scenario runs in the model comparison alone cost $0.61, by the OpenRouter key's usage), so `deepseek-flash` is the default when a DeepSeek key is set. Its JSON mode takes no schema, so the expected schema is written into the prompt; its thinking mode is turned off, as the replies are short. DeepSeek's other models cannot read images, so its fallback is another vendor: `gemini-3.5-flash-lite` on the Gemini API, whose key the app needs anyway (checked by pointing the DeepSeek client at an unreachable address: image reading and a full agent run then completed on Gemini). With only a Gemini key the app uses `gemini-3.5-flash-lite` (with its fallbacks) on the native Gemini API, whose free tier (500 requests a day in the AI Studio quota for the key used here) also passed all 24 runs (20 served by Flash-Lite, 4 by its fallback; run before the latest prompt and tool changes); with an OpenRouter key and no DeepSeek key, or with `LLM_PROVIDER=openrouter`, Sonnet is used through OpenRouter (with `google/gemini-4-hydrogen` and `anthropic/claude-haiku-5.5` as fallbacks). Models whose OpenRouter entry does not list `temperature` are sent none. The upload box names the provider and model the image is sent to (`/api/health`). On 429 or 5xx errors, direct model calls (image analysis, RAG answers) retry with backoff and then move to the next model. A failed agent run is repeated with the next model only if no action tool has succeeded yet (and never after hitting the step limit). Once a video or saved record exists the run is not repeated: the reply is assembled from the results already obtained (tracks with their predicted values and their difference from the target, licence conditions that have citations, saved record, video), without calling the model again.
- `gemini-embedding-001` returns 3072-dimension vectors; the RAG index stores 768-dimension vectors (245 chunks from 14 Creative Commons pages). Embedding calls are rate-limited on the free tier; the index builder (`rag/build_index.py`) embeds at most 90 texts between 62 s pauses (sent in requests of up to 50 texts), which the free tier accepted. So the index is built offline and only loaded at start-up.
- A request for a model may be served by a newer version (for example `gemini-3.5-flash` by `gemini-3.6-flash`); the served version is recorded with each answer.
- Agent scenarios (`eval/agent_scenarios.py`, 8 scenarios × 3 rounds): licence question only, soundtrack request (non-commercial), the same target for commercial use (BY-NC tracks excluded and explained), video export, a follow-up question about the saved picks, a refused BY-NC export in a commercial project, a refused export without image rights, and a request without an image. The script checks the tools used and their order, that each track is named with its own predicted values, that every licence among the picks is backed by a cited lookup from its own documents, that every citation number has a source, the saved record and the video files, and that refused exports leave the project's files, recommendation and video unchanged. All 24 runs pass; a manual review found every recommendation, licence and refusal stated correctly, and one imprecise number in a side remark of a follow-up (`eval/results/agent_review.md`; errors in follow-up answers in earlier runs were fixed by listing the saved picks' licences, comparisons and extremes, such as the calmest pick, for the model to copy). The recommendation tool states each pick's difference from the target (direction, size, larger gap) and its overall rank, so replies do not work these out themselves. Replies name no tools, tool-result fields or file paths (checked for every run since this check was added; earlier runs of other models listed the video's path in their export replies); the page shows the video and credits file as buttons.
- Docker Engine 29.10 and Compose v5.8 run containers.

Model results (DEAM, 1,744 clips; test set = 320 clips from about 20% of artist groups, used only for evaluation (these scores, error analysis and the offline recommendation test), never for a choice; an earlier, simpler version of the model had been scored once on the same split; scale [-1, 1]):

| Target | Features | Selected model | Test MAE | Test R² | Pearson r | Mean-baseline MAE |
|---|---|---|---|---|---|---|
| Valence | eGeMAPS + MERT | Ridge | 0.162 | 0.528 | 0.727 | 0.249 |
| Arousal | eGeMAPS + MERT | SVR | 0.155 | 0.622 | 0.789 | 0.280 |

With eGeMAPS alone the best models reach test MAE 0.173 (valence) and 0.180 (arousal). Choosing music by predicted emotion works on DEAM: for 22 mood targets, the five test clips with the closest predicted emotion are on average 0.456 from the target in rated emotion, against 0.803 for random choice and 0.186 for choosing by the ratings themselves; the model beats random choice for all 22 targets. The model entangles valence with energy (`eval/publisher_tag_check.py`, weak labels from incompetech's own feel tags, all pieces by Kevin MacLeod): predicted valence agrees with the publisher on the catalog's 28 tagged tracks (AUC 0.82) but is reversed on 30 extra pieces chosen because their mood and energy go against the usual pairing, calm but bright or dark and intense (AUC 0.21). Of all 26 calm-and-bright pieces in the check (10 tagged catalog tracks and 16 of the extra pieces), 24 are predicted negative, and none of the 30 extra pieces reached its intended region. Out-of-fold predicted valence follows rated arousal more closely than DEAM's ratings do (r 0.755 against 0.609 on the development set), and calm-positive clips are 13% of DEAM. So the catalog stays at 37 tracks; deeper MERT layers or quadrant-balanced sample weights did not meet the adoption criteria set before the run. Near calm-positive targets the app recommends the closest tracks available. The recommendation tool marks, by one fixed rule, the picks whose publisher tags contradict their prediction (for example tagged Action or Intense but predicted calm; 8 of the 28 tagged tracks, all in the middle of the map), and the agent points these out and suggests listening first. The ranking follows the model's predictions (`eval/swap_test.py`): for every mood word as the target and both commercial and non-commercial use, exchanging two tracks' predicted values exchanges their places and leaves the others in place (132/132), and shuffling all predicted values across tracks moves every track to the place its new values earn (880/880).

Image reading (`eval/image_emotion_eval.py`): on 108 photos from OASIS (Kurdi, Lozano & Banaji, 2017), a sample stratified by rated valence and arousal from which sensitive themes were left out (violence, weapons, injury, medical procedures, death, nudity, horror) and every image was looked at before the run, the target read from each image (no user words) agrees with the human ratings for valence (Spearman 0.65, 95% CI 0.55–0.75; mean absolute error 0.218 against 0.302 for a constant; 66 of the 70 clearly positive or negative images on the right side) and moderately for arousal (0.44, 0.28–0.58). The arousal readings are spread more widely than the ratings (SD 0.431 against 0.245) and sit higher on average, and their mean absolute error (0.318) is above a constant's (0.197), so the criteria set before the run are not all met. The reading is kept as it is for now, as a design choice; calibrating arousal and checking the reading against judgements made for soundtracks are the next steps. The user can also move the target on the emotion map.

RAG evaluation (`eval/rag_eval.py`, 12 questions, 3 answer runs each): licence-aware retrieval and plain top-5 retrieval both reach a Recall@5 of 0.95 (mean per question; nine of the ten questions have all their evidence groups found; a group counts as found when any of its passages is retrieved, so it does not guarantee every point of the answer: the question on credit wording has full recall, yet the passage that says to note changes was not among the five), but on the eight questions that name a licence plain retrieval fills 3 of the 40 passages (7.5%) with another licence's near-identical text, while licence-aware retrieval returns none. Answers (`deepseek-flash`) score 1.92/2 for correctness with no unacceptable errors (33 of 36 full marks; the three others omit that changes must be noted when crediting), 151 of 154 citations support their sentence (the three others attach the true statement that CC0 needs no credit to the deed's passage on endorsement), and all out-of-scope runs say the documents do not cover the question. Claude Sonnet 5.5 scored the same 1.92/2 on the same questions, with 157 of 159 citations supported under the same standard (`eval/results/rag_sonnet/`).

Full DEAM analysis with its charts: [`notebooks/VisualToSoundtrack_DEAM.ipynb`](notebooks/VisualToSoundtrack_DEAM.ipynb). Result tables: `docs/`. Evaluation results: `eval/results/`.

---

## Repository layout

```
notebooks/   data preparation, EDA and model development (Task 2a/2b)
ml/          shared feature extraction and catalog build scripts
catalog/     track sources and licenses (sources.json) and the built catalog with features (catalog.json); audio is not committed
rag/         Creative Commons pages, index builder and precomputed chunk embeddings
backend/     FastAPI app, agent, tests
frontend/    React app
scripts/     catalog audio download, attribution list, architecture diagram, release checks, screenshots
eval/        evaluation scripts and their results
docs/        result tables and context from published studies; the notebook and scripts write figures to docs/figures/
```

---

## Run with Docker

Requirements: Docker with Compose v2 (Docker Desktop on Windows or macOS, including Apple Silicon; Docker Engine on Linux). The images are public on Docker Hub for `linux/amd64` and `linux/arm64`:
[`hikarime/visual-to-soundtrack-backend`](https://hub.docker.com/r/hikarime/visual-to-soundtrack-backend) (686 MB compressed for `linux/amd64` as listed on Docker Hub; includes the catalog audio and FFmpeg) and
[`hikarime/visual-to-soundtrack-frontend`](https://hub.docker.com/r/hikarime/visual-to-soundtrack-frontend).

1. Get a Gemini API key from <https://aistudio.google.com/apikey> (free, needs a Google account). It is the only value to set.
2. Open a terminal in the folder with `docker-compose.yml` and `.env.example` (the extracted source archive, or just these two files), create `.env` and open it:

   ```powershell
   # Windows
   copy .env.example .env
   notepad .env
   ```

   ```bash
   # macOS or Linux (edit with any text editor)
   cp .env.example .env
   nano .env
   ```

3. Paste the key after `GEMINI_API_KEY=` and save the file.
4. Start everything with one command, then open <http://localhost:8080>:

   ```powershell
   docker compose up -d
   ```

If `.env` exists but the key is missing, the page shows these steps. If the key is refused, the error message names the key to correct. After changing `.env`, run `docker compose up -d` again and reload the page.

If port 8080 is already in use, or the address opens another program, change `127.0.0.1:8080:8080` to `127.0.0.1:8090:8080` in `docker-compose.yml`, run `docker compose up -d` again and open <http://localhost:8090>. Use the new port instead of 8080 in all addresses and commands below.

The images come from Docker Hub without a Docker account. If an earlier copy is already on the computer, `docker compose pull` fetches the current one first. The API documentation, with runnable examples of the prediction, question answering and agent endpoints, is at <http://localhost:8080/docs>. The port is bound to this computer only.

To check that it is ready: `docker compose ps` shows all four services up and `backend` and `frontend` as healthy (about a minute on first start), and <http://localhost:8080/api/health> reports `"mongo": true`, `"rag_chunks": 245` and the chat provider in use (`"Gemini API"` with only a Gemini key, `"DeepSeek API"` with a DeepSeek key). The same provider and model are named under the upload box on the Studio page.

**Models.** With only a Gemini key, image reading, licence answers and the agent use `gemini-3.5-flash-lite` through the Gemini API (24/24 agent-scenario runs on the free tier, 4 of them served by its fallback model, in a run before the latest prompt and tool changes), and the licence search uses Gemini embeddings. The release checks pass on the published images with only a free Gemini key (28/28, and 5/5 after the containers are recreated; `eval/results/release_check_gemini.txt`). The free tier limits requests per minute; the app then waits and retries, so a request can take noticeably longer. Recommended: also set `DEEPSEEK_API_KEY` (<https://platform.deepseek.com/api_keys>, billed per token; a few cents cover many requests) to use `deepseek-flash`, the default model chosen in the evaluation. All of these are hosted LLM APIs; no language model runs locally.

On first start the backend loads the precomputed licence-document vectors into Qdrant (no embedding calls), so it is ready in about a minute. Projects, uploaded images and videos persist in Docker volumes; `docker compose down` keeps them, `docker compose down -v` deletes them. The upload box shows which provider and model images are sent to (`/api/health`).

To check a deployment, `python scripts/release_check.py --base http://localhost:8080` runs the release checks through the public API (health, the three documented endpoints, predictions against the trained model, licence filtering for commercial use, video export and download). Run it with the Python of the development environment below (`.\.venv\Scripts\python.exe` on Windows). The run on the published images in a fresh folder, with the image digests, is in `eval/results/release_check.txt` (28/28 checks, and 5/5 after the containers were recreated). `scripts/capture_screenshots.py` captures screenshots of one request in the running app.

To build the images from source: `python scripts/fetch_catalog_audio.py` (downloads the catalog audio and verifies its checksums), then `docker build -f backend/Dockerfile -t hikarime/visual-to-soundtrack-backend .` and `docker build -t hikarime/visual-to-soundtrack-frontend frontend`, fetch the two database images with `docker compose pull mongo qdrant`, and start everything with `docker compose up -d --pull never` so that the local images are used.

---

## Getting started (development)

Requirements: Python 3.13, Node 24, FFmpeg, Docker Desktop.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r ml\requirements.txt -r backend\requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }   # then set GEMINI_API_KEY
docker compose -f docker-compose.dev.yml up -d   # MongoDB and Qdrant for development
.\.venv\Scripts\python.exe ml\build_catalog.py    # downloads the catalog audio (not stored in Git)
```

Only for the MERT features (re-running the data mining work or adding catalog tracks), install PyTorch and
`transformers`; choose the CUDA build on an NVIDIA GPU, otherwise the CPU build:

```powershell
.\.venv\Scripts\python.exe -m pip install torch==2.11.0 --index-url https://download.pytorch.org/whl/cu128   # NVIDIA GPU
.\.venv\Scripts\python.exe -m pip install torch==2.11.0 --index-url https://download.pytorch.org/whl/cpu     # or CPU only
.\.venv\Scripts\python.exe -m pip install -r ml\requirements-mert.txt
```

Reproduce the data mining work (needs the DEAM audio, annotations and metadata from the official site, extracted under `data/raw/deam/`, and the packages in `ml/requirements-mert.txt` for the MERT features). `ml/run_notebook.py` executes the notebook and, after the model is saved (B.7), starts a temporary backend for the API example (B.8), so the example always uses the new model:

```powershell
.\.venv\Scripts\python.exe ml\extract_deam_features.py data\raw\deam data\processed\deam_egemaps.csv
.\.venv\Scripts\python.exe ml\extract_mert_features.py deam data\raw\deam data\processed\mert_deam
.\.venv\Scripts\python.exe ml\run_notebook.py
```

Run the backend locally (databases in Docker, API on the host):

```powershell
cd backend; ..\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

Run the frontend (Vite proxies `/api` to port 8000):

```powershell
npm --prefix frontend install
npm --prefix frontend run dev
```

Then open <http://localhost:5173> for the app, or <http://localhost:8000/docs> for the API. From the repository root, rebuild the RAG index with `.\.venv\Scripts\python.exe rag\build_index.py` (needs `GEMINI_API_KEY`; the precomputed index is already in the repository). Run the tests with `..\.venv\Scripts\python.exe -m pytest` inside `backend/`. With the backend running, `.\.venv\Scripts\python.exe eval\agent_scenarios.py` runs the eight agent scenarios three times against the live API (add `--out <file>` to keep the reviewed `eval/results/agent_scenarios.json`); `.\.venv\Scripts\python.exe eval\rag_eval.py` runs the RAG evaluation (`--report` prints the summary of the reviewed answers; a new run replaces them). `.\.venv\Scripts\python.exe eval\model_screen.py <model> ...` runs the scenarios for other chat models through OpenRouter (`--repeat 3 --name model_compare` for three rounds).


### Configuration

| Variable | Default | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | — | Required. Gemini API key, used for RAG embeddings (the free tier is enough) and for chat when no DeepSeek or OpenRouter key is set |
| `DEEPSEEK_API_KEY` | — | Recommended. Chat, vision and tool calls go to the native DeepSeek API, billed per token (<https://platform.deepseek.com/api_keys>) |
| `DEEPSEEK_MODEL` | `deepseek-flash` | DeepSeek model; `deepseek-flash` reads images, calls tools and returns JSON |
| `DEEPSEEK_FALLBACK_MODELS` | `gemini-3.5-flash-lite` | Tried when DeepSeek keeps failing (HTTP 429/5xx) after retries; `gemini-*` names run on the Gemini API with `GEMINI_API_KEY` |
| `OPENROUTER_API_KEY` | — | Optional. Chat through OpenRouter, billed per token (<https://openrouter.ai/keys>) |
| `OPENROUTER_MODEL` | `anthropic/claude-sonnet-5.5` | Chat, vision and tool-calling model on OpenRouter |
| `OPENROUTER_FALLBACK_MODELS` | `google/gemini-4-hydrogen,anthropic/claude-haiku-5.5` | Tried in order when a model keeps failing (HTTP 429/5xx) after retries |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite` | Chat model on the native Gemini API (no DeepSeek or OpenRouter key); Flash-Lite has the largest free-tier quota |
| `GEMINI_FALLBACK_MODELS` | `gemini-3.1-flash-lite,gemini-3.5-flash` | Fallbacks on the native Gemini API |
| `GEMINI_EMBEDDING_MODEL` | `gemini-embedding-001` | RAG embeddings |
| `LLM_PROVIDER` | `auto` | `auto` uses DeepSeek when `DEEPSEEK_API_KEY` is set, else OpenRouter when `OPENROUTER_API_KEY` is set, else the Gemini API; `deepseek`, `openrouter` or `gemini` forces one |

---

## Data and licensing

- **DEAM** (training): <https://cvml.unige.ch/databases/DEAM/>. Released under CC BY-NC for non-commercial research. The original dataset is not bundled with this repository or the Docker images; download it from the official site. If the site does not open from your network, the same audio and annotations are on [Kaggle](https://www.kaggle.com/datasets/imsparsh/deam-mediaeval-dataset-emotional-analysis-in-music) and the metadata is in the [Internet Archive](https://web.archive.org/web/20250730180825/https://cvml.unige.ch/databases/DEAM/metadata.zip). For the feature scripts and the notebook, place the extracted files in `data/raw/deam/audio/MEMD_audio/`, `data/raw/deam/annotations/annotations/` and `data/raw/deam/metadata/metadata/`.
- **OASIS** (evaluation of the image reading only): <https://www.benedekkurdi.com/#oasis>; the images may be used free of charge for research. They are not included in this repository or the images.
- **Catalog music**: CC BY 4.0 tracks by Kevin MacLeod (incompetech.com) and Scott Buckley, plus a few CC BY-NC 4.0 tracks used to demonstrate license filtering. Per-track credits are listed in [`ATTRIBUTION.md`](ATTRIBUTION.md).
- **Sample images** on the Studio page: two public-domain paintings (Edvard Munch, *Melancholy*; Pierre-Auguste Renoir, *Bal du moulin de la Galette*) (the Munch reproduction is the Nasjonalmuseet's own photograph, CC BY 4.0) and a CC0 photograph, from Wikimedia Commons; credits in [`ATTRIBUTION.md`](ATTRIBUTION.md).
- **Fonts**: Instrument Serif and Instrument Sans (SIL Open Font License 1.1), self-hosted through Fontsource.
- **Creative Commons documents** (RAG): the legal code and the deeds are dedicated to the public domain (CC0), and other creativecommons.org content is licensed under CC BY 4.0 unless marked otherwise.
- License checks in this app are an aid only, **not legal advice**.

---

## Academic notice

© 2026 Hikarime. All rights reserved in my original work.

This repository is my individual coursework for SWE402 Data Mining. Viewing is permitted, and assessors may download and run the project for assessment. Except as permitted by law or GitHub's Terms of Service, no permission is granted to copy, reuse or redistribute my work. Do not submit it as your own.

Third-party material remains subject to its respective licences.
