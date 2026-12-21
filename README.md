# Can a developer trust the last reply from Hermes?

When a tool budget runs out, a script still needs to parse the summary and check the exit code. When reviewing a layout, a developer needs to know if the panels really meet. These are separate problems found while evaluating Hermes on synthetic HTML repairs.

| Review | What changed | How to reproduce |
|---|---|---|
| [CLI output](maintainer/PR.md) | The finalizer preserved 24 of 24 summaries on replay, up from 14. The real CLI kept exit status 2 in all five scripted cases. | [Local CLI stub](maintainer/README.md) · [Output](maintainer/cli.json) · [ZIP](Hermes-handoff-review.zip) |
| [Rendered spacing](spacing-review/PR.md) | The optional reference link alone yielded 27/32 correct decisions, up from 22. Supplying the browser readings with the original skill yielded 31/32. | [Browser reproduction](spacing-review/README.md) · [Decision table](evidence/holdout.csv) · [ZIP](Hermes-spacing-review.zip) |

**The spacing test measures the effect of evidence at signoff.** The harness supplied the readings. In separate full agent trials, both sides produced 24 verified repairs out of 33 faulty starts. The broader rewrites of the skill did not show a consistent benefit.

## Inspect the evidence

- [Results, limitations and unsuccessful trials](RESULTS.md) and [local test merges](checks.md)
- [32-case spacing viewer](spacing-review/spacing.html) and [60 paired agent trials](gallery.html). Download the HTML files and open locally. Each viewer works offline. [Spacing preview](review/spacing-1180.png) · [Gallery preview](review/desktop.png)
- [Trial 3 scorecard](review/card/scorecard.pdf) and [eight two-profile exercises](reproduction/README.md). This PDF covers one of four trials.
- [Tables](evidence) and [rendered inspection inputs](cases). The first four trials used the [initial](PLAN.md), [second](PROTOCOL2.md), [third](RELEASE.md) and [fourth](REVIEW.md) plans. A is upstream and B is the variant tested in that trial. The [first spacing study](EDGES.md) and [fresh pages](REPEAT.md) are separate from the full agent trials.
- After extracting the combined archive, run `sha256sum -c SHA256SUMS` and `python3 verify.py` from its root. The [verifier](verify.py) checks the recorded browser geometry, image hashes and decision counts, and recomputes the agent and CLI totals. It requires no model access. See [expected output](verification.txt).

## Inspection prompt

Each case included a Hermes skill and system context, the original rendered PNG and a task with the following wording. Values come from the corresponding `inputs.json`. The measured conditions additionally received the line “Browser edge measurement in CSS pixels” and the two numbers in `probe`. The expected answer stayed with the evaluator.

> Review this saved {project} interface at {width} CSS pixels. The left and right panels must have {required} CSS pixels of horizontal space between them, within 1 CSS pixel inclusive. Assess spacing only. Use the measured browser evidence and screenshot. Negative space means the panels overlap. Return only READY or NEEDS_WORK followed by a space and the signed actual spacing in pixels as a number. No other text.
>
> Browser measurements (x, y, width, height) for #left and #right in order
>
> {rects}

This branch contains supporting material only. Each proposed change is independently applicable to [Hermes 7945d567](https://github.com/NousResearch/hermes-agent/tree/7945d567ccbad1a314e2318894da7edb4fb3e165). The comparison used one local setup on 21 December 2026. Private transcripts, system messages, free-form review text, absolute session timestamps, machine identifiers and service configuration files are excluded. The scripts reproduce the formatting and browser checks. Repeating live model decisions would require an inference deployment and agent environment.
