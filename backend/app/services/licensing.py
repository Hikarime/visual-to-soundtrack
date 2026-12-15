"""The app's export rules: which track licenses may be used for which intended use.

These are the application's own conservative rules, not legal advice. Statements
about what a Creative Commons license itself allows come from the RAG documents.
"""

from __future__ import annotations

from typing import Literal

Use = Literal["personal", "noncommercial", "commercial"]
USES: tuple[str, ...] = ("personal", "noncommercial", "commercial")

EXPORTABLE: dict[str, set[str]] = {
    "CC0-1.0": {"personal", "noncommercial", "commercial"},
    "CC-BY-4.0": {"personal", "noncommercial", "commercial"},
    "CC-BY-NC-4.0": {"personal", "noncommercial"},  # personal use counts as non-commercial
}

APP_RULES = (
    "Visual-to-Soundtrack export rules (the app's own conservative policy, not legal advice):\n"
    "- CC BY 4.0 tracks can be exported for any use; the license requires attribution.\n"
    "- CC BY-NC 4.0 tracks can be exported only for personal or non-commercial use, with attribution. "
    "Personal use is treated as non-commercial.\n"
    "- CC0 1.0 tracks can be exported for any use; the license requires no attribution, "
    "but the app still credits the source.\n"
    "- Tracks under any other license are not exported; the app only explains why.\n"
    "- Syncing music to a still image in a video is treated as creating an adaptation."
)


def check(license_code: str, use: str) -> dict:
    """Return whether a track with this license may be exported for the given use, and why."""
    allowed_uses = EXPORTABLE.get(license_code)
    if allowed_uses is None:
        return {"allowed": False, "reason": f"{license_code} is not a license this app exports"}
    if use in allowed_uses:
        reason = "attribution required" if license_code != "CC0-1.0" else "no attribution required (the app still credits the source)"
        return {"allowed": True, "reason": reason}
    return {"allowed": False, "reason": f"{license_code} does not allow {use} use"}
