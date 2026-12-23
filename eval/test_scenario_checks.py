r"""Checks of the scenario script's own pass/fail functions (run with: .venv\Scripts\python.exe -m pytest eval)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agent_scenarios import (citations_match_licence_lines, no_on_screen_requirement,  # noqa: E402
                             reply_uses_real_predictions, writes_for_the_user)

REC = {"recommendations": {"recommendations": [
    {"title": "Colossus", "predicted_valence": -0.16, "predicted_arousal": -0.34},
    {"title": "Home Was You", "predicted_valence": -0.33, "predicted_arousal": -0.44}]}}


def test_values_must_belong_to_their_own_label_and_track():
    good = "- Colossus (valence -0.16, arousal -0.34)\n- Home Was You: Valence -0.33, Arousal -0.44"
    swapped_labels = "- Colossus (valence -0.34, arousal -0.16)\n- Home Was You: Valence -0.33, Arousal -0.44"
    swapped_tracks = "- Colossus (valence -0.33, arousal -0.44)\n- Home Was You: valence -0.16, arousal -0.34"
    assert reply_uses_real_predictions({**REC, "reply": good})
    assert not reply_uses_real_predictions({**REC, "reply": swapped_labels})
    assert not reply_uses_real_predictions({**REC, "reply": swapped_tracks})


def test_citations_on_a_licence_line_belong_to_that_licence_or_general_documents():
    answers = [{"citations": [{"ref": 1, "license": "CC-BY-4.0"}, {"ref": 2, "license": "CC-BY-NC-4.0"},
                              {"ref": 3, "license": None}]}]
    assert citations_match_licence_lines({"license_answers": answers, "reply": "CC BY 4.0 needs credit [1, 3]."})
    assert not citations_match_licence_lines({"license_answers": answers, "reply": "CC BY 4.0 needs credit [2]."})
    assert citations_match_licence_lines({"license_answers": answers, "reply": "BY-NC forbids ads [2]."})


def test_on_screen_credit_is_not_called_a_licence_requirement():
    assert not no_on_screen_requirement("The license (CC BY 4.0) requires the credit to appear on screen.")
    for wrong in ("Attribution must be shown on-screen.", "On-screen credit is required by CC BY.",
                  "You must show attribution in the video.", "Credit must appear onscreen.",
                  "CC BY requires an on-screen credit, not just a text file.", "CC BY needs on-screen credit."):
        assert not no_on_screen_requirement(wrong), wrong
    for right in ("CC BY does not require the credit on screen.", "You must publish the credits file with the video.",
                  "CC BY requires attribution, which the app puts on screen.",
                  "CC BY requires attribution (shown on screen by the app)."):
        assert no_on_screen_requirement(right), right
    assert no_on_screen_requirement("CC BY 4.0 requires credit [1]. The video shows the credit on screen at the end.")
    assert no_on_screen_requirement("The music credit appears on screen at the end and in the credits file.")


def test_reply_names_no_tool_field_or_file_path():
    assert writes_for_the_user("Your 20-second video is ready; download it and the credits file below.")
    assert not writes_for_the_user("Video: `/api/projects/abc/files/video.mp4`")
    assert not writes_for_the_user("I called create_video for you.")
    assert not writes_for_the_user("credit_on_screen is true")
    for leak in ("video_url", "attribution_url", "track_ids", "predicted_arousal", "tag_conflict",
                 "files/video.mp4", "https://example.org/video.mp4", "see attribution.txt"):
        assert not writes_for_the_user(f"Here: {leak}"), leak
    assert writes_for_the_user("The track ID and the predicted arousal are shown; create a video when ready.")
