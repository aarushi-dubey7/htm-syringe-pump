Title: Dispenser round 3, CAD pack v3 and the cost options

**Date:** Jan 1, 2027

All results today are simulated. Nothing was built.

## Done
- Set the dispenser goal: simple, quick to refill, and long drawing time per fill. One fill per hand is fine.
- Compared 14 variants in round 1 and 13 in round 2. An outside check by Codex found the first accuracy numbers were too good. They were corrected.
- Finished dispenser round 3 in the [v3 folder](../../context+benchmarks/dispenser-sim/v3/README.md). It replaces rounds 1 and 2. The three designs were fitted to the CoreXY + cradle in 3D.
- Checked round 3 on Linux. `validate.py` matched its saved output exactly. A short run of design 2 printed the values listed in the v3 README.
- Finished the CAD pack, version 3: 39 parts as sketch and extrude steps, a wiring drawing and the relay bench tests. Part models are in the cad-pack step files.
- Reran the precision test with the head at about 1.55 kg, not the 0.9 kg assumed before. Line precision at drawing speed barely changed (simulated).
- Drafted the software plan. It is awaiting review, and no code has been written.

## Results
- Round 3 recommends a 10 cc barrel with a turning tap, to build first. Not confirmed. In simulation the three designs nearly tie, and this one has the fewest parts. Codex's review also said to build it first.
- Henna stiffness is an unmeasured guess, and it matters most.
- Lines start with a dot up to about 1.5 mm wide on a 0.6 mm line.
- Priming with middle-guess henna: about 90 seconds typically, about 200 seconds at the 95th percentile, and about 0.36 mL. This replaces the earlier estimate of about 5 minutes and 0.34 mL.
- The turning tap adds about 45 g to the lift.
- The full machine now costs about $437 to $475, or $359 to $397 with supplies that may be at home. Both are over the $200 cap. About $250 still falls a little short of even a version that draws henna on paper.

## Decided
- The dispenser may ride on the lift, if its weight is counted.
- No bench test of the dispenser for now. The simulation was improved instead.

## Changed in the design
- Full lean with full roll the same way is forbidden below 50 mm lift.
- The pump spring now slips at about 30 N, not 45 to 50 N, because a listed plastic tap is rated for 200 kPa. A new switch stops the pump when it slips.
- The relay must be open when the Pico is off. Four bench tests come first.

## Open
- Cost option: not decided. Suggested: buy in stages, starting with a $122 henna test, because simulation cannot settle how real henna behaves.
- Which dispenser to build. Round 3 recommends the turning tap, but it is not confirmed.
- Henna stiffness, the biggest unknown.
- The small servo may be too weak for a stiff medical tap. Test the tap first.
- The CAD sizes marked "Measure first" depend on the old printer.
- Bridal detail may need a different controller.

## Waiting on
- Measuring the old printer and its control board label.
- Confirming the syringe and the turning tap.
- A budget, the phone model, and whether a spare laptop can run Linux.
- A 3 minute video from above of a resting hand beside a ruler.

## Next
- Review the software plan.
- Pick a cost option before buying anything.
- Bench test the relay (four tests) and the tap before any hand goes in.

See the [dispenser round 3](../../context+benchmarks/dispenser-sim/v3/README.md), [dispenser simulation](../../context+benchmarks/dispenser-sim/README.md), [how to run the simulations](../../context+benchmarks/11-how-to-run-the-simulations.md), [the design](../../context+benchmarks/09-corexy-cradle-design.md), [the CAD pack](../../context+benchmarks/cad-pack/README.md) and [the software plan](../../context+benchmarks/12-software-plan.md).
