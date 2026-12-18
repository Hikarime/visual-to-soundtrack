"""Swap test: the recommendation ranking follows the emotion model's predictions (PROJECT_PLAN.md §7, M6.5 ①).

The ranking code receives predictions through a function, as the agent's tool does (there, over HTTP from
/api/predict). Here that function returns the trained model's predictions, then the same predictions with
tracks' values exchanged. If the ranking is driven by the predictions, exchanging two tracks' values must
exchange their places and leave every other track where it was, and shuffling all values across tracks must
move each track to the place its new values earn. Runs for every mood word in the vocabulary as the target,
for non-commercial and commercial use, with personal preferences off (there are none yet).

    .venv\\Scripts\\python.exe eval\\swap_test.py

Writes eval/results/swap_test.json.
"""

from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app.services import catalog, emotion_model  # noqa: E402
from app.services.mood import MOODS  # noqa: E402
from app.services.recommend import recommend  # noqa: E402

OUT = ROOT / "eval" / "results" / "swap_test.json"
SEED = 7
PERMUTATIONS = 20

ids = list(catalog.tracks())
model = dict(zip(ids, ({"valence": p["valence"], "arousal": p["arousal"]}
                       for p in emotion_model.predict([catalog.get(t)["features"] for t in ids]))))


def distance(point: dict, target: tuple[float, float]) -> float:
    return round(math.dist((point["valence"], point["arousal"]), target), 4)  # as recommend() ranks


def ranking(target: tuple[float, float], use: str, preds: dict[str, dict]) -> list[str]:
    res = recommend(target[0], target[1], use, lambda tids: [preds[t] for t in tids], k=len(ids))
    return [r["track_id"] for r in res["recommendations"]]


def main() -> None:
    rng = random.Random(SEED)
    pair = {"runs": 0, "swapped_places": 0, "others_unchanged": 0, "top5_changed_when_first_and_last_swap": 0,
            "first_last_runs": 0}
    perm = {"runs": 0, "follows_new_values": 0, "with_ties": 0}
    for word, target in MOODS.items():
        for use in ("noncommercial", "commercial"):
            base = ranking(target, use, model)
            n = len(base)
            pairs = [(0, n - 1), (0, 1), tuple(sorted(rng.sample(range(n), 2)))]
            for i, j in pairs:
                a, b = base[i], base[j]
                swapped = {**model, a: model[b], b: model[a]}
                new = ranking(target, use, swapped)
                pair["runs"] += 1
                pair["swapped_places"] += new[i] == b and new[j] == a
                pair["others_unchanged"] += all(new[k] == base[k] for k in range(n) if k not in (i, j))
                if (i, j) == (0, n - 1):
                    pair["first_last_runs"] += 1
                    pair["top5_changed_when_first_and_last_swap"] += set(new[:5]) != set(base[:5])
            for _ in range(PERMUTATIONS):
                values = [model[t] for t in base]
                rng.shuffle(values)
                assigned = dict(zip(base, values))
                new = ranking(target, use, assigned)
                # Each place keeps the same predicted point, so the order depends on the values, not on the tracks.
                # Distances are ranked at 4 decimals; tracks tied there keep catalog order, so a tie may swap
                # which of two equally distant points comes first.
                got = [assigned[t] for t in new]
                want = [model[t] for t in base]
                dists = [distance(x, target) for x in want]
                tied = {k for k in range(n) if dists.count(dists[k]) > 1}
                perm["runs"] += 1
                perm["with_ties"] += bool(tied)
                perm["follows_new_values"] += ([distance(x, target) for x in got] == dists
                                               and all(got[k] == want[k] for k in range(n) if k not in tied))
    result = {"targets": len(MOODS), "uses": ["noncommercial", "commercial"], "seed": SEED,
              "pair_swaps": pair, "permutations": perm}
    OUT.write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(f"pair swaps: {pair['swapped_places']}/{pair['runs']} exchanged places, "
          f"{pair['others_unchanged']}/{pair['runs']} left every other track in place; "
          f"top 5 changed in {pair['top5_changed_when_first_and_last_swap']}/{pair['first_last_runs']} "
          "first-last swaps")
    print(f"permutations: {perm['follows_new_values']}/{perm['runs']} rankings follow the shuffled values "
          f"(in {perm['with_ties']} runs two tracks tie at 4 decimals; tied tracks keep catalog order)")


if __name__ == "__main__":
    main()
