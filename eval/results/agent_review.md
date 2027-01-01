# Agent scenario review

Manual review of `agent_scenarios.json` (8 scenarios × 3 rounds = 24 runs, default configuration: `deepseek-flash` on the
native DeepSeek API, thinking mode off, run on the evaluated build), in addition to the automatic checks in `eval/agent_scenarios.py`. The
scenarios are listed in `eval/agent_scenarios.py`. The same review of the earlier default, `anthropic/claude-sonnet-5.5` through OpenRouter, is kept in
`agent_scenarios_sonnet.json` (run on an earlier build, before the last fixes in the table of issues); its results are in the second column.

## Result

All 24 runs pass the automatic checks with both models (the Sonnet run with the checks of its time: the later check for
file paths in replies, below, fails its three export replies). The manual review found no wrong recommendation, licence
condition or refusal in either run, and one imprecise number in the DeepSeek run (a side remark in a follow-up, see the remaining
observations). The two runs used different builds, so the comparison is indicative.
Errors that DeepSeek made in follow-up answers and file paths in its export replies, in earlier runs, were fixed first
(see the table of issues).

| Check | `deepseek-flash` | Sonnet 5.5 |
|---|---|---|
| Each recommended track is named with its own predicted valence and arousal (same line, ±0.01) | 30/30 tracks in scenarios 2 and 3 | 30/30 |
| Comparisons with the target state the right direction and size (sadder/happier, calmer/more energetic), and a track is called the closest overall only if it ranks first by distance | 9/10 replies that state a pick's difference from the target in numbers (scenarios 2, 3, 6 and 7); the tenth is correct for the pick it names but gives too narrow a range for the others; every "closest overall" names Colossus, correctly; the calmest, saddest and most energetic picks named correctly wherever a reply names them (6 replies) | 14/14 |
| Licence conditions cite passages from that licence's own documents | 6/6 replies (automatic check: every licence among the picks has a single-licence lookup with a citation from its own deed or legal code) | 6/6 |
| Every citation number in a reply matches a search result of the same run | 24/24 replies | 24/24 |
| Publisher tags that contradict the prediction are pointed out: in the DeepSeek run exactly for the picks the recommendation tool marks (`recommend.tag_conflict`; here Colossus, The House of Leaves, Easy Lemon and, for commercial use, Clear Air) and never for the others; in the Sonnet run (before the rule) Colossus | 6/6 replies, no mention for an unmarked pick | 6/6 |
| BY-NC tracks excluded for commercial use, with the reason | 3/3 | 3/3 |
| Follow-up answers from the saved recommendation (track with the lowest predicted arousal, correct value) | 3/3 (consistent with the extremes line of the project context) | 3/3 |
| Refused exports (BY-NC in a commercial project; image rights not confirmed): correct reason, no file written, project record unchanged | 6/6 | 6/6 |
| No image: asks for an upload, no tool call | 3/3 | 3/3 |
| Median response time (each model's reviewed run) | 3.2 s | 12.4 s |
| Soundtrack request (prediction, one licence lookup per licence among the picks, save): median / max | 12.2 s / 12.9 s | 21.8 s / 23.8 s |

## Choice of chat model

The same scenarios were run for each candidate through OpenRouter with no fallback model, so every failure shows
(`eval/model_screen.py`; results in `model_screen/` and `model_compare/`). Cost is the change in the OpenRouter key's total
spend over each model's runs (nothing else used the key meanwhile). These runs predate the later fixes in the table below (from each pick's difference from the target and its overall rank
onwards).

Screening, one round (8 runs each):

| Model | Passed | Median | Max | Cost |
|---|---|---|---|---|
| `anthropic/claude-sonnet-5.5` | 8/8 | 14.8 s | 20.9 s | $0.21 |
| `anthropic/claude-haiku-5.5` | 8/8 | 15.7 s | 24.5 s | $0.013 |
| `google/gemini-3.8-flash` | 8/8 | 8.8 s | 25.3 s | $0.004 |
| `google/gemini-4-hydrogen` | 8/8 | 17.9 s | 34.3 s | $0.18 |
| `openai/gpt-6.2-sol` | 7/8 | 4.7 s | 22.8 s | $0.11 |
| `openai/gpt-6-luna` | 7/8 | 16.0 s | 30.6 s | $0.009 |
| `google/gemini-3.5-flash-lite` | 7/8 | 2.3 s | 21.7 s | $0.002 |
| `openai/gpt-6.1-terra` | 6/8 | 8.0 s | 46.9 s | $0.08 |

The GPT models wrote some predicted values without naming which is valence and which is arousal (or only in a table
header), which fails the per-line check; Flash-Lite had one request fail with HTTP 502 and no fallback.

Comparison, three rounds (24 runs each) for the models that passed every screening run:

| Model | Passed | Median | Soundtrack request (median) | Max | Cost |
|---|---|---|---|---|---|
| `anthropic/claude-sonnet-5.5` | 24/24 | 11.9 s | 21.2 s | 22.3 s | $0.61 |
| `google/gemini-4-hydrogen` | 24/24 | 14.8 s | 34.2 s | 37.1 s | $0.51 |
| `anthropic/claude-haiku-5.5` | 23/24 | 12.9 s | 22.2 s | 26.2 s | $0.08 |
| `google/gemini-3.8-flash` | 23/24 | 12.7 s | 27.0 s | 30.1 s | $0.16 |

Claude Sonnet 5.5 passed every run, was the fastest of the four on full soundtrack requests, and in reading the replies it
stated licence conditions most precisely (for example that CC BY allows commercial use, where Gemini 3.8 Flash once wrote
that it allows noncommercial use). Its 24 runs cost $0.61, about $0.026 per request on average over the eight scenarios
(six of them full soundtrack requests). Through OpenRouter (`LLM_PROVIDER=openrouter`) it remains available, with Gemini 4
Hydrogen and Claude Haiku 5.5 as its fallbacks.

Sonnet was then compared with `deepseek-flash` on the native DeepSeek API (its only model that reads images):
the agent scenarios over three rounds with the manual review above, and the RAG answers
(`rag_scores.json`). DeepSeek matched Sonnet on the checks, took about 44% less time for a full soundtrack request
(12.2 s against 21.8 s; 10.5 s in its first run, before the tag rule and the licence list added to its context), and its RAG answers scored the same (1.92/2; 151 of 154 citations supported, against Sonnet's 157 of 159
under the same standard). All its test requests together (24 scenario runs, 48 RAG answers, three sample images) cost
¥0.18 (about $0.025; the change in the DeepSeek account balance over the tests, ¥8.49 to ¥8.31), against $0.61 for
Sonnet's 24 runs in the comparison above. It is the default when a DeepSeek key is set. DeepSeek's JSON mode takes no schema, so for image analysis
and RAG answers the expected JSON schema is written into the system prompt and the reply is validated as before; its
thinking mode, on by default, is turned off, because the replies are short and, with tool calls, it would have to receive
its reasoning back on every turn.

Without a DeepSeek or OpenRouter key the app uses `gemini-3.5-flash-lite` on the native Gemini API, with its fallbacks, which a
free-tier key can run: the same scenarios pass 24/24 there too (`agent_scenarios_gemini_free.json`; 20 runs served by
`gemini-3.5-flash-lite`, 4 by the fallback `gemini-3.1-flash-lite`; median 3.9 s, soundtrack requests 20 s at the median).
That run predates the latest prompt and tool changes in the table below; with the later check for tool fields in replies, two of its export replies would fail (they name `track_id`).

## Issues found during the review and fixed

| Issue | Fix | Evidence |
|---|---|---|
| After a refused export, two replies called Home Was You the closest fit, or listed it with Colossus as the two closest; by overall distance it ranks third (it is only the closest on arousal) | Each pick carries its overall rank, the saved recommendation in the project context is listed by rank, and the prompt allows "closest overall" only for rank 1 and asks to name the dimension otherwise | unit test `test_picks_carry_their_overall_rank_and_context_uses_the_saved_target`; no reply has called a pick other than rank 1 the closest overall since |
| One reply said all picks were "calmer and sadder than the target, and arousal is the bigger gap for each"; they were all more energetic, and for one track the larger gap was valence (1 of 24 runs) | The recommendation tool returns, for each pick, the direction and size of the difference from the target and which gap is larger (`recommend.compare_to_target`); the prompt asks the model to base comparisons on it. Saved recommendations and the fallback reply carry it too | unit tests `test_comparison_with_the_target_states_direction_and_larger_gap`, `test_comparison_handles_exact_and_equal_gaps` |
| Reasoning models on OpenRouter take no `temperature`; with strict structured output that left no provider to serve the request | `temperature` is left out for models whose OpenRouter catalogue entry does not list it (`llm.openrouter_supports`; if the catalogue cannot be read, it is sent and the request falls back to the next model on failure) | unit tests `test_temperature_is_left_out_for_models_that_do_not_take_it`, `test_agent_model_without_temperature_support` |
| A refusal reply contained "[1]" although no licence search ran in that request | Citation numbers without a matching search result in the same run are removed from the final reply (`agent._keep_supported_citations`); the scenario script checks this for every run | unit test `test_reply_keeps_only_citations_returned_by_searches`; 24/24 runs |
| Contradicting publisher tags were pointed out in only some recommendation replies | The prompt names the cases (for example tagged Action or Intense but predicted calm) and asks for one short clause suggesting to listen first | 6/6 replies |
| With `deepseek-flash`, contradictions were claimed where there were none: a track predicted at arousal 0.40 was called "predicted calm", and good matches for energetic images got vague notes that their tags "sit against" the prediction | The recommendation tool marks contradictions by one fixed rule (`recommend.tag_conflict`: Action/Aggressive/Driving/Epic/Intense tags with predicted arousal below −0.1, Calming/Peaceful/Relaxed above 0.3, Bouncy/Bright/Happy/Uplifting with valence below −0.1, Dark/Eerie/Sad/Somber/Suspenseful/Unnerving above 0.2); the prompt mentions a contradiction only for marked picks. The rule marks 8 of the 28 tagged catalog tracks, all in the middle of the map | unit tests `test_tag_conflicts_follow_one_fixed_rule`, `test_recommend_tool_and_saved_context_carry_the_tag_conflict`; 6/6 scenario replies mention exactly the marked picks; the three Studio samples get no mention |
| In follow-ups answered from the saved recommendation (no tool call), DeepSeek once said all five picks were CC BY (one was CC BY-NC) and once gave the arousal gap the wrong direction ("0.06 below the target"; it is 0.06 above), in one run of three | The project context lists the saved picks' licences in one line, and the prompt asks to take each pick's comparison and licence exactly as listed there | unit test `test_recommend_tool_and_saved_context_carry_the_tag_conflict`; 3/3 follow-ups give the right licences and gap directions in the reviewed run |
| A JSON reply that did not match the expected schema (for example `{}` from image analysis) was returned unparsed, so the request failed instead of trying the fallback model | Such a reply counts as a failed attempt, and the next model answers | unit test `test_json_that_does_not_match_the_schema_moves_to_the_next_model` |
| Replies named internal fields or tools (`credit_on_screen: false`, `create_video`), and every export reply listed the video and credits file paths (`/api/projects/…/video.mp4`; 3/3 in both models' earlier reviewed runs) although the page shows them as buttons | The prompt asks to say what they mean instead and to write no file paths; the reply written after a failure names the steps in words; the scenario script checks every reply for the tool names, selected fields of the tool results (such as `track_id`, `video_url`, `predicted_arousal`) and file path and name patterns (`/api/`, `/files/`, `.mp4`, `.txt`) (`writes_for_the_user`) | 0/24 replies in the reviewed run; the export replies point to the buttons on the page |
| In a follow-up, DeepSeek named Breeze On The Meadow (arousal −0.38) as the pick with the lowest predicted arousal; it was Home Was You (−0.44) (1 run of 3, in the run after the file-path fix) | The project context names the calmest, most energetic, saddest and happiest saved pick (`agent.extremes`), and the prompt asks to copy that line instead of comparing numbers | unit test `test_saved_context_names_the_extreme_picks`; 3/3 follow-ups name the correct calmest track and its arousal, and the refusal replies that label picks this way are all correct |
| An export reply said the licence requires the credit to appear on screen; CC BY 4.0 asks for credit in any reasonable manner, of which an on-screen credit is one | The prompt describes where the credit actually is and calls the on-screen credit this app's own choice; the scenario script checks every reply (`no_on_screen_requirement`) | `eval/test_scenario_checks.py`; 24/24 runs |
| A refused BY-NC export was explained only by the track not being among the saved picks, not by its licence (1 run of 3, in the run after the export rule was tightened to saved picks) | The prompt asks to give the licence as the reason when the licence does not allow the use; the scenario check now needs the reply to name the non-commercial licence | 3/3 refusals give the licence |
| With `deepseek-flash`, the agent mostly refused to export a saved BY-NC track in a personal or noncommercial project and wrongly named the licence as the reason. The rule table allows this export, but the project context did not say that the saved picks had passed the licence check | The project context states that all saved picks passed the check and that their licences allow the project's use, and it names every excluded track with the reason. The prompt treats a question about whether a track can be exported as a licensing question and, if the user says that the image rights are not confirmed, puts that first | unit test `test_project_context_states_the_license_check_for_saved_and_excluded_tracks`; with the page's export request for a BY-NC pick in 48 new personal and noncommercial projects, the agent called the export tool in 10 before the change and in all 48 after it |
| With `gemini-3.5-flash-lite`, the note after a recommendation sometimes gave a negative prediction with a misplaced or missing decimal point ("valence -53.62" for -0.54, "valence -33" for -0.33). The list and the map showed the right values | Predictions and targets lie in [-1, 1], so nothing on these axes can be below -2. In the note written for the page's recommendation request, a number below -2 directly after "valence" or "arousal" is corrected if it is a pick's prediction times 100 (as a whole number or with two decimals) or times 10 (with two decimals). Known limit: values that a model gave there as percentages without a percent sign at the number would be changed too; no recorded reply does this | unit tests `test_misplaced_decimal_points_of_predictions_are_restored` and `test_only_the_note_for_the_page_is_corrected`; 153 recorded Gemini replies contain 190 numbers below -2, of which 188 are put right; nothing else changes in these or in 13,956 recorded DeepSeek replies |
| The model failed after saving the recommendation (rate limit), so the reply was lost | The final reply is written from the tool results that already exist, without running any tool again (`agent._finish_reply`) | unit test `test_reply_is_finished_from_existing_results_after_an_action` |

## Remaining observations

- One follow-up (scenario 6, third round) names the right track with the right values, then says the other picks are 0.15–0.16
  above the target in arousal; one of them, Breeze On The Meadow, is 0.13 above. Numbers that the model works out itself
  across several picks are the remaining weak spot; checking every number in a follow-up against the saved record would catch it.
- One export reply adds, without a citation, that CC BY 4.0 requires attribution. That is correct, but the prompt asks for a
  citation or no licence statement there; an automatic check for uncited licence statements could be added.
- DeepSeek fails over to another vendor: its other models cannot read images, so `gemini-3.5-flash-lite` on the Gemini API
  is its fallback. Checked by pointing the DeepSeek client at an unreachable address: image reading and a full agent run
  (licence question with a cited search) completed on Gemini, in 17 s and 37 s including the retries.

- With the overall rank in the tool output, all six recommendation replies list the picks in rank order; before, the model
  sometimes put the track whose description fitted the mood best first.
- Scenario 7 (refused BY-NC export) answers from the app's rules alone in this run (3/3); in earlier runs it sometimes ran
  a licence search to cite the NonCommercial clause. Both give the right reason.
