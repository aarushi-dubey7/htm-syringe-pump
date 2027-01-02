# Open Questions & Next Steps

_Updated Jan 1, 2027, for the [CoreXY + rolling cradle](09-corexy-cradle-design.md). Dispenser round 3 and the CAD pack were finished on Jan 1, see [day 4](../Build%20Logs/Day-work/day4.md)._

## Next steps

1. Pick a cost option. The full machine is about $437 to $475, over the $200 cap. Suggested: buy in stages, starting with a $122 henna test. See [Jan 1 update](09-corexy-cradle-design.md#jan-1-2027-update).
2. Confirm the dispenser. Round 3 recommends a 10 cc barrel with a turning tap, not confirmed. Confirm the syringe and the turning tap. See [round 3](dispenser-sim/v3/DESIGNS.md).
3. Measure henna stiffness, the biggest unknown. Push real henna through an 18G tip with the syringe standing on a kitchen scale, to replace the guessed paste values.
4. Measure the old printer. The CAD sizes marked "Measure first" depend on it. Check the label on the LK4's control board, and measure how much its nozzle wobbles, with nothing taken apart. See [cad-pack](cad-pack/README.md).
5. Run each LK4 motor from the printer's screen and note any that skip or grind.
6. Bench test the relay (four tests) and the tap before any hand goes in.
7. Find out the phone model, and whether a spare laptop can run Linux. The software plan needs Linux for Klipper.
8. Film a resting hand from above for 3 minutes beside a ruler.
9. Review the software plan, which is a draft.
10. Buy parts only after the cost option is picked.

## Open questions

- How long does real henna take to start and stop flowing?
- How much does a loaded cradle sag and twist?
- Can the old printer's board and motors all be reused? The plan uses one of its motors for the pump, in place of the 28BYJ-48.
- Can the fingertips (43% reached) and hand edges (62%) be improved, or should designs avoid them?
- Who will do the safety check before the machine touches anyone's skin?
- What is causing the SO-ARM101 teleop or voltage issue? It no longer blocks the machine.

## Benchmarks to record (fill in as measured)

| Metric | Target | Measured |
|---|---|---|
| Plunger force available | ≥ required for 18G | — |
| Flow rate range | 0.05–0.5 mL/min | — |
| Line width (18G / 20G / 22G) | 0.5–1 mm | — |
| Start delay after PUSH | minimal | — |
| Ooze after STOP (with/without retraction) | none | — |
| LK4 nozzle wobble | as small as possible | — |
| Repeatability, same drawing twice | ≤0.5 mm | — (0.45 mm simulated) |
