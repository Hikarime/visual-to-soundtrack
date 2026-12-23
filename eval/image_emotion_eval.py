"""How well does the image reading match human ratings? A check of the app's first step on OASIS.

    python eval/image_emotion_eval.py --oasis data/raw/oasis/extracted

OASIS (Kurdi, Lozano & Banaji, Behavior Research Methods 2017; images free for research use) gives 900 photos with
mean valence and arousal ratings on 7-point scales from 101-108 raters each. The script draws a stratified sample
(3 valence bins x 3 arousal bins, at most 12 images per bin and 2 per theme overall, fixed seed), leaves out themes
with nudity, gore, injury, medical procedures (including the "Doctor" theme's operating scenes), hate groups,
weapons and armed people, violence against people, death or casualties (plane crashes, funerals,
burial grounds), horror imagery, or historic
atrocity sites (the "Prison" theme shows Auschwitz-Birkenau). Every sampled image was looked at before the run. Each image goes to the app's own image
analysis (`app.services.image_analysis.analyze`, the configured chat model, no user words). The target it returns is compared with the ratings mapped to [-1, 1] by (x - 4) / 3.

Criteria fixed before the run: the reading is useful if Spearman's rho with the ratings is at least 0.5 for valence
and positive for arousal, and its mean absolute error beats a constant at the sample's mean rating.
Writes eval/results/image_emotion.json and docs/figures/image_emotion_oasis.png. The images are not redistributed.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

EXCLUDED_THEMES = {  # sensitive content, left out before sampling
    "Dead bodies", "KKK rally", "Tumor", "Severed finger", "Injury", "Car crash", "Car accident", "Neonazi",
    "Bloody knife", "Feces", "Shot", "Animal carcass", "Torture chamber", "Surgery", "Nude man", "Nude woman",
    "Nude couple", "BDSM", "Dummy", "Skinhead", "Dog attack", "Shooting", "War", "War 2",
    # added after the sampled images were looked at: weapons and armed people, operating scenes, atrocity site
    "Gun", "Weapon", "Knife", "Soldiers", "Police", "Doctor", "Prison",
    # and themes that imply death or casualties
    "Plane crash", "Funeral",
    # horror imagery; military explosions, burial grounds, and a historical photo of a starving child
    "Scary face", "Explosion", "Cemetery", "Graveyard", "Miserable pose",
}


def sample(ratings: pd.DataFrame, per_bin: int, per_theme: int, seed: int) -> pd.DataFrame:
    # one fixed random order over all 900 images, drawn before any exclusion; the bin edges are computed after the
    # exclusions, so excluding another theme can still change other picks: the final sample is reviewed in full
    d = ratings.iloc[np.random.default_rng(seed).permutation(len(ratings))].copy()
    d["base"] = d["Theme"].str.replace(r"\s*\d+\s*$", "", regex=True).str.strip()
    d = d[~d["base"].isin(EXCLUDED_THEMES)]
    d["v_bin"] = pd.qcut(d["Valence_mean"], 3, labels=["low", "mid", "high"])
    d["a_bin"] = pd.qcut(d["Arousal_mean"], 3, labels=["low", "mid", "high"])
    picked, per_base = [], {}
    for _, cell in d.groupby(["v_bin", "a_bin"], observed=True):  # the theme cap counts across all bins
        taken = []
        for row in cell.itertuples():
            if len(taken) < per_bin and per_base.get(row.base, 0) < per_theme:
                taken.append(row.Index)
                per_base[row.base] = per_base.get(row.base, 0) + 1
        picked.append(cell.loc[taken])
    return pd.concat(picked).sort_values("Theme")


def category_stats(ok: list[dict]) -> dict:
    """Spearman's rho per image category: where the reading agrees with the ratings and where it does not."""
    out = {}
    for cat in sorted({r["category"] for r in ok}):
        rows = [r for r in ok if r["category"] == cat]
        out[cat] = {"images": len(rows), **{f"{dim}_spearman": round(float(stats.spearmanr(
            [r["target"][dim] for r in rows], [r["human"][dim] for r in rows]).statistic), 3)
            for dim in ("valence", "arousal")}}
    return out


def bootstrap_rho(x, y, strata, rng, n=2000) -> tuple[float, float]:
    """95% interval for Spearman's rho, resampling image pairs within each sampling stratum (bin)."""
    groups = [np.flatnonzero(strata == s) for s in np.unique(strata)]
    rhos = []
    for _ in range(n):
        i = np.concatenate([rng.choice(g, size=len(g), replace=True) for g in groups])
        rhos.append(stats.spearmanr(x[i], y[i]).statistic)
    return float(np.percentile(rhos, 2.5)), float(np.percentile(rhos, 97.5))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--oasis", default=str(ROOT / "data" / "raw" / "oasis" / "extracted"))
    ap.add_argument("--per-bin", type=int, default=12)
    ap.add_argument("--per-theme", type=int, default=2)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--plot-only", action="store_true", help="redraw the figure from the saved results")
    args = ap.parse_args()
    out = ROOT / "eval" / "results" / "image_emotion.json"
    if args.plot_only:
        saved = json.loads(out.read_text(encoding="utf-8"))
        saved["summary"]["by_category"] = category_stats([r for r in saved["rows"] if r["target"]])
        out.write_text(json.dumps(saved, indent=2, ensure_ascii=False, default=str), encoding="utf-8", newline="\n")
        plot([r for r in saved["rows"] if r["target"]], saved["summary"], ROOT / "docs" / "figures" / "image_emotion_oasis.png")
        return

    from app.config import get_settings
    from app.services import image_analysis

    oasis = Path(args.oasis)
    picked = sample(pd.read_csv(oasis / "OASIS.csv"), args.per_bin, args.per_theme, args.seed)

    def read(row) -> dict:
        data = (oasis / "Images" / f"{row.Theme.strip()}.jpg").read_bytes()
        t0 = time.perf_counter()
        try:
            a = image_analysis.analyze(data, "image/jpeg", "")
            out = {"target": a["target"], "moods": a["image_moods"], "model": a.get("model"), "error": None}
        except Exception as e:  # recorded, not hidden
            out = {"target": None, "moods": [], "model": None, "error": str(e)[:200]}
        return {"id": getattr(row, "_1"), "theme": row.Theme.strip(), "category": row.Category,
                "bin": f"{row.v_bin}/{row.a_bin}",
                "human": {"valence": round((row.Valence_mean - 4) / 3, 4), "arousal": round((row.Arousal_mean - 4) / 3, 4)},
                "human_sd": {"valence": round(row.Valence_SD / 3, 4), "arousal": round(row.Arousal_SD / 3, 4)},
                "seconds": round(time.perf_counter() - t0, 2), **out}

    with ThreadPoolExecutor(args.workers) as pool:
        rows = list(pool.map(read, picked.itertuples()))

    ok = [r for r in rows if r["target"]]
    rng = np.random.default_rng(args.seed)
    summary = {"images": len(rows), "read": len(ok), "failed": [r["theme"] for r in rows if not r["target"]],
               "provider": get_settings().provider, "models": sorted({r["model"] for r in ok if r["model"]})}
    for dim in ("valence", "arousal"):
        h = np.array([r["human"][dim] for r in ok])
        p = np.array([r["target"][dim] for r in ok])
        rho = stats.spearmanr(p, h).statistic
        lo, hi = bootstrap_rho(p, h, np.array([r["bin"] for r in ok]), rng)
        summary[dim] = {
            "spearman": round(float(rho), 3), "spearman_95ci": [round(lo, 3), round(hi, 3)],
            "pearson": round(float(stats.pearsonr(p, h).statistic), 3),
            "mae": round(float(np.mean(np.abs(p - h))), 3),
            "mae_constant_mean": round(float(np.mean(np.abs(h - h.mean()))), 3),
            "mean_predicted": round(float(p.mean()), 3), "mean_human": round(float(h.mean()), 3),
            "sd_predicted": round(float(p.std()), 3), "sd_human": round(float(h.std()), 3),
        }
    hv = np.array([r["human"]["valence"] for r in ok]); pv = np.array([r["target"]["valence"] for r in ok])
    clear = np.abs(hv) >= 0.25  # images rated clearly positive or negative
    summary["valence_sign_agreement_clear"] = {"images": int(clear.sum()),
                                               "agree": int((np.sign(pv[clear]) == np.sign(hv[clear])).sum())}
    v, a = summary["valence"], summary["arousal"]
    summary["criteria_met"] = bool(v["spearman"] >= 0.5 and a["spearman"] > 0 and v["mae"] < v["mae_constant_mean"]
                                   and a["mae"] < a["mae_constant_mean"])
    summary["by_category"] = category_stats(ok)
    errors = sorted(ok, key=lambda r: -abs(r["target"]["valence"] - r["human"]["valence"]))[:8]
    summary["largest_valence_errors"] = [{"theme": r["theme"], "human": r["human"]["valence"],
                                          "predicted": r["target"]["valence"],
                                          "moods": [m["word"] for m in r["moods"]]} for r in errors]

    out.write_text(json.dumps({"summary": summary, "rows": rows}, indent=2, ensure_ascii=False, default=str),
                   encoding="utf-8", newline="\n")
    plot(ok, summary, ROOT / "docs" / "figures" / "image_emotion_oasis.png")
    print(json.dumps(summary, indent=2, ensure_ascii=False, default=str))


def plot(ok: list[dict], summary: dict, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    colors = {"Person": "#d1495b", "Animal": "#edae49", "Object": "#66a182", "Scene": "#2e86ab"}
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.8))
    for ax, dim in zip(axes, ("valence", "arousal")):
        for cat, color in colors.items():
            rows = [r for r in ok if r["category"] == cat]
            ax.scatter([r["human"][dim] for r in rows], [r["target"][dim] for r in rows], s=24, alpha=0.85,
                       color=color, edgecolor="white", linewidth=0.5, label=f"{cat} ({len(rows)})")
        ax.plot([-1, 1], [-1, 1], color="#9aa0ad", linewidth=1, linestyle="--")
        s = summary[dim]
        ax.set_title(f"{dim.capitalize()}: Spearman ρ = {s['spearman']:.2f}, MAE {s['mae']:.2f}", fontsize=11)
        ax.set_xlabel("OASIS human rating, mapped to [−1, 1]")
        ax.set_ylabel("target read from the image")
        ax.set_xlim(-1.05, 1.05); ax.set_ylim(-1.05, 1.05)
        ax.grid(alpha=0.25)
    axes[1].legend(loc="lower right", fontsize=8.5, frameon=True)
    fig.suptitle(f"Image reading vs human ratings on {len(ok)} OASIS images", fontsize=12)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160)


if __name__ == "__main__":
    main()
