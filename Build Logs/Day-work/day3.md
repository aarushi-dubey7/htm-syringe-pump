Title: Six machines compared, one chosen

**Date:** Dec 31, 2026

All results today are simulated. Nothing was built.

## Done
- Dropped the rule against gantries and compared six different machine types.
- Made moving mockups of all six and had them checked by Codex, Gemini and a separate Claude check.
- Fixed what they found, such as a ring that swung through the hand and a cradle that trapped the thumb.
- Simulated all six with gear slack, belt stretch, frame flex, henna lag and hand movement.
- Improved the winner so it reaches more of the fingers and edges.
- Drew the detailed 3D model and a first wiring draft, then had them checked and fixed.
- Sorted the repo into phases and saved the old phase 0 files.

## Results
- CoreXY + rolling cradle was the most accurate: 95% of the line within 0.51 mm, if the printer wheels are tightened.
- After the improvements: line edges within 0.57 mm in a later test, and about 82% to 89% of the whole hand reached, depending on how far the nozzle may lean from square.
- It can draw 0.6 mm lines with 0.6 mm gaps comfortably. That needs the camera to follow the hand live. Without it, gaps should be about 1 mm.
- Gaps of 0.4 mm did not work when the detailed design was tested.

## Decided
- **Build the CoreXY + rolling cradle.**
- Aim for bridal henna.
- Front hand (palm side) and back hand (knuckle side) are separate sessions, one hand at a time.
- The machine must fit anyone's hand.
- Spend about $170 in total, up from $150, to keep the leaning nozzle and the pinch valve. $200 is the hard cap.

## Open
- **Cost:** the parts list came out at about $246 to $324 before shipping and tax, over the $200 cap. The options are a $33 paste test first, a limit of about $250, or a simpler version near $190. Not decided yet.
- Real henna has not been tested, so clean line ends are unproven.

## Next
- Pick a cost option before buying anything.
- Check the label on the LK4's control board.
- Measure how much the LK4 nozzle wobbles, without taking the printer apart.

See [the design](../../context+benchmarks/09-corexy-cradle-design.md) and [how the ideas changed](../../context+benchmarks/10-design-evolution.md).
