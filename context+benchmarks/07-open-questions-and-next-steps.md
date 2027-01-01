# Open Questions & Next Steps

_Updated Jan 1, 2027, for the [CoreXY + rolling cradle](09-corexy-cradle-design.md). Dispenser options were simulated on Jan 1, see [day 4](../Build%20Logs/Day-work/day4.md)._

## Next steps

1. Pick a cost option, because the parts list came out at about $246 to $324 against a $200 cap. See [Cost](09-corexy-cradle-design.md#cost).
2. Pick a henna dispenser. Three options are shortlisted (syringe on the lift with a turning tap, the same with a pull-back valve, and a whole cone squeezed by water), and none is chosen yet. A third version of the simulation is in progress and may change the order. To rerun the first two, see [how to run the simulations](11-how-to-run-the-simulations.md). The biggest unknown is how much paste the valve moves when it shuts.
3. Check the label on the LK4's control board, so the wiring can be confirmed.
4. Measure how much the LK4's nozzle wobbles, with nothing taken apart.
5. Run each LK4 motor from the printer's screen and note any that skip or grind.
6. Push real henna through an 18G tip with the syringe standing on a kitchen scale, to replace the guessed paste values.
7. Buy parts only after the cost option is picked.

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
