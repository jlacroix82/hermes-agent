# Would a developer get a working visual fix with less checking?

A developer uses the built-in Hermes claude-design skill to repair an HTML export. Several defects only appear on a small screen, on a second state or between endpoints. The decision is whether to propose a short upstream change to the existing verification steps. No production change and no submission in this experiment.

## Prior observations and outside methods · 21 December 2026

* [Existing process at 7945d567](https://github.com/NousResearch/hermes-agent/blob/7945d567ccbad1a314e2318894da7edb4fb3e165/skills/creative/claude-design/SKILL.md) recommends primary screenshots, interaction testing and breakpoints. It omits a procedure to localize a specific post-action failure, prove it changed or keep a better prior version. Use the complete unmodified skill as a control. Verify the actual skill loaded from isolated Hermes homes. Keep helper tools and fresh context identical.
* [Design2Code](https://arxiv.org/abs/2403.03163v3) combines rendering with visual checks. [Self-Debugging](https://arxiv.org/abs/2304.05128v2) uses execution feedback. Neither publishes a matching local repair comparison. [Related upstream proposal](https://github.com/NousResearch/hermes-agent/pull/164676) targets tool repetition. The specific test here is user-visible outcome, including changed code with the same defect. No external score inferred.
* A prior local visual trial used different tasks and a different Hermes build. Feedback alone yielded 1/9 repairs on both sides with 3/5 approvals still faulty. That is motivation only.

## Limits

Use the existing protected warm PGX TP8 cluster, controller and benchmark lease. C1, 2 GHz CPU/GPU caps, 8 GiB floor, 6 GiB KV/rank, existing heat and swap guards. No added per-response cap. Natural end, up to 12 agent steps. A matched starting file counts as submission 1, plus two writes at most, including no-ops and build errors. Only the supplied offline renderer and local fixture tools. Keep every failed attempt. Mask rendered variants for separate review. Retain negative findings. Freeze clean tasks before testing. No tuning against the final set.

## Confirmatory paired test

Nine faulty HTML starts and three working controls (pin, key, wave). Control A is unmodified main. B changes only the loaded skill. Alternate AB and BA at concurrency one with fresh agent context and a resident inference server. Two pilot tasks and data calibration are excluded from the trial. All required behaviors are specified in the briefs. Check every saved revision in separately launched browsers with the same fixed probes, including different data, keyboard, widths and in-between times. Use the selected file or last saved when selection fails. Do not treat inconclusive handoffs as successful delivery.

Primary outcome for the developer is a verified repair. The agent must inspect a failing state before editing, observe a pass at the same viewport and state on the selected revision, pass all independent executable cases on that file, choose READY and return the same verdict. A screenshot and measured browser state constitute an inspection. Report simple replay and final correctness separately so checking a fix cannot be mistaken for making more fixes. Count invalid READY decisions for executable cases, preservation of controls, edits, requests, tool errors, tokens and elapsed time. Use a separate masked visual review of selected outputs with known controls to audit remaining issues. Report disagreements and review reliability separately. Retain all observations. Descriptive paired comparison with exact discordance counts. No inference about other engines, unconstrained implementation tasks or production traffic.
