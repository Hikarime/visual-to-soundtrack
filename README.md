# Visual-to-Soundtrack

*Emotion-aware soundtrack recommendation for visuals*

Upload an image, describe the mood and say where the video will be used. Visual-to-Soundtrack finds background music whose **predicted emotion** matches the image, checks that each track's Creative Commons licence allows that use, explains its choice with cited licence text, and exports the image and the chosen track as an MP4 with a credits file.

Individual coursework for **SWE402 Data Mining**.

![Emotion map with the target read from an image and the five closest tracks](docs/figures/screenshots/04_map_and_matches.png)

## Quick start

You need Docker with Compose v2 (Docker Desktop on Windows or macOS, including Apple Silicon, or Docker Engine on Linux) and a free Gemini API key.

1. Download this repository and open a terminal in its folder. To run the application, `docker-compose.yml` and `.env.example` are enough.
2. Get a key from <https://aistudio.google.com/apikey>. It is free and needs a Google account.
3. Create `.env` and open it:

   ```powershell
   # Windows
   copy .env.example .env
   notepad .env
   ```

   ```bash
   # macOS or Linux
   cp .env.example .env
   nano .env
   ```

4. Paste the key after `GEMINI_API_KEY=` and save the file. Nothing else has to be set.
5. Start everything, then open <http://localhost:8080>:

   ```powershell
   docker compose up -d
   ```

On the first start, Docker downloads the images (about 690 MB for the backend). The application is ready about a minute later.

| Address | Content |
|---|---|
| <http://localhost:8080> | The application |
| <http://localhost:8080/docs> | API documentation with examples that can be run |
| <http://localhost:8080/api/health> | Status: ready when it shows `"mongo": true` and `"rag_chunks": 245` |

If something does not work:

- **Is it running?** `docker compose ps` shows four services; `backend` and `frontend` are marked healthy.
- **Port 8080 is in use:** change `127.0.0.1:8080:8080` to `127.0.0.1:8090:8080` in `docker-compose.yml`, run `docker compose up -d` again and open <http://localhost:8090>.
- **Key missing or refused:** the page says which key to correct. After changing `.env`, run `docker compose up -d` again and reload the page.
- **Slow answers:** the free Gemini tier limits requests per minute; the application waits and tries again.
- **Older images on the computer:** run `docker compose pull`, then `docker compose up -d` again.

`docker compose down` stops the application and keeps projects and videos; `docker compose down -v` deletes them too.

## Architecture

![System architecture](docs/figures/architecture.png)

| Container | Role |
|---|---|
| `frontend` | React page served by nginx, which passes `/api` and `/docs` on to the backend |
| `backend` | FastAPI: prediction model, licence answers (RAG), LangGraph agent, video rendering with FFmpeg |
| `mongo` | MongoDB: projects, agent runs, predictions, licence answers |
| `qdrant` | Vector index of the licence documents |

The chat model is a hosted API (Gemini, DeepSeek or OpenRouter); no language model runs locally. The images are public on Docker Hub for `amd64` and `arm64`: [`hikarime/visual-to-soundtrack-backend`](https://hub.docker.com/r/hikarime/visual-to-soundtrack-backend) and [`hikarime/visual-to-soundtrack-frontend`](https://hub.docker.com/r/hikarime/visual-to-soundtrack-frontend).

Built with Python 3.13, FastAPI, scikit-learn, openSMILE, MERT, LangGraph, Qdrant, MongoDB, FFmpeg, React, Vite and TypeScript.

## How it works

1. **Emotion model.** Trained on DEAM: 1,744 clips of 45 seconds with human ratings of *valence* (negative to positive) and *arousal* (calm to energetic). Each clip is described by 88 openSMILE eGeMAPS features and 768 features from the music model MERT. Ridge, Random Forest and SVR were tuned and compared with cross-validation grouped by artist; Ridge was chosen for valence and SVR for arousal.
2. **Target emotion.** The chat model describes the image with weighted mood words from a fixed list of 22. Each word has a position on the valence–arousal map, and the weighted average is the target. A mood the user states takes priority over the image, and the target can be moved on the map.
3. **Recommendation.** Tracks whose licence does not allow the intended use are left out. The model predicts the emotion of the others, and the five closest to the target are recommended. The catalog has 37 tracks (34 CC BY, 3 CC BY-NC).
4. **Licence answers.** 14 official Creative Commons pages are stored as 245 passages in Qdrant. Answers cite the passages they rely on and say so when the documents do not cover a question.
5. **Agent.** A LangGraph agent plans each request with four tools: `recommend_music` (calls the prediction API), `search_license_knowledge` (retrieval), `save_project` (MongoDB) and `create_video` (FFmpeg).

The page has a Studio for the steps above, a License assistant for licence questions, and Saved projects.

## Results

The emotion models were trained on 1,424 DEAM clips and tested on 320 clips from held-out artists, on the scale [-1, 1]; for the application they were then retrained on all 1,744 clips. The agent and the licence answers were tested with `deepseek-flash`.

| Part | Test | Result |
|---|---|---|
| Valence model (Ridge) | 320 test clips | R² 0.528, MAE 0.162 (predicting the mean: 0.249) |
| Arousal model (SVR) | 320 test clips | R² 0.622, MAE 0.155 (predicting the mean: 0.280) |
| Recommendation | For 22 mood targets, the five test clips closest by predicted emotion | Mean distance of their human ratings from the target 0.456 (random choice: 0.803) |
| Licence search | 10 questions | Recall@5 0.95, no passage from a wrong licence |
| Licence answers | 12 questions, 3 runs each | Correctness 1.92 of 2; 151 of 154 citations support their sentence |
| Agent | 8 scenarios, 3 runs each | 24 of 24 runs passed |
| Image reading | 108 OASIS photos against human ratings | Spearman 0.65 for valence, 0.44 for arousal |
| Published images | Release check, with a DeepSeek key and with only a free Gemini key | 28 of 28 checks passed with each |

Known limits: the model links valence to energy, so calm but cheerful music is mostly predicted as negative. For such targets the application offers the closest tracks it has, and the agent points out picks whose publisher tags contradict the prediction. Arousal read from an image agrees only moderately with human ratings, and its error is larger than that of a constant guess, so the target can be corrected on the map.

More detail:

- [`notebooks/VisualToSoundtrack_DEAM.ipynb`](notebooks/VisualToSoundtrack_DEAM.ipynb): data analysis, model development and test results
- [`docs/related_results.md`](docs/related_results.md): comparison with published results on DEAM
- [`docs/practical_value.md`](docs/practical_value.md): the need behind the project, shown with published studies
- [`eval/results/agent_review.md`](eval/results/agent_review.md): agent scenarios and the choice of the chat model
- [`eval/results/worked_example.md`](eval/results/worked_example.md): one request followed step by step
- [`eval/results/release_check.txt`](eval/results/release_check.txt) and [`release_check_gemini.txt`](eval/results/release_check_gemini.txt): checks on the published images

## API

| Endpoint | Purpose |
|---|---|
| `POST /api/predict` | Valence and arousal for catalog tracks or for one set of audio features |
| `POST /api/qa` | Answer to a licence question, with its sources |
| `POST /api/agent` | Request to the agent: its reply, tool calls, and any recommendations or video links |
| `POST /api/projects` | Upload an image and read its mood |
| `GET /api/projects` | Saved projects; `/api/projects/{id}` returns one of them |
| `PUT /api/projects/{id}/target` | Move the target emotion; `DELETE` restores the original one |
| `GET /api/tracks` | Catalog with licences |
| `GET /api/health` | Status and the chat model in use |

## Repository layout

```
notebooks/   data preparation, exploratory analysis and model development
ml/          feature extraction for DEAM and the catalog, catalog build, notebook runner
catalog/     track sources, licences and features (the audio is downloaded by a script)
rag/         Creative Commons pages, index builder and stored embeddings
backend/     FastAPI application, agent and tests
frontend/    React application
eval/        evaluation scripts and their results
scripts/     audio download, credits list, architecture diagram, release check, screenshots
docs/        figures, result tables and notes on published studies
```

## Development

Requirements: Python 3.13, Node 24, FFmpeg and Docker. Run the commands from the repository root; they are written for Windows PowerShell.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r ml\requirements.txt -r backend\requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }   # then set GEMINI_API_KEY
docker compose -f docker-compose.dev.yml up -d               # MongoDB and Qdrant
.\.venv\Scripts\python.exe ml\build_catalog.py               # downloads the catalog audio
```

Start the backend (<http://localhost:8000/docs>) and, in a second terminal, the frontend (<http://localhost:5173>):

```powershell
cd backend; ..\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

```powershell
npm.cmd --prefix frontend install
npm.cmd --prefix frontend run dev
```

Run the tests, or check a running deployment through its public API:

```powershell
cd backend; ..\.venv\Scripts\python.exe -m pytest
```

```powershell
.\.venv\Scripts\python.exe scripts\release_check.py --base http://localhost:8080
```

### Reproduce the data mining work

Download DEAM (see [Data and licensing](#data-and-licensing)), then extract the features and run the notebook. MERT needs PyTorch; without an NVIDIA GPU, replace `cu128` with `cpu`, which is much slower.

```powershell
.\.venv\Scripts\python.exe -m pip install torch==2.11.0 --index-url https://download.pytorch.org/whl/cu128
.\.venv\Scripts\python.exe -m pip install -r ml\requirements-mert.txt
.\.venv\Scripts\python.exe ml\extract_deam_features.py data\raw\deam data\processed\deam_egemaps.csv
.\.venv\Scripts\python.exe ml\extract_mert_features.py deam data\raw\deam data\processed\mert_deam
.\.venv\Scripts\python.exe ml\run_notebook.py
```

### Repeat the evaluation

Each script in `eval/` explains its use at the top of the file. A new run replaces the stored results in `eval/results/`. For example:

```powershell
.\.venv\Scripts\python.exe eval\agent_scenarios.py      # eight agent scenarios, three runs each
.\.venv\Scripts\python.exe eval\rag_eval.py             # licence search and answers
.\.venv\Scripts\python.exe eval\swap_test.py            # the ranking follows the predictions
```

### Build the images from source

```powershell
python scripts/fetch_catalog_audio.py
docker build -f backend/Dockerfile -t hikarime/visual-to-soundtrack-backend .
docker build -t hikarime/visual-to-soundtrack-frontend frontend
docker compose pull mongo qdrant
docker compose up -d --pull never
```

## Configuration

Keys and models are set in `.env`; [`.env.example`](.env.example) explains them.

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Required. Licence search, and every other model request when no other key is set |
| `DEEPSEEK_API_KEY` | Optional, paid. Image reading, licence answers and the agent then use `deepseek-flash`, the model chosen in the evaluation |
| `OPENROUTER_API_KEY` | Optional, paid. Another way to choose a chat model |
| `LLM_PROVIDER` | `auto` (default) uses DeepSeek, OpenRouter or Gemini, in this order, depending on the keys that are set; `deepseek`, `openrouter` or `gemini` forces one |
| `..._MODEL`, `..._FALLBACK_MODELS` | Models per provider, and the ones tried when a model keeps failing; the defaults need no change |

The upload box on the Studio page names the provider and model in use.

## Data and licensing

- **DEAM** (training): <https://cvml.unige.ch/databases/DEAM/>, CC BY-NC, for non-commercial research. It is not included in this repository or the images. If the site does not open, the audio and annotations are also on [Kaggle](https://www.kaggle.com/datasets/imsparsh/deam-mediaeval-dataset-emotional-analysis-in-music) and the metadata in the [Internet Archive](https://web.archive.org/web/20250730180825/https://cvml.unige.ch/databases/DEAM/metadata.zip). Place the extracted files in `data/raw/deam/audio/MEMD_audio/`, `data/raw/deam/annotations/annotations/` and `data/raw/deam/metadata/metadata/`.
- **OASIS** (test of the image reading): <https://www.benedekkurdi.com/#oasis>, free of charge for research and not included here.
- **Music:** CC BY 4.0 tracks by Kevin MacLeod (incompetech.com) and Scott Buckley, and three CC BY-NC 4.0 tracks by Chad Crouch. [`ATTRIBUTION.md`](ATTRIBUTION.md) credits every track.
- **Sample images:** two public-domain paintings, Munch's *Melancholy* (photograph by the Nasjonalmuseet, CC BY 4.0) and Renoir's *Bal du moulin de la Galette*, and a CC0 photograph, all from Wikimedia Commons; credits in [`ATTRIBUTION.md`](ATTRIBUTION.md).
- **Fonts:** Instrument Serif and Instrument Sans, SIL Open Font License 1.1.
- **Licence documents:** the legal code and the deeds are dedicated to the public domain (CC0); other creativecommons.org content is CC BY 4.0 unless marked otherwise.

The licence checks in this application are an aid, **not legal advice**.

## Academic notice

© 2026 Hikarime. All rights reserved in my original work.

This repository is my individual coursework for SWE402 Data Mining. Viewing is permitted, and assessors may download and run the project for assessment. Except as permitted by law or GitHub's Terms of Service, no permission is granted to copy, reuse or redistribute my work. Do not submit it as your own.

Third-party material remains subject to its respective licences.
