"""Publisher-tag check: why the catalog has no calm-positive tracks, and would a valence variant help?

The catalog's predicted emotions have no calm-positive track and only one tense (negative, energetic) one. This
script looks into it with weak labels: incompetech publishes "feel" tags for every piece. Pieces tagged Bright or
Uplifting (and not Dark, Somber, Eerie or Unnerving) count as positive valence, the reverse as negative. The check
set is the 28 tagged catalog tracks plus 30 extra pieces chosen by their tags for those two regions, calm but
bright, or dark and intense (eval/publisher_tag_tracks.json, downloaded on demand). All 58 are by Kevin MacLeod,
19 of whose clips are in DEAM: the deployed model (trained on all of DEAM) saw those; the development-set
variants below did not (all 19 are in the test set).

It reports the deployed model's predicted emotion for each extra piece and its valence AUC against the tags,
for the catalog tracks and the extra pieces separately and pooled (the extra pieces deliberately pair calm with
positive and energy with negative, the opposite of DEAM's usual pairing); then it compares valence variants on
the development set (GroupKFold by artist, the test set is not used):
MERT layer 7 / mean of layers 5-9 / layers 5, 7 and 9 concatenated, each unweighted and with quadrant-balanced
sample weights. Criteria fixed before the run:
- primary metric: quadrant-macro CV MAE (mean of per-quadrant MAE; calm-positive clips are rare in DEAM),
  quadrants split at 0 as in the notebook (>= 0 counts as positive / energetic); each variant's alpha is the one
  with the best CV score, so the CV scores may be optimistic (the same folds choose alpha and measure it);
- adopt a variant only if it is at least 0.005 below the current model on that metric and its overall CV MAE is
  not more than 0.005 higher; the tag AUC is a secondary check and must not drop.

Needs the development environment with ml/requirements-mert.txt (MERT on GPU or CPU) and the DEAM data used by
the notebook. Writes eval/results/publisher_tag_check.json.

    .venv\\Scripts\\python.exe eval\\publisher_tag_check.py
"""

from __future__ import annotations

import hashlib
import json
import os
from collections import Counter
import subprocess
import sys
import urllib.request
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import numpy as np  # noqa: E402
from sklearn.feature_selection import VarianceThreshold  # noqa: E402
from sklearn.linear_model import Ridge  # noqa: E402
from sklearn.metrics import mean_absolute_error, roc_auc_score  # noqa: E402
from sklearn.model_selection import GroupKFold  # noqa: E402
from sklearn.pipeline import Pipeline  # noqa: E402
from sklearn.preprocessing import QuantileTransformer  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
AUDIO = ROOT / "data" / "raw" / "incompetech" / "tag_check"
CACHE = ROOT / "data" / "processed" / "mert_tag_check"
OUT = ROOT / "eval" / "results" / "publisher_tag_check.json"
sys.path.insert(0, str(ROOT / "ml"))
sys.path.insert(0, str(ROOT / "backend"))
from vts_features import (  # noqa: E402
    FEATURE_NAMES, MERT_FEATURE_NAMES, MERT_LAYER, SEGMENT_SECONDS, catalog_segment_start, extract_features,
)
from app.services import emotion_model  # noqa: E402
from extract_mert_features import REVISION as MERT_REVISION  # noqa: E402  (pinned MERT weights)

POS_V, NEG_V = {"Bright", "Uplifting"}, {"Dark", "Somber", "Eerie", "Unnerving"}
CALM = {"Calming", "Relaxed"}
LAYERS = ("L7", "mean5-9", "cat5,7,9")
_mert = None


def valence_label(tags: list[str]) -> int | None:
    t = set(tags)
    if t & POS_V and not t & NEG_V:
        return 1
    if t & NEG_V and not t & POS_V:
        return 0
    return None


def mert_layers(audio: Path, start: float) -> np.ndarray:
    """All 13 MERT layers for the excerpt, cached by the audio's SHA-256 and the excerpt start."""
    global _mert
    digest = hashlib.sha256(audio.read_bytes()).hexdigest()[:16]
    f = CACHE / f"{digest}_{start:.0f}_{SEGMENT_SECONDS:.0f}s_{MERT_REVISION[:8]}.npy"
    if not f.exists():
        if _mert is None:
            from extract_mert_features import Mert  # noqa: PLC0415
            _mert = Mert()
        CACHE.mkdir(parents=True, exist_ok=True)
        np.save(f, _mert.embed(audio, start, SEGMENT_SECONDS))
    layers = np.load(f)
    assert layers.shape == (13, 768), f"unexpected MERT array {layers.shape} in {f}"
    return layers


def check_set() -> list[dict]:
    """Tagged catalog tracks (stored features) plus the extra pieces (downloaded and extracted here)."""
    items = []
    for t in json.loads((ROOT / "catalog" / "catalog.json").read_text(encoding="utf-8"))["tracks"]:
        if t.get("source_tags"):
            audio = ROOT / "catalog" / "audio" / t["audio_file"]
            items.append({"name": t["title"], "group": "catalog", "tags": t["source_tags"],
                          "egemaps": [t["features"][f] for f in FEATURE_NAMES],
                          "mert": mert_layers(audio, t["segment_start_s"])})
    AUDIO.mkdir(parents=True, exist_ok=True)
    for p in json.loads((ROOT / "eval" / "publisher_tag_tracks.json").read_text(encoding="utf-8"))["tracks"]:
        audio = AUDIO / Path(urllib.request.url2pathname(p["download_url"].rsplit("/", 1)[1])).name
        if not audio.exists():
            print("downloading", p["title"])
            req = urllib.request.Request(p["download_url"], headers={"User-Agent": "Mozilla/5.0 (tag check)"})
            tmp = audio.with_suffix(".part")
            with urllib.request.urlopen(req, timeout=300) as r:
                tmp.write_bytes(r.read())
            tmp.replace(audio)
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                    str(audio)], capture_output=True, text=True, check=True).stdout)
        start = catalog_segment_start(dur)
        eg = extract_features(audio, start, SEGMENT_SECONDS)
        items.append({"name": p["title"], "group": p["group"], "tags": p["feel"],
                      "egemaps": [float(eg[f]) for f in FEATURE_NAMES],
                      "mert": mert_layers(audio, start)})
    return items


def features(layers: str, egemaps: np.ndarray, mert: np.ndarray) -> np.ndarray:
    picked = {"L7": [mert[:, 7]], "mean5-9": [mert[:, 5:10].mean(axis=1)],
              "cat5,7,9": [mert[:, 5], mert[:, 7], mert[:, 9]]}[layers]
    return np.hstack([egemaps, *picked])


def development_set():
    """The notebook's own data preparation and artist-grouped split (Part A and B.1 cells), run as they are,
    up to the cell that makes the split; figures are not saved. The split is checked against the notebook's."""
    nb = json.loads((ROOT / "notebooks" / "VisualToSoundtrack_DEAM.ipynb").read_text(encoding="utf-8"))
    ns: dict = {"display": lambda *a, **k: None}
    code = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
    stops = [i for i, src in enumerate(code) if "dev_idx, test_idx" in src]
    assert len(stops) == 1, "cannot find the notebook's split cell"
    code = code[:stops[0] + 1]  # nothing after the split runs (no training, no saving)
    assert not any("joblib.dump" in src or "to_csv" in src for src in code), "a preparation cell writes files"
    cwd = Path.cwd()
    os.chdir(ROOT / "notebooks")
    import matplotlib.figure  # noqa: PLC0415
    import matplotlib.pyplot as plt  # noqa: PLC0415
    saves = (plt.savefig, matplotlib.figure.Figure.savefig)
    plt.savefig = matplotlib.figure.Figure.savefig = lambda *a, **k: None
    try:
        for src in code:
            exec(src, ns)  # noqa: S102 - the repository's own notebook
    finally:
        os.chdir(cwd)
        plt.savefig, matplotlib.figure.Figure.savefig = saves
        plt.close("all")
    df, dev, test = ns["df"], ns["dev"], ns["test"]
    assert (len(df), len(dev), len(test)) == (1744, 1424, 320), "the notebook's split has changed"
    assert not set(dev["artist_key"]) & set(test["artist_key"]), "development and test share artists"
    mert = np.stack([np.load(ns["MERT_DIR"] / f"{int(s)}.npy") for s in df["song_id"]])
    return dev, mert[df.index.get_indexer(dev.index)], ns["SEED"]


def main() -> None:
    items = check_set()
    labels = np.array([valence_label(i["tags"]) for i in items], dtype=object)
    labelled = np.array([v is not None for v in labels])
    y_tag = labels[labelled].astype(int)  # noqa: F841 - kept for the counts below
    calm_bright = np.array([bool(set(i["tags"]) & CALM and set(i["tags"]) & POS_V and not set(i["tags"]) & NEG_V)
                            for i in items])

    # deployed model: predictions for the extra pieces, and the tag AUC on the whole check set
    rows = [dict(zip(FEATURE_NAMES, i["egemaps"])) | dict(zip(MERT_FEATURE_NAMES, i["mert"][MERT_LAYER])) for i in items]
    deployed = emotion_model.predict(rows)
    pv = np.array([p["valence"] for p in deployed])
    in_catalog = np.array([i["group"] == "catalog" for i in items])

    def auc(scores, subset):
        sel = labelled & subset
        return float(roc_auc_score(labels[sel].astype(int), scores[sel]))
    extra = [{"title": i["name"], "group": i["group"], "valence": p["valence"], "arousal": p["arousal"]}
             for i, p in zip(items, deployed) if i["group"] != "catalog"]
    def region(e):
        return ("positive" if e["valence"] >= 0 else "negative") + "-" + ("energetic" if e["arousal"] >= 0 else "calm")
    target = {"calm": "positive-calm", "tense": "negative-energetic"}
    quadrant = {g: {"reached_target_region": sum(1 for e in extra if e["group"] == g and region(e) == target[g]),
                    "n": sum(1 for e in extra if e["group"] == g),
                    "regions": dict(sorted(Counter(region(e) for e in extra if e["group"] == g).items()))}
                for g in ("calm", "tense")}

    # valence variants on the development set
    dev, dev_mert, seed = development_set()
    y, ya = dev["valence"].to_numpy(), dev["arousal"].to_numpy()
    quad = (y >= 0).astype(int) * 2 + (ya >= 0).astype(int)  # as the notebook's quadrants

    def balanced(idx):  # weights from the training fold's own labels only
        counts = np.bincount(quad[idx], minlength=4)
        return (len(idx) / (4 * counts))[quad[idx]]
    groups, cv = dev["artist_key"].to_numpy(), GroupKFold(n_splits=5)
    eg_dev, eg_tag = dev[FEATURE_NAMES].to_numpy(), np.array([i["egemaps"] for i in items])
    mert_tag = np.stack([i["mert"] for i in items])

    def ridge(alpha):
        return Pipeline([("var", VarianceThreshold(1e-8)),
                         ("quantile", QuantileTransformer(output_distribution="normal", random_state=seed)),
                         ("model", Ridge(alpha=alpha))])

    variants = []
    for layers in LAYERS:
        Xd, Xt = features(layers, eg_dev, dev_mert), features(layers, eg_tag, mert_tag)
        for weighting in ("none", "quadrant-balanced"):
            weighted = weighting != "none"
            best = None
            for alpha in (100, 300, 1000, 3000, 10000):
                pred = np.zeros(len(y))
                for tr, te in cv.split(Xd, y, groups):
                    m = ridge(alpha).fit(Xd[tr], y[tr], model__sample_weight=balanced(tr) if weighted else None)
                    pred[te] = m.predict(Xd[te])
                pred = np.clip(pred, -1, 1)
                per_q = [mean_absolute_error(y[quad == q], pred[quad == q]) for q in range(4)]
                if best is None or np.mean(per_q) < best[0]:
                    best = (float(np.mean(per_q)), alpha, float(mean_absolute_error(y, pred)), per_q, pred)
            macro, alpha, mae, per_q, pred = best
            all_rows = np.arange(len(y))
            pt = np.clip(ridge(alpha).fit(Xd, y, model__sample_weight=balanced(all_rows) if weighted else None)
                         .predict(Xt), -1, 1)
            variants.append({"layers": layers, "weighting": weighting, "alpha": alpha, "cv_mae": round(mae, 4),
                             "quadrant_macro_mae": round(macro, 4), "_mae": mae, "_macro": macro,
                             "per_quadrant_mae": dict(zip(["negative-calm", "negative-energetic", "positive-calm",
                                                           "positive-energetic"], [round(x, 3) for x in per_q])),
                             "tag_valence_auc": {"pooled": auc(pt, np.ones(len(items), bool)),
                                                 "catalog": auc(pt, in_catalog), "extra": auc(pt, ~in_catalog)},
                             "calm_bright_predicted_positive": f"{int((pt[calm_bright] >= 0).sum())}/{int(calm_bright.sum())}",
                             "corr_out_of_fold_valence_vs_rated_arousal": round(float(np.corrcoef(pred, ya)[0, 1]), 3)})
            print({k: v for k, v in variants[-1].items() if not k.startswith("_")})
    current = variants[0]
    adopted = [v for v in variants[1:] if v["_macro"] <= current["_macro"] - 0.005
               and v["_mae"] <= current["_mae"] + 0.005
               and v["tag_valence_auc"]["pooled"] >= current["tag_valence_auc"]["pooled"]]
    for v in variants:
        del v["_mae"], v["_macro"]
        v["tag_valence_auc"] = {k: round(x, 3) for k, x in v["tag_valence_auc"].items()}
    result = {
        "check_set": {"tracks": len(items), "valence_labelled": int(labelled.sum()), "positive": int(y_tag.sum()),
                      "calm_and_bright": int(calm_bright.sum())},
        "deployed_model": {"tag_valence_auc": {"pooled": round(auc(pv, np.ones(len(items), bool)), 3),
                                               "catalog": round(auc(pv, in_catalog), 3),
                                               "extra": round(auc(pv, ~in_catalog), 3)},
                           "calm_bright_predicted_negative_valence":
                               f"{int((pv[calm_bright] < 0).sum())}/{int(calm_bright.sum())}",
                           "calm_bright_predicted_positive": f"{int((pv[calm_bright] >= 0).sum())}/{int(calm_bright.sum())}",
                           "extra_pieces_by_region": quadrant, "extra_pieces": extra},
        "dev_rated_corr_valence_arousal": round(float(np.corrcoef(y, ya)[0, 1]), 3),
        "variants": variants,
        "decision": "adopt " + adopted[0]["layers"] + " / " + adopted[0]["weighting"] if adopted
        else "keep the current model: no variant meets the criteria",
    }
    OUT.write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "variants"} | {"deployed_model": {
        k: v for k, v in result["deployed_model"].items() if k != "extra_pieces"}}, indent=1))


if __name__ == "__main__":
    main()
