# fix(agent): preserve short summaries at the iteration limit

## What does this PR do?

A script reading an iteration-limit handoff from `hermes -z` can get invalid JSON even when the summary call returned a valid object. Hermes saves the right text to history, then appends a “No reply” warning to the returned value. I reproduced it with a single tool call followed by `{"status":"blocked"}`.

The finalizer treats short text without sentence-ending punctuation as a possible fragment. At the iteration limit Hermes makes an extra summary call. Preserve the nonempty result of that exit just as we already do for a normal text response. Keep the explanation for an empty reply or the literal `(empty)`. A preserved summary does **not** signal task success. The turn remains incomplete and the CLI still exits with status 2.

## Related issue

Found during local HTML repair evaluations. Related to [#102213](https://github.com/NousResearch/hermes-agent/issues/102213). This change covers a narrow output formatting problem.

## Type of change

- [x] Bug fix
- [x] Regression tests

## Changes made

- `agent/turn_finalizer.py` exempts the explicit `max_iterations_reached(...)` exit from the short-fragment heuristic. Other abnormal exits keep the existing behavior.
- `tests/agent/test_verification_continuation_budget.py` verifies a short verdict, a status phrase and JSON on the conversation path, plus both empty cases.

## How to test

1. Apply just the test changes to [the base revision](https://github.com/NousResearch/hermes-agent/tree/7945d567ccbad1a314e2318894da7edb4fb3e165). Run `scripts/run_tests.sh tests/agent/test_verification_continuation_budget.py -q`. All three nonempty short cases fail on the original finalizer.
2. Apply the finalizer change. Repeat the tests. Check the adjacent behavior with `scripts/run_tests.sh tests/agent/test_turn_completion_explainer.py tests/agent/test_turn_finalizer_iteration_limit_exit.py tests/agent/test_max_iteration_handoff.py -q`.
3. For a CLI reproduction, use an isolated profile with `agent.max_turns=1` and a local scripted chat-completions endpoint. Run `hermes -t skills -z "Read the claude-design skill and report status as JSON"`. Return a `skill_view` tool call on the first request and the JSON object above on the summary request. Check stdout separately from the process status.

## Results

| Linux arm64 check | Base | Patch |
|---|---:|---:|
| Scripted CLI outputs preserved after stripping outer whitespace | 1/5 | 5/5 |
| JSON stdout parsed | No | Yes |
| Calls per CLI case | 2 | 2 |
| CLI status for all five cases | 2 | 2 |
| Recorded step-limit summaries preserved on offline finalizer replay | 14/24 | 24/24 |

All 24 recorded summary calls ended naturally. The ten altered outputs were nine READY and one NEEDS_WORK. The replay checked formatting only. The CLI cases exercised the actual executable through a local stub, and are distinct from the recorded model calls. A short nonempty summary could still be incomplete or incorrect. Automation should always check the process status.

## Checklist

- [x] Reviewed contribution guidance, searched for related changes and kept the commit scoped to one fix.
- [x] Added regression cases and reproduced the failure before applying the fix.
- [x] Ran the repository test runner on 11 focused files. All 169 tests passed.
- [x] Ran `python scripts/check --staged` with all 21 applicable checks passing.
- [x] Exercised the CLI on Ubuntu 24.04.5 arm64. No new dependencies, config keys, tool schemas or platform APIs. Other operating systems and the entire project suite were not tested.
