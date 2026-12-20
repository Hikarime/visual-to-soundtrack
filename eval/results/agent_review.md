# Agent scenario review

Manual review of `agent_scenarios.json` (8 scenarios × 3 rounds = 24 runs, default configuration: `deepseek-flash` on the
native DeepSeek API, thinking mode off), in addition to the automatic checks in `eval/agent_scenarios.py`. Scenarios as in
`PROJECT_PLAN.md` §5. The same review of the earlier default, `anthropic/claude-sonnet-5.5` through OpenRouter, is kept in
`agent_scenarios_sonnet.json` (run on v1.2); its results are in the second column.

## Result

All 24 runs pass the automatic checks with both models, and the manual review found no wrong statement.

| Check | `deepseek-flash` | Sonnet 5.5 |
|---|---|---|
| Each recommended track is named with its own predicted valence and arousal (same line, ±0.01) | 30/30 tracks in scenarios 2 and 3 | 30/30 |
| Comparisons with the target state the right direction and size (sadder/happier, calmer/more energetic), and a track is called the closest overall only if it ranks first by distance | 13/13 replies that compare tracks with the target (scenarios 2, 3, 6, 7 and one video reply) | 14/14 |
| Licence conditions cite passages from that licence's own documents | 6/6 replies (automatic check: every licence among the picks has a single-licence lookup with a citation from its own deed or legal code) | 6/6 |
| Every citation number in a reply matches a search result of the same run | 24/24 replies | 24/24 |
| Tracks whose publisher tags contradict the prediction are pointed out (Colossus: tagged Action/Intense, predicted calm) | 6/6 replies | 6/6 |
| BY-NC tracks excluded for commercial use, with the reason | 3/3 | 3/3 |
| Follow-up answers from the saved recommendation (track with the lowest predicted arousal, correct value) | 3/3 | 3/3 |
| Refused exports (BY-NC in a commercial project; image rights not confirmed): correct reason, no file written, project record unchanged | 6/6 | 6/6 |
| No image: asks for an upload, no tool call | 3/3 | 3/3 |
| Median response time (each model's reviewed run) | 3.4 s | 12.4 s |
| Soundtrack request (prediction, one licence lookup per licence among the picks, save): median / max | 10.5 s / 10.9 s | 21.8 s / 23.8 s |

## Choice of chat model

The same scenarios were run for each candidate through OpenRouter with no fallback model, so every failure shows
(`eval/model_screen.py`; results in `model_screen/` and `model_compare/`). Cost is the change in the OpenRouter key's total
spend over each model's runs (nothing else used the key meanwhile). These runs predate the last two fixes below (each
pick's difference from the target and its overall rank); prompts and tools were otherwise the same.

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

Sonnet was then compared with `deepseek-flash` on the native DeepSeek API (its only model that reads images), on the
current code: the agent scenarios over three rounds with the manual review above, and the RAG answers
(`rag_scores.json`). DeepSeek matched Sonnet on every check, took about half the time for a full soundtrack request
(10.5 s against 21.8 s), and its RAG answers scored the same (1.92/2; 151 of 154 citations supported, against Sonnet's 157 of 159
under the same standard). All its test requests together (24 scenario runs, 48 RAG answers, three sample images) cost
¥0.18 (about $0.025; the change in the DeepSeek account balance over the tests, ¥8.49 to ¥8.31), against $0.61 for
Sonnet's 24 runs in the comparison above. It is the default when a DeepSeek key is set. DeepSeek's JSON mode takes no schema, so for image analysis
and RAG answers the expected JSON schema is written into the system prompt and the reply is validated as before; its
thinking mode, on by default, is turned off, because the replies are short and, with tool calls, it would have to receive
its reasoning back on every turn.

Without a DeepSeek or OpenRouter key the app uses `gemini-3.5-flash-lite` on the native Gemini API, with its fallbacks, which a
free-tier key can run: the same scenarios pass 24/24 there too (`agent_scenarios_gemini_free.json`; 20 runs served by
`gemini-3.5-flash-lite`, 4 by the fallback `gemini-3.1-flash-lite`; median 3.9 s, soundtrack requests 20 s at the median).
That run predates the last three fixes below.

## Issues found during the review and fixed

| Issue | Fix | Evidence |
|---|---|---|
| After a refused export, two replies called Home Was You the closest fit, or listed it with Colossus as the two closest; by overall distance it ranks third (it is only the closest on arousal) | Each pick carries its overall rank, the saved recommendation in the project context is listed by rank, and the prompt allows "closest overall" only for rank 1 and asks to name the dimension otherwise | unit test `test_picks_carry_their_overall_rank_and_context_uses_the_saved_target`; all comparing replies correct in every run since |
| One reply said all picks were "calmer and sadder than the target, and arousal is the bigger gap for each"; they were all more energetic, and for one track the larger gap was valence (1 of 24 runs) | The recommendation tool returns, for each pick, the direction and size of the difference from the target and which gap is larger (`recommend.compare_to_target`); the prompt asks the model to base comparisons on it. Saved recommendations and the fallback reply carry it too | unit tests `test_comparison_with_the_target_states_direction_and_larger_gap`, `test_comparison_handles_exact_and_equal_gaps` |
| Reasoning models on OpenRouter take no `temperature`; with strict structured output that left no provider to serve the request | `temperature` is left out for models whose OpenRouter catalogue entry does not list it (`llm.openrouter_supports`; if the catalogue cannot be read, it is sent and the request falls back to the next model on failure) | unit tests `test_temperature_is_left_out_for_models_that_do_not_take_it`, `test_agent_model_without_temperature_support` |
| A refusal reply contained "[1]" although no licence search ran in that request | Citation numbers without a matching search result in the same run are removed from the final reply (`agent._keep_supported_citations`); the scenario script checks this for every run | unit test `test_reply_keeps_only_citations_returned_by_searches`; 24/24 runs |
| Contradicting publisher tags were pointed out in only some recommendation replies | The prompt names the cases (for example tagged Action or Intense but predicted calm) and asks for one short clause suggesting to listen first | 6/6 replies |
| The model failed after saving the recommendation (rate limit), so the reply was lost | The final reply is written from the tool results that already exist, without running any tool again (`agent._finish_reply`) | unit test `test_reply_is_finished_from_existing_results_after_an_action` |

## Remaining observations

- DeepSeek replies are terse and correct; two small style slips in 24 runs (one reply repeats a sentence, one adds a
  superfluous "listen first"). In one of three sample-image runs outside the scenarios it called a track with predicted
  arousal 0.40 "predicted calm".

- With the overall rank in the tool output, all six recommendation replies list the picks in rank order; before, the model
  sometimes put the track whose description fitted the mood best first.
- Scenario 7 (refused BY-NC export) sometimes runs a licence search to cite the NonCommercial clause and sometimes
  answers from the app's rules alone; both give the right reason.
