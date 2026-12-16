"""Checks of the scenario script's own pass/fail functions (run with: .venv\Scripts\python.exe -m pytest eval)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agent_scenarios import citations_match_licence_lines, reply_uses_real_predictions  # noqa: E402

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
