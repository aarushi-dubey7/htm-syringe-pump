# Dispenser simulation, round 3

This folder has round 3 of the henna dispenser simulation. Round 3 replaces rounds 1 and 2 in the parent folder. It is a computer model only. It does not control any hardware.

**Everything here is simulated.** Nothing has been measured on real henna. Henna stiffness is an unmeasured guess, and it matters most ([results/sens.txt](results/sens.txt)).

Read [DESIGNS.md](DESIGNS.md) first. It describes the three designs, the results and the limits.

For the project-wide overview, see [11-how-to-run-the-simulations.md](../../11-how-to-run-the-simulations.md).

## Files

| File | What it does |
|---|---|
| [sim3.py](sim3.py) | The main simulation. Runs the designs and prints one line per design for each henna setting. Writes `res3_<designs>.json` into the folder you run it from |
| [validate.py](validate.py) | Checks sim3.py against the pipe-flow formula, a second solver, smaller time steps and published paste data. Output is in [results/val.txt](results/val.txt) |
| [opts.py](opts.py) | Side test on the starting dot: pull-back amounts and early starts, 12 runs per row. Output is in [results/opts.txt](results/opts.txt) |
| [sens.py](sens.py) | Shows which unknown moves the results most. Output is in [results/sens.txt](results/sens.txt) |
| [cad/](cad/) | Part files for the three designs (`d1`, `d2`, `d3`), and `cad/generator/`, the scripts that made the parts |
| [three-designs.png](three-designs.png) | Picture of the three designs |
| [results/](results/) | Saved output. `res3.txt` and `res3_0123.json` are the round 3 tables. `round-2.txt` and `rounds-1-2-res.json` are round 2 only. No saved round 1 output is in the repo |

## Setup

You need Python 3 with numpy, numba and scipy. Checked on Linux with Python 3.13.18, numpy 2.5.5, numba 0.68.1 and scipy 1.18.1. Other versions and systems were not tested. DESIGNS.md lists numpy 2.5.3 for its earlier rerun. A different numpy can give different random draws.

Run these from this folder:

```
python3 -m venv venv
venv/bin/pip install numpy numba scipy
```

The `venv` folder is ignored by git.

## Quick checks

Run these to check your setup. Both were run on Jan 1, 2027.

1. `venv/bin/python validate.py` took about 12 seconds. Its output matched [results/val.txt](results/val.txt) exactly.
2. `venv/bin/python sim3.py 4 - 2` runs design 2 only, with 4 random runs. It took about 26 seconds. It first prints a header line, then one line for design 2. That line also starts with the design name and the tuned timing. Those were not recorded here, so check the values after them. Expected values:

```
start50=0.00 start95=0.00 sdot50=1.19 sdot95=1.37 edot50=0.80 edot95=0.81 bad=1.76 miss=0.00 w95=0.10 kPa50=57.31 kPa95=71.71 score=1.98 prime_s50=82.50 prime_s95=99.25 prime_mL95=0.25
```

## Full run

```
venv/bin/python sim3.py 30 -,0.35,2.6,5
```

This runs all three designs for each henna setting. DESIGNS.md says it takes about 20 minutes on 4 cores. It was not repeated on Jan 1, 2027. The saved tables are in [results/res3.txt](results/res3.txt).

## Arguments

| Argument | Meaning |
|---|---|
| First number | Random runs per design |
| Second, optional | Henna settings, separated by commas. `-` means random spread around the middle guess. A number is a fixed multiple of the middle guess, for example `0.35` or `2.6`. The default is `-` |
| Third, optional | Design numbers as one string, for example `0123` or `2`. The default is `0123` |

Each design is selected by the first character of its name. The output file is named after this third argument.

## Seeds

| Used for | Seed |
|---|---|
| Timing search stroke pattern | 1 |
| Random paste and hardware draws | 11 |
| Stroke patterns for the random runs | 100 to 129 |

The seeds are fixed, so the same command on the same setup gives the same numbers.

## What the output columns mean

Only what sim3.py shows in its code is listed here. Each line has the design name (first 46 characters), the tuned timing as `lead`, `lag`, `rel` and `pd`, then these values.

| Value | Meaning in the code |
|---|---|
| start50, start95 | Length of line missing at the start, in mm: median and 95th percentile |
| sdot50, sdot95 | Width of the dot at the start of a line, in mm (the line is 0.6 mm wide) |
| edot50, edot95 | Width of the dot at the end of a line, in mm |
| bad, miss | Percent of line length that is more than 20% off the right flow (`bad`), or below 30% of it (`miss`) |
| w95 | 95th percentile of the line width error, in mm |
| kPa50, kPa95 | Median and 95th percentile of the highest pressure in each run, in kPa |
| score | Mean score over the runs. Lower is better |
| prime_s50, prime_s95 | Median and 95th percentile of the priming time, in seconds (`t4 + t1`) |
| prime_mL95 | 95th percentile of the priming volume in mL, calculated as `(4 x t4 + t1) x Q0 / 1000` |

The exact definitions of `start`, `sdot`, `edot`, `bad`, `miss` and `score` are in `metrics()` and `score()` in sim3.py.

## Limits

- Nothing is measured. Every number comes from the model and its assumed ranges.
- The sim3.py docstring mentions `calibrate.py`, a kitchen test for paste thickness. That file is not in the repo.
- The timing is tuned on one nominal paste and one stroke pattern (seed 1). It is then used on random pastes.
- The worker pool is fixed at 4 processes (`Pool(4)`), even on a machine with fewer cores.
- Running sim3.py writes a `res3_<designs>.json` file into the current folder.
