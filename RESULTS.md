# What can developers trust Hermes to approve?

*Local AI Lab · 21 December 2026*

**Give the reviewer an actual browser measurement before accepting a layout.** A pair of panels can look joined because one covers part of the other. On 32 fresh inspections, adding two measurements to the same prompt improved verdicts from 22 to 31 correct. It prevented all five false approvals in that sample. The model still rejected one working layout. For a precise requirement, use the numerical assertion itself to decide whether the layout passes.

[Inspect the 32 cases](spacing-review/spacing.html) · [See the 60 paired agent trials](gallery.html) · [Agent scores](evidence/summary.csv) · [Decision scores](evidence/holdout.csv)

## Two independent changes

A developer parsing the last agent reply needs a usable summary and a reliable exit status. A designer signing off a layout needs evidence that the edges meet. Each change has a separate patch against [Hermes 7945d567](https://github.com/NousResearch/hermes-agent/tree/7945d567ccbad1a314e2318894da7edb4fb3e165).

- [CLI reproduction](maintainer/README.md) and [patch](maintainer/short-handoff.diff)
- [Spacing exercise](spacing-review/README.md) and [reference patch](spacing-review/measure-gaps.diff)
- [Independent test merges and local test counts](checks.md)

## What happened to the short replies

During 120 live visual sessions, Hermes reached the tool limit 24 times. The separate summary requests ended naturally. In offline replay the original finalizer reproduced the original user-facing response in all 24 cases. Only 14 kept the model's summary intact after stripping outer whitespace. The other ten were nine READY and one NEEDS_WORK. The patch preserved 24/24. Empty cases and other tested abnormal exits still explain the failure. The exception covers nonempty iteration-limit text, so a partial or inaccurate model summary can also be preserved. Always honor the status separately.

I separately drove the real CLI through a scripted loopback provider. All five cases made two calls and exited with status 2 on each build. The original preserved 1/5 responses and broke the JSON example. The fix preserved 5/5, including valid JSON. Three short regression tests reproduced the defect before the change. All 169 focused tests and 21 applicable repository checks passed afterward. The design reference loaded via skill_view and its link appeared in a real CLI request. The skills and prompt tests passed with 1,737 passes and one skip. Nine applicable checks passed. The full Hermes suite and other platforms were not tested.

[CLI receipts](maintainer/cli.json) · [Summary replay](maintainer/replay.csv) · [Reproduction](maintainer/README.md) · [Git checks](logs/check-diffs)

## What changed an approval decision

The first trial used eight layouts with absolutely positioned panels. The fresh trial used eight different layouts with flex and margins. Each layout had two acceptable and two faulty profiles, including fractional coordinates. All conditions received the requested spacing, a ±1 CSS pixel tolerance, the same screenshot and bounding boxes. The measured conditions also received the result of running the reference's JS expression in Chromium. The two returned numbers were horizontal gap and shared vertical extent. There was no pass field. The page generator supplied independent targets. A second calculation using Playwright boxes checked the measurements. The screenshot overlays in the viewer were added for readers only.

| Evidence supplied | Correct, first set | False approvals, first set | Correct, fresh set | False approvals, fresh set | False rejections, fresh set |
|---|---:|---:|---:|---:|---:|
| Original skill and boxes | 25/32 | 3/16 | 22/32 | 5/16 | 5/16 |
| Changed skill and boxes | 25/32 | 6/16 | 27/32 | 3/16 | 2/16 |
| Original skill with browser measurement | 30/32 | 0/16 | 31/32 | 0/16 | 1/16 |
| Changed skill with browser measurement | 29/32 | 0/16 | 30/32 | 0/16 | 2/16 |

The first changed skill included an inline example. After its weak outcome the fresh variant linked a reference instead. The unchanged original with and without a measurement provides the repeated comparison. Measured verdict accuracy improved on seven of eight fresh layouts and tied on one. The original prompt plus readings got both the decision and the reported gap within 0.1 px on 30/32 fresh cases, up from 21/32. The corresponding linked version got 29/32. All 256 responses had the requested format. For Grocery pickup, the measured spacing was 11.75 px against 12 ± 1. The model reported the −0.25 difference as the actual spacing and rejected a valid layout.

Each inspection used one direct DeepSeek decision under a recorded Hermes first-turn system prompt and skill wrapper. This isolates the evidence available at signoff. The harness ran the measurement. These runs do not estimate voluntary use of the tool, autonomous repair rates or performance across model families. There were only eight fresh layout groups and no stochastic repeats. A zero in sixteen trials cannot guarantee the absence of future mistakes.

[First set](evidence/spacing.csv) · [Fresh decisions](evidence/holdout.csv) · [By layout](evidence/holdout-by-layout.csv) · [Standalone example](spacing-review/README.md)

## What did not improve in full Hermes sessions

A developer reported a possible issue in an existing prototype. Actual upstream AIAgent sessions received a loaded skill, the local HTML, a customer brief and three isolated tools. The agent could inspect a rendered state, replace a unique source fragment and select a revision with a verdict. Each session started with revision one, allowed two more saves and had 12 steps. A possible extra summary could not edit. There was one greedy attempt per condition with balanced starts. Fresh profiles were isolated and matched first requests were checked after removing the skill. Four development sessions were excluded. No failed attempt was silently dropped.

Chromium checked each saved version at additional widths and interaction states, including keyboard cases, or nine clock samples per animation view. A verified repair required proof of failure and correction on the selected revision at the same size and state, all browser checks passing, an explicit approval and a matching complete reply. When multiple tools ran together, only previews actually sent to the model counted. We captured 741 renders for the agent and verified delivery of 713. There were 229 starting and saved revisions and 5,796 browser checks counting reuse. The test covers UI components and sampled motion. It does not establish whole-scene or general 3D production quality.

| Procedure vs original | Verified repairs | Passing files | Good handoffs | False approvals / approvals | Step limit |
|---|---:|---:|---:|---:|---:|
| Initial procedure, 12 cases | 6→7 of 9 | 11→11 | 10→9 | 1/11→1/12 | 1→2 |
| Data-dependent reports, 16 | 6→5 of 8 | 14→14 | 13→8 | 1/14→1/9 | 2→7 |
| Shorter procedure, 16 | 6→8 of 8 | 16→16 | 13→14 | 0/13→0/15 | 3→2 |
| Read-only path, 16 | 6→4 of 8 | 16→16 | 13→12 | 0/13→0/13 | 3→4 |

Across the four different experimental variants, each side produced 57/60 passing files and 24/33 verified repairs. False approvals stayed at two per side. Completed correct handoffs fell from 49 to 43. A correct handoff means the selected file passed, the agent approved it and the completed response agreed. A missing decision still leaves a file to grade. These are descriptive totals across rounds of different difficulty. They are not the effect of a single policy.

For the last three trials, a single component had to pass on both a faulty input and a working input, with evidence and no edit on the working input. Both arms scored zero of eight components in each trial. That strict measure can penalize useful preventive repairs. In the third trial, all seven working files the revised procedure changed passed under the faulty input too. In the second trial an original-skill edit broke an initially working lock. We kept the original metric and reported this follow-up separately.

The independent Qwen4 reviewer saw masked contact sheets, including four known controls, all classified correctly. It requested changes on four of six browser failures and 16 of 114 mechanically passing selections. A visual concern and a numerical violation are different judgments. It approved both failed docking examples. At 1,280 px the repaired barge's center was 760.8 instead of 821.2. The orange rectangle hid 60.4 pixels of overlap. The second failed approval involved pulling a door too far open. The animation puck failed 14 of 36 checks after the model repeatedly inspected the endpoint.

[Sessions](evidence/sessions.csv) · [Browser checks](evidence/versions.csv) · [Image reviews](evidence/visual-review.csv) · [Third trial scorecard](review/card/scorecard.pdf) · [Alternate inputs](evidence/release-transfer.csv)

## Other findings kept separate

- **Preview loops.** There were 54 repeat observations across 18 sessions. The fixture gave each render a fresh name. Reusing the earliest name only for identical PNGs, arguments and observations changed native guard notices from zero to 23 across six sessions in offline replay. Two first notices would arrive after the last allowed action. In the four remaining histories, original, stable and stable with guard all led to the same inspection again in 4/4 live next-step decisions. Moving guidance to the image or listing checked views reduced that to 3/4. The one different action was an edit of a working file. These 24 diagnostic decisions executed no additional tool action and provide no evidence of more completed fixes. [Next actions](evidence/next-action.csv)
- **Repeated writes.** In a separate historical file replay, the registered write_file tool wrote 67 text payloads, including 43 revisions. Reusing the pre-write snapshot and verified post-write digest flagged all 18 byte-identical rewrites and none of the 25 changes. Original Hermes gave two general similarity hints on repeats. Seven genuine edits still produced identical previews. The patch keeps all writes. No token or latency saving has been established. In a separate local experiment, 210 tests passed, five skipped and 22 checks passed. [Issue 158050](https://github.com/NousResearch/hermes-agent/issues/158050) already has a proposed solution from its author, so these results are supporting evidence only. [Replay](evidence/write-writes.csv)

## Reproducibility and safeguards

DeepSeek V4.1 Flash 1214 revision 8108c1f4, native FP8/FP4, ran on eight ThinkStation PGX GB10 machines at TP8. The inference engine was patched vLLM 0.29.1rc1.dev187+gaf1c01499 from spark-ds41f-1107 with 1214 support, Sparknet, TileLang and adaptive DSpark up to five positions. The service was warm, context 131,072, 6 GiB KV per rank, concurrency one, greedy, seed 1234, thinking off. Qwen4 35B A3B NVFP4 FastQ-RHT16 ran independently on Infernix 5ce1337, INT8 KV, 262,144 context. All 1,062 scored agent requests reconciled with physical completions. Extra single-decision diagnostics, development and image reviews are separate.

CPU and GPU caps stayed at 2 GHz and the floor at 8 GiB per host. The lowest observed available memory on a worker was 13.13 GiB. Peak GPU and ACPI readings across hosts were 54°C and 57.1°C. No worker swap-out, worker OOM kill, preemption or safety trip. The controller recorded 0.82 MiB swap-out. All 16 RoCE interfaces carried traffic. Packet sequence and out-of-sequence counters advanced. There were no CQ errors or out-of-buffer counts in the sampled interval. No transport tuning or causal speed claim follows. The live gateway and TP8 service were active after testing. No production restart or skill installation.

[Controller and worker data](review/health.csv) · [Fabric counters](review/rails.csv) · [Run accounting](logs/health6) · [Approach](PLAN.md)
