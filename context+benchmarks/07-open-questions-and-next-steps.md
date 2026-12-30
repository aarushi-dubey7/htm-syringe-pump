# Open Questions & Next Steps

_Updated Dec 30, 2026._

## Next steps

1. Run the stepper LED diagnostic (Uno on USB, pins `8, 10, 9, 11`, speed ≤10). Buy a replacement only if it's confirmed dead; else fall back to the SG90 rack-and-pinion.
2. Buy must-haves: headless M6 x 1.0 threaded rod, 5 mm to 6 mm flexible coupler, 608 bearings, 5 mL Luer-lock syringes, 18/20/22G tips, natural henna cones (+ PETG if budget allows).
3. When the rod arrives, run a nut along its full length and measure its diameter → finalize bearing sleeve ID and frame length.
4. Model the pump in Fusion 360/Onshape; print fit-test pieces (sleeve, nut pocket, syringe clamp) before the full frame.
5. Bench extrusion tests: fixed tip, paper slid underneath; find tip size, speed, retraction. Log flow (extrude 60 s, weigh).
6. Then decide bench + short tube vs wrist mount, and design the tool plate with a floating nozzle.

## Open questions

_Mechanical design choices are listed in [08-current-design.md](08-current-design.md)._

- Is the 28BYJ-48 actually dead?
- STS3215 variant on the arm (7.4 V vs 12 V)? Sets the torque budget.
- Actual plunger force needed for the chosen cones and tips.
- Final tool mass and center of mass on the wrist (target ≤150 g).
- Cutoff method: retraction alone, or add a pinch valve?
- Software: IK from the SO-101 URDF and a path-following loop (LeRobot doesn't do exact paths); pump command protocol (PUSH / PULL / STOP over serial).
- Hand-surface height compensation and safety (e-stop, stall detection) before any skin testing.

## Benchmarks to record (fill in as measured)

| Metric | Target | Measured |
|---|---|---|
| Plunger force available | ≥ required for 18G | — |
| Flow rate range | 0.05–0.5 mL/min | — |
| Line width (18G / 20G / 22G) | 0.5–1 mm | — |
| Start delay after PUSH | minimal | — |
| Ooze after STOP (with/without retraction) | none | — |
| Pump module mass with paste | ≤150 g | est. 80–110 g |
