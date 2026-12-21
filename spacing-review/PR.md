# docs(skills): show how to check a rendered gap in claude-design

## What does this PR do?

A screenshot can show two panels touching when one actually covers part of the other. During a repair exercise a foreground panel hid a 60.4 CSS pixel overlap. Both the repairing agent and a separate image reviewer approved the scene.

This documentation change links an optional reference from the verification checklist. It shows how to use the existing `browser_exec` JS helper to measure the signed gap and shared height of two visible, axis-aligned elements. It adds no new tool and runs nothing automatically.

## Changes made

- `skills/creative/claude-design/SKILL.md` links the example and bumps the patch version.
- `skills/creative/claude-design/references/spacing.md` explains the sign, direction, tolerance and need to retest. Screenshots remain important for clipping, hidden content and stacking.

## How to test

1. Open the skill and its reference using `skill_view`, with `file_path="references/spacing.md"` on the second call.
2. Put two visible neighboring boxes on the same line in a browser and substitute their selectors into the example. If the first box ends at 287.75 and the second starts at 284.25, expect a gap of −3.5 CSS pixels with positive shared height.
3. Move the second box 3.5 pixels right and rerun. Expect a gap of zero. Repeat at an affected width after the UI settles.

## Evidence

I ran the JS expression in Chromium and supplied its two readings in a paired final-inspection test. The 32 fresh cases came from eight layouts with four spacings each. All conditions received the same screenshot and box coordinates per case. Each had one greedy model response. The test replayed a recorded Hermes system prompt with DeepSeek V4.1 Flash 1214 on TP8.

| Fresh sample | Correct verdicts | Faulty screens accepted | Working screens rejected |
|---|---:|---:|---:|
| Original skill | 22/32 | 5/16 | 5/16 |
| Original and measured result | 31/32 | 0/16 | 1/16 |
| Skill with reference link | 27/32 | 3/16 | 2/16 |
| Skill with link and measured result | 30/32 | 0/16 | 2/16 |

The practical advice is to take the measurement. An earlier inline example alone increased false approvals from three to six on a different set. The harness ran the JS. The test cannot establish whether agents will open the reference, run it themselves or produce better code end to end.

## Checks

Both files loaded through `skill_view`. The linked skill appeared in the real CLI prompt. Skills and prompt tests on Ubuntu arm64 had 1,737 passes and one skip. All nine applicable staged checks passed. Browser arithmetic was checked on 64 synthetic examples in Chromium.
