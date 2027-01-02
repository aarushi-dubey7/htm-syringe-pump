# Open Questions & Next Steps

_Updated late Jan 1, 2027, for the [CoreXY + rolling cradle](09-corexy-cradle-design.md). The dispenser is now a 5 mL syringe with no tap, see [day 4](../Build%20Logs/Day-work/day4.md). The steps below replace the earlier list, which is kept in [09](09-corexy-cradle-design.md#jan-1-2027-update)._

## Next steps

1. Set the box size. The upright pump is 206 mm tall and does not fit a small box. Sizes asked about so far: 7.5 x 10 in, then 7.5 wide x 14 long x 7 high. Try them as a cardboard box first. See [09](09-corexy-cradle-design.md#late-jan-1-update).
2. Choose a small box (Bowden layout, pump outside) or full bridal coverage. See [10, section 7](10-design-evolution.md#7-a-smaller-box-being-decided).
3. Hand test a 5 mL syringe pull-back. Use a short test strip for each filling. Check for sticking, because a late pull-back cancels the gain over a tap. See [direct-syringe](dispenser-sim/direct-syringe/README.md).
4. Confirm the controller boards. The recommended choice is a FYSETC E4 running FluidNC, with a Pico. Not chosen, and nothing is bought.
5. Set the budget. About $478 for the machine plus about $35 for the syringe unit, before tax and shipping. A cheaper version without the dispenser is about $427 to $439. Not decided. Pick a cost option before buying anything. See [Late Jan 1 update](09-corexy-cradle-design.md#late-jan-1-update).
6. Film a resting hand from above for 3 minutes beside a ruler.
7. Measure the real 5 mL syringe before printing. The sizes in the direct-syringe folder are typical ones.
8. Measure henna stiffness, the biggest unknown. Push real henna through an 18G tip with the syringe standing on a kitchen scale, to replace the guessed paste values.
9. Bench test the relay (four tests) before any hand goes in.

## Open questions

- Box size, and whether the pump can sit outside the box.
- Small box with a pump outside, or full bridal coverage? The small box is simulated at 43 to 45% of the hand, against 85 to 87%.
- Which camera sees the whole hand?
- Does the plunger stick, and does the pull-back land in time on a real syringe?
- Is the overload trip near 34 to 36 N, and does normal pushing stay well below it?
- How long does real henna take to start and stop flowing?
- How much does a loaded cradle sag and twist?
- Can the fingertips (43% reached) and hand edges (62%) be improved, or should designs avoid them?
- Who will do the safety check before the machine touches anyone's skin?
- Replaced: "Can the old printer's board and motors all be reused?" The LK4 is no longer used, so its motors, board, bars, wheels and switches must be replaced.
- What is causing the SO-ARM101 teleop or voltage issue? It no longer blocks the machine.

## Benchmarks to record (fill in as measured)

| Metric | Target | Measured |
|---|---|---|
| Plunger force available | ≥ required for 18G | — |
| Flow rate range | 0.05–0.5 mL/min | — |
| Line width (18G / 20G / 22G) | 0.5–1 mm | — |
| Start delay after PUSH | minimal | — |
| Ooze after STOP (with/without retraction) | none | — |
| Pull-back tail with no tap | as small as possible | — (0.04 mm simulated) |
| LK4 nozzle wobble | as small as possible | — (LK4 no longer used, row kept) |
| Repeatability, same drawing twice | ≤0.5 mm | — (0.45 mm simulated) |
