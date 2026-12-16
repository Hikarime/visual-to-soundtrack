# Agent scenario review

Manual review of `agent_scenarios.json` (8 scenarios × 3 rounds = 24 runs), in addition to the automatic checks in
`eval/agent_scenarios.py`. Criteria from `PROJECT_PLAN.md` §4.6.

## Result

All 24 runs pass the automatic checks. The manual review found no wrong statement in the final run.

| Check | Result |
|---|---|
| Each recommended track is named with its own predicted valence and arousal (same line, ±0.01) | 30/30 tracks in scenarios 2 and 3 |
| Comparison with the target is stated correctly | 6/6 replies |
| Licence conditions cite passages from that licence's own documents | 6/6 replies (automatic check: every licence among the picks has a single-licence lookup with a citation from its own deed or legal code) |
| Every citation number in a reply matches a search result of the same run | 24/24 replies |
| Tracks whose publisher tags contradict the prediction are pointed out (Colossus, The House of Leaves: tagged Action/Intense, predicted calm) | 6/6 replies |
| BY-NC tracks excluded for commercial use, with the reason | 3/3 |
| Follow-up answers from the saved recommendation (track with the lowest predicted arousal, correct value) | 3/3 |
| Refused exports (BY-NC in a commercial project; image rights not confirmed): correct reason, no file written, project record unchanged | 6/6 |
| No image: asks for an upload, no tool call | 3/3 |

Median response time 16 s, maximum 140 s (free-tier rate limits make some requests wait for retries).

## Issues found during the review and fixed

| Issue | Fix | Evidence |
|---|---|---|
| A refusal reply contained "[1]" although no licence search ran in that request (1 of 24 runs) | Citation numbers without a matching search result in the same run are removed from the final reply (`agent._keep_supported_citations`); the scenario script checks this for every run | unit test `test_reply_keeps_only_citations_returned_by_searches`; 24/24 runs after the fix |
| Contradicting publisher tags were pointed out in only 1 of 6 recommendation replies | The prompt names the cases (for example tagged Action or Intense but predicted calm) and asks for one short clause suggesting to listen first | 6/6 replies after the change |
| The model failed after saving the recommendation (rate limit), so the reply was lost (1 run, earlier version) | The final reply is written from the tool results that already exist, without running any tool again (`agent._finish_reply`) | unit test `test_reply_is_finished_from_existing_results_after_an_action` |

## Remaining observations

- Wording is sometimes clumsy, for example "CC BY 4.0 tracks allow noncommercial use provided you give attribution":
  true, but CC BY also allows commercial use. Not counted as an error.
- Scenario 6 sometimes runs extra licence searches before answering; it never re-runs the recommendation.
