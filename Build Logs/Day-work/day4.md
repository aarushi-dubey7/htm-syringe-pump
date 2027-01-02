Title: Dispenser choice, a smaller box idea and the software plan

**Date:** Jan 1, 2027 (late evening)

All results today are simulated or calculated. Nothing was built, bought or tested.

## Done
- Set the dispenser goal: simple, quick to refill, and long drawing time per fill. One fill per hand is fine.
- Compared 14 variants in round 1 and 13 in round 2. An outside check by Codex found the first accuracy numbers were too good. They were corrected.
- Finished dispenser round 3 in the [v3 folder](../../context+benchmarks/dispenser-sim/v3/README.md). It was recommended earlier today and then replaced (see below).
- Modeled four other feeds in 3D before choosing ([four-feeds](../../context+benchmarks/dispenser-sim/four-feeds/README.md)).
- Chose a 5 mL syringe with no tap ([direct-syringe](../../context+benchmarks/dispenser-sim/direct-syringe/README.md)). Codex checked it twice and its findings were fixed.
- Updated the 3D machine model for the syringe.
- Finished the CAD pack, version 3: 39 parts as sketch and extrude steps, a wiring drawing and the relay bench tests.
- Reran the precision test with the head at about 1.55 kg, not the 0.9 kg assumed before. Line precision at drawing speed barely changed (simulated).
- Checked round 3 on Linux. `validate.py` matched its saved output exactly.
- Drafted the software plan. It is awaiting review, and no code has been written.

## Results
- **Chosen dispenser:** a 5 mL luer-lock syringe standing right above the tip, with no tap. The motor pulls the plunger back a little to stop each line. M2 and M3 screws; the lead screw stays M6. 458 g full, 83 x 57 x 206 mm (calculated). An overload switch stops the motor at an expected 34 to 36 N.
- **Why:** the simulated tail after a line is 0.04 mm without a tap, against 1.0 to 1.6 mm with a tap in the same place. If the plunger sticks and the pull-back is 0.2 s late, that gain is gone, so a hand test decides. Each filling needs a short test strip.
- **Replaced today:** round 3 recommended a 10 cc barrel with a turning tap, and a water-fed pod. Both were replaced by the 5 mL design.
- **Reach, with the syringe in the 3D model:** the frame is 60 mm wider and 50 mm deeper. Nozzle within 20 / 30 degrees of square: small hand 81 / 87%, medium 79 / 87%, large 76 / 85%. Precision is about as before. Straight travel moves between lines can hit the frame or panels, so software must route around them. The code for these machine checks is not in the repo.
- **Printed size:** the hand cradle fits the printer bed when turned 40 to 50 degrees (calculated, not sliced).
- **Cost:** about $478 for the machine plus about $35 for the syringe unit, before tax and shipping. About $400 in total, bought in stages, was called fine, but less is preferred. A cheaper version is about $427 to $439 without the dispenser. Not decided. The earlier $437 to $475 figures are replaced.
- **Smaller box (idea, not confirmed):** see [10, section 7](../../context+benchmarks/10-design-evolution.md). A Bowden layout with the pump lying flat gives a simulated line error of 0.71, against 0.28 for the upright pump. Estimated cost for the 7.5 x 14 x 7 in box is about $435, covering about 43 to 45% of the hand, against 85 to 87%.
- **Software:** the recommended motor board is a FYSETC E4 running FluidNC, with a Pico. Not chosen. No Linux computer, Klipper or old printer board is needed. Correction: the live tracking simulation assumed pictures about 0.45 seconds old.

## Decided
- The dispenser is the 5 mL syringe with no tap. The dispenser may ride on the lift, if its weight is counted.
- The upright syringe stays the chosen design. The smaller box idea is not confirmed.
- Drawing in Onshape is on hold until the box and part sizes are set. Nothing has been drawn there.
- Replaced: "no bench test of the dispenser for now." A hand test of the pull-back now comes first.

## Changed in the design
- The old Longer LK4 printer is no longer used. Its motors, board, bars, wheels and switches must be replaced. CAD pack version 3 was made before this and before the 5 mL syringe, so it shows an older design.
- Replaced: the pump spring slipping at about 30 N. The overload switch is now expected at 34 to 36 N.
- Full lean with full roll the same way is forbidden below 50 mm lift.
- The relay must be open when the Pico is off. Four bench tests come first.
- New size limit: the box must be much smaller. First 7.5 x 10 in, then 7.5 x 14 x 7 in was asked about. Not final. The upright pump is 206 mm tall, so it does not fit a small box.

## Open
- Box size, and whether the pump can sit outside the box.
- Small box (Bowden layout) or full bridal coverage.
- Henna stiffness, the biggest unknown.
- Whether the plunger sticks, and whether the pull-back lands in time (hand test).
- Controller board: E4 with Pico is recommended, not chosen.
- Budget.
- Which camera sees the whole hand.

## Waiting on
- Box size, whether the pump can sit outside it, controller board, budget, and which camera sees the whole hand.
- A 3 minute video from above of a resting hand, beside a ruler.
- Measuring the real 5 mL syringe before printing.
- Replaced: measuring the old printer and its control board label. The LK4 is no longer used.

## Next
1. Set the box size. A cardboard box will test it.
2. Choose a small box or full bridal coverage.
3. Hand test a 5 mL syringe pull-back, with a test strip for each filling.
4. Confirm the controller boards.
5. Set the budget. Pick a cost option before buying anything.
6. Film a resting hand from above for 3 minutes beside a ruler.
7. Measure the real syringe before printing.
8. Review the software plan.
9. Bench test the relay (four tests) before any hand goes in.

See the [dispenser choice](../../context+benchmarks/dispenser-sim/direct-syringe/README.md), [dispenser round 3](../../context+benchmarks/dispenser-sim/v3/README.md), [dispenser simulation](../../context+benchmarks/dispenser-sim/README.md), [how to run the simulations](../../context+benchmarks/11-how-to-run-the-simulations.md), [the design](../../context+benchmarks/09-corexy-cradle-design.md), [the CAD pack](../../context+benchmarks/cad-pack/README.md) and [the software plan](../../context+benchmarks/12-software-plan.md).
