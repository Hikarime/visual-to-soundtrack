"""Mood vocabulary: each word has a fixed valence/arousal anchor in [-1, 1].

The anchors place each word in the quadrant and region it occupies in Russell's circumplex
model of affect (1980): valence on the x-axis, arousal on the y-axis. They are a documented
heuristic, not measured values. Both the image analysis and the user's own words are mapped
through this one table, so images, text and the emotion plane share a single coordinate system.
"""

from __future__ import annotations

MOODS: dict[str, tuple[float, float]] = {
    # positive valence, high arousal
    "joyful": (0.80, 0.50),
    "excited": (0.60, 0.80),
    "energetic": (0.50, 0.75),
    "triumphant": (0.65, 0.70),
    "playful": (0.60, 0.40),
    # positive valence, low arousal
    "hopeful": (0.55, 0.10),
    "warm": (0.55, -0.15),
    "peaceful": (0.50, -0.55),
    "relaxed": (0.45, -0.50),
    "calm": (0.35, -0.60),
    "dreamy": (0.25, -0.40),
    # negative valence, low arousal
    "nostalgic": (0.00, -0.35),
    "melancholic": (-0.55, -0.40),
    "lonely": (-0.60, -0.50),
    "sad": (-0.70, -0.45),
    "somber": (-0.60, -0.30),
    # negative valence, high arousal
    "mysterious": (-0.20, 0.10),
    "dark": (-0.55, 0.20),
    "tense": (-0.45, 0.60),
    "fearful": (-0.65, 0.55),
    "angry": (-0.70, 0.75),
    "epic": (0.30, 0.80),
}


def target(moods: list[dict]) -> dict | None:
    """Weighted average of the anchors for [{'word': ..., 'weight': ...}]; None when no known word."""
    pts = [(MOODS[m["word"]], max(float(m.get("weight", 1.0)), 0.0)) for m in moods if m.get("word") in MOODS]
    total = sum(w for _, w in pts)
    if total <= 0:
        return None
    v = sum(p[0] * w for p, w in pts) / total
    a = sum(p[1] * w for p, w in pts) / total
    return {"valence": round(v, 3), "arousal": round(a, 3)}
