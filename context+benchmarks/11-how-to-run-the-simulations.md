# How to Run the Simulations

_Last updated: late Jan 1, 2027. Add a row or section here when a new simulation is added or an old one changes._

**Everything here is simulated.** Nothing has been measured or tested on real henna yet. The [limits](#what-is-still-a-guess) section lists what is guessed.

## What has been simulated

| Set | What it answers | Code | Results |
|---|---|---|---|
| Dispenser round 1 | How 14 syringe, air, roller, auger, peristaltic and water-pushed ideas compare. Superseded | [dispenser-sim/sim.py](dispenser-sim/sim.py) | No results file is in the repo. Rerun to get numbers |
| Dispenser round 2 | How 13 syringe-valve, cone, rotor and buzzing-tip ideas compare. Superseded by round 3 | [dispenser-sim/sim2.py](dispenser-sim/sim2.py) | Saved round 2 output in [v3/results](dispenser-sim/v3/results/). No round 1 output is saved |
| Dispenser round 3 | How three dispenser designs fitted to the CoreXY + cradle compare, with thick and thin henna and priming time. Replaces rounds 1 and 2 | [dispenser-sim/v3](dispenser-sim/v3/README.md), `sim3.py` | [DESIGNS.md](dispenser-sim/v3/DESIGNS.md) and [v3/results](dispenser-sim/v3/results/). Simulated, not measured |
| Hand-following interval | How often the camera must look at the hand to keep neighbouring lines close enough | [software/look_interval.py](software/look_interval.py) | The hand-following table in [12](12-software-plan.md) |
| Machine comparison | Six machine types, and how worn or tightened wheels change the winner | [machine-sim/simulation/accuracy](machine-sim/simulation/accuracy), [fair](machine-sim/simulation/fair), [reach](machine-sim/simulation/reach) | [09](09-corexy-cradle-design.md), [10](10-design-evolution.md), and each folder's `report.md` |
| CoreXY + cradle tests | Repeatability, fixes, precision, coverage, collisions and electronics timing for the chosen machine | [machine-sim/simulation/adeep](machine-sim/simulation/adeep), [afix](machine-sim/simulation/afix), [bridal](machine-sim/simulation/bridal) | [09](09-corexy-cradle-design.md) and each folder's `report.md` |

## Quick start for the dispenser simulation

Round 3 is the main dispenser simulation. Its steps, output columns and limits are in [dispenser-sim/v3/README.md](dispenser-sim/v3/README.md). In short:

```
cd context+benchmarks/dispenser-sim/v3
python3 -m venv venv
venv/bin/pip install numpy numba scipy
venv/bin/python validate.py
venv/bin/python sim3.py 4 - 2
```

`validate.py` should match `results/val.txt` exactly. The `sim3.py` line should match the expected values in the v3 README. Round 3 was checked on Jan 1, 2027.

Rounds 1 and 2 are older. Their steps are in [dispenser-sim/README.md](dispenser-sim/README.md). In short:

```
cd context+benchmarks/dispenser-sim
python3 -m venv venv
venv/bin/pip install numpy numba
venv/bin/python sim2.py 20 'R1' 'A8' 'B8'
```

Lines can arrive in any order. Match each line by its name, then compare its normal list with the expected output in the dispenser README.

For the hand-following table in the software plan:

```
cd context+benchmarks/software
python3 look_interval.py
```

This needs only numpy, takes about 2 seconds, and uses seed 3.

## Choosing the 5 mL syringe

These scripts compared the no-tap syringe with the other feeds. They are in [dispenser-sim/](dispenser-sim/). The number is how many fillings to simulate, and matches the saved results where those are given. Results are in the [direct-syringe README](dispenser-sim/direct-syringe/README.md) and the [dispenser README](dispenser-sim/README.md#do-we-need-a-tap-at-all-2027-01-01).

| Script | Question | Command |
|---|---|---|
| [no_valve.py](dispenser-sim/no_valve.py) | Can henna be stopped by a pull-back alone, with a 220 mm tube, an 80 mm tube, or the syringe right above the tip? | `python3 no_valve.py 12` (add `PINCH=1` in front for the smaller pinch) |
| [no_valve_calibrated.py](dispenser-sim/no_valve_calibrated.py) | Same, after a test strip for each filling, with the pull-back 25% too small, right, and 25% too big | `python3 no_valve_calibrated.py 10` |
| [fair_tap.py](dispenser-sim/fair_tap.py) | Syringe right above the tip, with and without a tap, given the same number of test settings | `python3 fair_tap.py 12` and `python3 fair_tap.py 12 40` (the second number sets the henna below the tap) |
| [play_in_pump.py](dispenser-sim/play_in_pump.py) | How much play in the pump can no-tap drawing stand? | `python3 play_in_pump.py 16` |
| [sideways.py](dispenser-sim/sideways.py) | Syringe lying sideways, joined to the tip by a stiff bend or soft tube, against standing upright | `python3 sideways.py 12` |
| [bowden.py](dispenser-sim/bowden.py) | Syringe and motor at the side, with a long PTFE tube, with or without a tap at the nozzle | `python3 bowden.py 6` |
| [bowden_valve.py](dispenser-sim/bowden_valve.py) | Upright pump against a 400 mm tube with a pull-back valve at the nozzle | `python3 bowden_valve.py 20` |
| [tube_lag.py](dispenser-sim/tube_lag.py) | Start and stop lag at the tip, for a 300 mm x 3 mm tube with a pull-back valve | `python3 tube_lag.py 24` |

Run every command from `context+benchmarks/dispenser-sim`, with a Python that has numpy and numba. The scripts import `sim2.py` from their own folder, so keep the folder layout. They use 4 processes, and they use the paste and error model from [sim2.py](dispenser-sim/sim2.py).

**Checked on Jan 2, 2027:** all eight were run again on Linux with these commands. The results given in the two READMEs came out the same. Each run took between half a minute and two minutes on 4 cores, except `no_valve_calibrated.py`, which took about 3 minutes.

What to look for:

- `fair_tap.py 12`: tail 0.04 mm with no tap and 0.97 mm with a tap. `fair_tap.py 12 40`: 1.59 mm with a tap.
- `fair_tap.py` also makes the pull-back late: 0.1 s gives a 0.53 mm tail, 0.2 s gives 1.09 mm, 0.3 s gives 1.62 mm.
- `bowden_valve.py 20`: typical error 0.28 upright and 0.71 with the tube, using a test strip. With one fixed setting the typical errors are 0.75 and 0.73, but the worst upright filling is 51.8 against 1.44. So the chosen design depends on the test strip.
- `tube_lag.py 24`: with no timing correction, lines start about 40 ms late and stop about 65 ms late.

These only show that the code repeats itself. Real henna has not been tested.

## Machine simulations

All machine studies are in [machine-sim/](machine-sim/). The run order, seeds and checks are in [machine-sim/RUN.md](machine-sim/RUN.md). Each study folder has a `report.md` that labels its numbers as calculated, sourced or assumed.

### What each study answers

The reports name the six machines by letter:

| Letter | Machine |
|---|---|
| A | CoreXY frame + rolling cradle (chosen) |
| A2 | The improved version of A, with the leaning nozzle and pinch valve |
| B | Delta (three arms) with a tilting nozzle |
| C | SCARA (flat swinging arm) with a bent, spinning nozzle |
| D | Ring that orbits the hand |
| E | SO-ARM101 robot arm |
| F | Six legs on two slides |

"Preload" means tightening the printer wheels so they do not wobble. "P95" means 95% of results were at or below that number.

Folders are inside `machine-sim/simulation/`. Each headline is copied from that folder's `report.md`.

| # | Study | Folder and command | Headline from report.md |
|---|---|---|---|
| 1 | Six machines, edge accuracy | `accuracy`, `python sim.py` | **A leads with correction, B without**, across sizes and assumption extremes. |
| 2 | Six machines, worn and tightened wheels | `fair`, `python sim2.py` | **B leads with worn wheels. A leads with preload.** |
| 3 | Six machines, skin reached | `reach`, `python reach.py` | **D reaches the most skin in one session. E reaches the most across two sessions and has the best chance of costing under $150.** |
| 4 | Simpler separate check of accuracy | `mine`, `python mysim.py ABCDEF` | No report.md. Printed output only |
| 5 | CoreXY + cradle, wheel play in depth | `adeep`, `python adeep.py` | **As modelled, A fails the 0.5 mm target.** |
| 6 | CoreXY + cradle, fixes compared | `afix`, `python afix.py` | **Preload all head and rail wheels.** This single change passed on every hand size in 509 of 512 simulated builds (99.4%). |
| 7 | Improved machine, precision | `bridal/prec2`, `python prec2.py` | A2 repeats within 0.5 mm. The drawn edges still miss that target. |
| 8 | Improved machine, full patterns and collisions | `bridal/audit2`, `python audit2.py` | **Do not rely on straight withdrawal across the whole joint range.** All six planned patterns cleared. |
| 9 | Bridal detail: lines, gaps, paste flow | `bridal/detail`, `python detail.py` | **Enough thrust, unproven stops.** Try a 0.50 mm tip at 6 mm/s, air-free, with the pinch valve primed. |
| 10 | Separate check of neighbouring lines | `bridal/mine2`, `python rel.py` | No report.md. See `rel-rerun.txt` |
| 11 | Coverage of the corrected shape | `bridal/machine-v3`, `python three.py` | No report.md. See `three-rerun.txt` |
| 12 | Corrected shape, collisions on a drawing path | `bridal/machine-v3`, `python pathtest.py medium` (or small, large) | No report.md. Printed output only |
| 13 | Heavier head retest | `bridal/prec3`, `python prec3.py` | **Keep the pump on the head, use the 15 mm valve position and keep live tracking.** The 50 mm tube more than doubles line-end P95. |
| 14 | Retest with the shape as drawn | `bridal`, `python prec3/make_drawn_shape.py`, then `python prec3/drive3.py prec3_4.5` (and `_12`, `_16`) | No headline copied. See `prec3/drawn-shape.md` |
| 15 | Electronics timing | `bridal/electronics`, `python sim.py` | **Choose (c), one ESP32.** It gives CoreXY, pump and valve one clock. |

### Setup

From the `machine-sim` folder, with Python 3.13:

```
python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Run each command inside its named folder, using the venv's Python by its path. For example, from `simulation/bridal/mine2`, use `../../../.venv/bin/python rel.py`. Scripts read `../params.json` and import files from their own folder, so keep the folder layout.

**Warning: the main scripts overwrite `results.json` and `chart.png`.** Work on a copy if you want to compare with the published numbers. Most scripts use several processor cores.

### Quick check

1. Go to `simulation/bridal/mine2`.
2. Run `../../../.venv/bin/python rel.py`.
3. Compare the printed output with `rel-rerun.txt`.

In a fresh Linux setup with `requirements.txt`, this matched exactly.

### Gaps

- **The numba version was not recorded** when the runs were made. `requirements.txt` lists 0.68.1. Treat that as likely, not confirmed.
- **Scripts behind the final 3D model's coverage were not kept.** These are the 80% and 89% figures for a medium hand. The stress tests were run in the 3D design tool, not in this code.
- **Some original printed output is gone:** studies 4, 10, 11 and 12. Studies 10 and 11 were rerun and saved as `rel-rerun.txt` and `three-rerun.txt`.
- **`fair/test_sim.py` shows 2 errors.** [RUN.md](machine-sim/RUN.md) explains that these are expected. `test_sim2.py` in the same folder passes.
- **Checks on a fresh setup (Jan 1, 2027):** every test file that RUN.md lists passed, each in under 60 seconds. `three.py` matched `three-rerun.txt` closely but not exactly, by up to 2 percentage points in some hand areas. Small differences between computers are normal. The long main scripts were not rerun.

## How a result is checked

- **Rerun with the same seed and settings.** The seeds are fixed in the code. The same command should give the same numbers. For the dispenser, compare with the expected output in the dispenser README.
- **Change one setting at a time.** For example, change only `PINCH`, and see which numbers move. Do not change several at once.
- **Get a separate check.** A reviewer who did not write the code should read it. A second AI model can also check the math. [10](10-design-evolution.md) describes how the project splits this work.

## How to record a new benchmark

Add one row for each run. Keep the row even if the result is bad.

| Date | Commit | Command | Settings changed | Result | Simulated or measured |
|---|---|---|---|---|---|
| YYYY-MM-DD | short commit id | the exact command you ran | none, or NAME=value | the numbers, with units | Simulated |

## What is still a guess

- **Paste values are assumptions.** Yield stress, consistency, flow index, air, tube stiffness and the other ranges in the dispenser code are chosen, not measured. See the settings table in the [dispenser README](dispenser-sim/README.md#settings).
- **Nothing has been measured on real henna yet.** No number here comes from a real line, a real tube or a real hand.
- **Machine numbers depend on guesses.** The CoreXY results in [09](09-corexy-cradle-design.md) use guessed values for wheel wobble, hand movement and henna delay. `machine-sim/simulation/params.json` gives each fault value with its source, or the word "assumed".
- **Dispenser rounds 1 and 2 are superseded.** They used guessed paste values over a narrower range. Round 3, in [v3/](dispenser-sim/v3/README.md), replaces them. Henna stiffness is the least known input and matters most.
