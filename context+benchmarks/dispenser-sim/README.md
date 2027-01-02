# Dispenser simulation

This folder has a computer model of a henna dispenser. It does not control any hardware. It runs on a laptop.

**Everything here is simulated.** Nothing has been measured or tested on real henna. Many inputs are guesses. The [limits](#limits) section lists them.

**Round 3 replaces these.** Round 3 is in [v3/](v3/README.md), with its own [design notes](v3/DESIGNS.md). Rounds 1 and 2 used guessed paste values over a narrower range. Use them only to see how the early comparison was made. Saved output for round 2 is in [v3/results](v3/results/) (`round-2.txt` and `rounds-1-2-res.json`). No saved round 1 output is in the repo.

For the project-wide overview, see [11-how-to-run-the-simulations.md](../11-how-to-run-the-simulations.md).

## What it answers

For each dispenser design, the model asks:

- Does the line start and stop where the stroke starts and stops?
- How much henna drips out between strokes?
- Does the line keep the same width, or does it swell and thin?
- How much pressure builds up in the syringe?

The answers are combined into one score. **Lower is better.**

## How it works in plain words

The model treats the dispenser as parts joined in a row:

1. **Syringe.** A plunger pushes henna. Pressure builds up when it pushes.
2. **Tube.** The model splits the tube into 6 short pieces.
3. **Valve.** A part that shuts the tube near the tip at the end of each line. The code has three kinds: a **pinch** (squeezes the tube), a **tap** (a turning plug) and a **pull-back pin** (pulls henna back as it shuts).
4. **Tip.** A small chamber and a nozzle 0.5 mm wide and 5 mm long.

Each part can store some henna, a bit like a sponge. The code calls this **compliance**: how much henna a part takes in for each kPa of push. kPa means kilopascal. Normal air pressure is about 101.3 kPa, and the code uses that as its zero point. A soft part has high compliance. Stored henna keeps flowing for a moment after the plunger stops, so the line can run on a little.

**Paste flow.** The henna is modeled with the Herschel-Bulkley rule for thick, paste-like fluids. It uses three numbers:

- **Yield stress** (kPa): the push needed before the paste starts to move.
- **Consistency K** (kPa times seconds to the power n): how stiff the paste is once it moves.
- **Flow index n**: below 1 means the paste gets thinner the harder it is pushed.

**Time steps.** The model moves forward in small steps of time, 0.4 ms by default. At each step it updates the pressure in every part and the flow between neighbors.

**One run.**

- A 10 s purge runs first. The valve is open and the pump runs before the first stroke.
- There are 12 strokes. Each is a random line 6 to 40 mm long, drawn at 6 mm/s.
- Gaps between strokes are random, 0.8 to 2 s. After the 8th stroke there is a 25 s pause.
- The first 3 strokes run but are **not scored**. The other 9 are scored.

**Calibration (the same for every design).** Before the random runs, each design gets a timing search. It tries each combination of:

- **lead**: how many seconds early the pump starts, 0 to 0.7 s
- **lag**: how many seconds early the pump stops, 0 to 0.4 s
- **suck-back** (designs with no valve only): how much henna is pulled back after each stroke. The list of values is in `tune()` in each script.

The search uses one nominal paste with no random changes, and one fixed stroke pattern (seed 1). The combination with the lowest score is kept. The target is Q0 = 1.13 uL/s, which is 6 mm/s times the bead area of 0.19 mm². The bead is modeled as 0.6 mm wide and 0.4 mm high. (uL means microlitre, and 1 uL is 1 cubic mm.)

In every run, the starting pressures are set so that the paste, before drift, would already flow at the target rate. So the start is at the right flow, and any drift shows up as error.

**Random runs.** Each design then runs Ns times, where Ns is the first number you type. Each run draws random paste and hardware settings (see [settings](#settings)) and uses the calibrated timing. The random numbers come from fixed seeds, so the same command gives the same numbers.

There are three modes:

| Mode | What changes | Runs |
|---|---|---|
| normal | Random settings, as above | Ns |
| bubble | Air in the syringe is set to 400 uL for every design | Ns // 2 (half, rounded down) |
| thick | Yield stress 0.28 kPa and consistency 0.11. Drift still applies on top | Ns // 2 |

## Setup

You need Python 3, numpy and numba. These were tested on Linux with 4 cores, using Python 3.13.18, numpy 2.5.5 and numba 0.68.1. Other versions, Windows and macOS were not tested.

Run these from this folder:

```
python3 -m venv venv
venv/bin/pip install numpy numba
```

`capacity.py` needs only numpy, which the same environment already has. matplotlib is not needed. The `venv` folder is created inside this folder. Do not commit it.

## Commands

Run every command from this folder, using the python inside the environment.

| Command | What it does |
|---|---|
| `venv/bin/python sim2.py 20 'R1' 'A8' 'B8'` | Round 2, normal mode, 20 runs, only designs whose name contains R1, A8 or B8. Took 15 seconds on the test machine, including the first numba compile. |
| `venv/bin/python sim2.py 20` | Round 2, all 13 designs. Also writes `res2.json` in the current folder. Not timed for this page. |
| `venv/bin/python sim.py 20 'Today'` | Round 1, only designs whose name contains "Today". Run on the test machine on Jan 1, 2027: 12 seconds. See expected output. |
| `venv/bin/python sim.py 20` | Round 1, all 14 designs. Also writes `res.json` in the current folder. Not run for this page. |
| `venv/bin/python capacity.py` | Prints how far one fill goes. Needs only numpy. |
| `BRANDS=1 venv/bin/python sim2.py 20` | Runs the thickness test instead of the normal mode (see [environment variables](#environment-variables)). |

The text after the first number is a list of name pieces. A design runs if its name contains any of them. Matching is case-sensitive. Short pieces match many designs, so `'D'` matches several.

`retune.py` does not run. See [what each script is for](#what-each-script-is-for).

## Output

Each design prints one line when it finishes. Designs run side by side, so the lines can come in any order. Match lines by name.

Each line has seven parts, separated by ` | `:

1. The design name.
2. `tuned`: the best timing found. It has `lead` and `lag` (seconds), `dv` (uL of suck-back, only for designs with no valve) and `Pair`. `Pair` is always 0 and the code does not use it.
3. `settle50` (seconds): the median of a "stored henna" number. It is the henna held by the syringe, the air and the tube at the starting pressures, divided by the target flow. The result is how many seconds of flow that stored henna equals. The code does not explain it further. It is calculated from 300 random paste settings (seed 7). Air and auger designs show 0.
4. `settle95` (seconds): the 95th percentile of the same number.
5. The **normal** list (12 values, below).
6. The **bubble** list (12 values, same order).
7. The **thick** list (12 values, same order).

Each list has these 12 values, in this order:

| # | Name | Units | What it means |
|---|---|---|---|
| 1 | start95 | mm of line | 95th percentile of the size of the start error. Start error is how far the line starts from the stroke start. Later is positive. The size is the absolute value. |
| 2 | end95 | mm of line | 95th percentile of the size of the end error. End error is how far the line runs past the stroke end. Later is positive. |
| 3 | blob95 | mm of line | 95th percentile of the henna that drips out between strokes, after the stroke. It is the volume divided by the bead area. |
| 4 | width95 | mm | 95th percentile of the size of the width error. Width error is (flow divided by target flow, minus 1) × 0.6 mm. It estimates how much wider or thinner the line is than 0.6 mm. It is measured in the middle of each stroke. |
| 5 | start50 | mm of line | Median size of the start error. |
| 6 | end50 | mm of line | Median size of the end error. |
| 7 | pk50 | kPa | Median of the highest syringe pressure in each run. |
| 8 | pk95 | kPa | 95th percentile of the same highest pressure. |
| 9 | bad | runs | Number of runs thrown out because the flow had a NaN or infinite value. |
| 10 | seeds | mm (score) | Median score of the runs from each of the three random streams (seeds 7, 8 and 9). This is not a list of seed numbers. |
| 11 | score | mm (score) | Median score of all runs. Lower is better. |
| 12 | p95 | mm (score) | 95th percentile score of all runs. |

The score is 0.5 times the RMS of blob, plus RMS of start, plus RMS of end, plus 2 times the RMS of width. RMS means root mean square. The code gives the score no unit. It is a weighted sum of mm values, so mm is the natural unit. If a line never reaches half the target flow, the code uses a fixed fallback value. See `metrics()` in the script.

## Settings

### Fixed constants (from sim2.py)

sim.py uses the same values, except that it does not read SPEED or DT. Its drawing speed is fixed at 6 mm/s and its time step at 4e-4 s.

| Name | Value | Units | Meaning |
|---|---|---|---|
| V | 6 (SPEED) | mm/s | Drawing speed |
| AREA | 0.6 × 0.4 × π/4 = 0.188 | mm² | Bead cross-section |
| Q0 | V × AREA = 1.131 | uL/s | Target flow |
| P0 | 101.3 | kPa | Normal air pressure, the zero point |
| NT | 6 | pieces | Tube pieces in the model |
| bore | 14.5 (4.7 for design C) | mm | Syringe barrel diameter |
| d | 2.0 (3.0 for some designs) | mm | Tube inside diameter |
| R tip | 0.25 | mm | Nozzle radius (0.5 mm wide) |
| L tip | 5 | mm | Nozzle length |
| pin | 1.0 default; 2.0 tap designs; 1.6 pull-back designs | mm | Bore of the valve's pinched section |
| ct | 0.008 default | uL/kPa | Tip compliance, before the extras below |
| Valve close time | 0.06 default; 0.15 tap; 0.10 pull-back; 0.05 buzzing tip | s | How long the valve takes to shut |
| Purge | 10 | s | Time before the first stroke |
| Strokes | 12 (first 3 not scored) | count | Strokes per run |
| Stroke length | 6 to 40 | mm | Random, per stroke |
| Gap between strokes | 0.8 to 2, and 25 after stroke 8 | s | Random, per stroke |
| Head wobble | period 3.7 | s | Slow back-and-forth on the tube. Size is `wob` times tube volume |
| Sample interval | 10 | ms | How often the flow is recorded |
| Time step DT | 4e-4 (0.4 ms) | s | Step size for runs. See DT below |

The valve's pinch volume is `PINCH × vdisp × (pin/2)²`, in uL. With `pin` = 1 mm and `PINCH` = 1, this is 0.25 uL.

The air volume in the syringe is multiplied by the design's air factor (`va`). In the bubble mode the code sets the air so that the final air volume is 400 uL.

### Random settings (nominal and sample)

`nominal()` gives the middle values, used in calibration. `sample()` draws each random run. `exp(Normal(0, s))` means a value with median 1 and random spread s.

| Name | Nominal | Random draw | Units | Meaning |
|---|---|---|---|---|
| ty | 0.12 | 0.12 × f, f = exp(Normal(0, 0.45)) | kPa | Yield stress. f is one factor for the whole batch, thin to thick |
| K | 0.045 | 0.045 × f × exp(Normal(0, 0.15)) | kPa × s^n | Consistency |
| n | 0.40 | Uniform 0.30 to 0.50 | none | Flow index |
| drift | 1.0 | exp(Normal(0, 0.12)) | multiplier | Paste changes over a session. Multiplies ty and K |
| Vair | 60 | 60 × exp(Normal(0, 0.8)) | uL | Air in the syringe |
| Csyr | 1.0 | exp(Normal(0, 0.45)) | uL/kPa | Syringe compliance |
| lash | 0.10 | Uniform 0.03 to 0.20 | mm of plunger | Slack when the plunger reverses. Volume is lash × bore area (about 165 mm²), so about 5 to 33 uL |
| micro | 0.01 | Uniform 0.003 to 0.03 | none | Compliance factor for small gas bubbles. The code has no comment on it; this is a reading of the formula |
| Es | 3000 | Uniform 2000 to 4500 | kPa | Stiffness of the silicone tube |
| reg | 1.0 | Normal(1, 0.03) | multiplier | Scale on the set air pressure for air and auger designs |
| tipL | 5.0 | not sampled | mm | Tip nozzle length |
| cone | 8 | 8 × exp(Normal(0, 0.4)) | uL/kPa | Compliance of the cone rollers |
| vdisp | 1.0 | exp(Normal(0, 0.3)) | multiplier | Scale on the volume a valve moves |
| coneerr | 1.0 | Normal(1, 0.08) | multiplier | Flow error of the cone rollers and rotor |
| leak | 1.0 | exp(Normal(0, 0.5)) | multiplier | Scale on leak, for the auger and buzzing tip |
| wob | 0.001 | Uniform 0 to 0.002 | fraction of tube volume | Head wobble size |

## Environment variables

The script reads these when it starts. Set them in front of the command, for example `SPEED=5 venv/bin/python sim2.py 20 'R1'`. Any change moves the numbers away from the expected output below.

| Variable | Default | Read by | What it does |
|---|---|---|---|
| PINCH | 4 | sim.py and sim2.py | Scales the volume a pinch valve moves. Volume is PINCH × vdisp × (pin/2)² uL. In sim2.py only the pinch designs (R1, R8, R2) use it. Tap and pull-back designs use TAP and PULL instead. |
| SPEED | 6 | sim2.py only | Drawing speed in mm/s. Changes the target flow, the stroke timing and the unit conversions. |
| DEAD | 40 | sim2.py only | Extra tip compliance for designs with a valve. It adds 0.0008 × DEAD + DEAD × micro / P0. Higher means a softer tip. The code does not state the unit. |
| TAP | 1 | sim2.py only | Scales the volume moved by tap designs (A, A8, C, D, D2). Base is 0.05 uL × vdisp. |
| PULL | 1 | sim2.py only | Scales the suck-back of the pull-back designs (B, B8, DB). Base is 0.5 uL × vdisp. |
| ROTOR | 1 | sim2.py only | Scales the pulse and the gain term of the rotor design (E). |
| DT | 0.0004 | sim2.py only | Time step in seconds for the random runs and BRANDS. The timing search always uses 0.0004. |
| BRANDS | not set | sim2.py only | If this variable is set to any text, the script runs the thickness test instead of the normal mode. Even `BRANDS=0` turns it on. |

**BRANDS.** The thickness test runs five paste thicknesses, from 0.35 to 2.6 times the nominal, each with its own flow index. For each thickness it runs twice: once with the timing fixed from the nominal paste, and once with the timing searched again for that thickness. It prints the median start, the median and 95th percentile blob, the 95th percentile width and the 95th percentile peak pressure. It writes no file.

## Random seeds

| Used for | Seed |
|---|---|
| Timing search stroke pattern (calibration) | 1 |
| Random-run stroke pattern | 2 |
| Random paste and hardware draws, three streams (run number mod 3) | 7, 8, 9 |
| Stored-henna settle numbers (300 draws) | 7 |
| BRANDS thickness test | 5 |
| capacity.py | 3 (100,000 draws) |
| retune.py | 1000 to 1011 |

The seeds are fixed, so the same command on the same setup gives the same numbers. A different numpy version can produce different random draws. Check your versions against the ones above.

## What each script is for

| Script | What it is for | Status |
|---|---|---|
| [sim.py](sim.py) | Round 1. Compares 14 designs: syringe, air, cone rollers, auger, peristaltic and water-pushed ideas. Reads PINCH only. | Checked on the test machine for the "Today" design (see expected output). Full run not timed |
| [sim2.py](sim2.py) | Round 2. Compares 13 designs: syringe with tap or pull-back valve, cone squeezed by water, rotor, and buzzing tip. Reads all the variables above. | Checked on the test machine for designs A8 and B8 (see expected output) |
| [capacity.py](capacity.py) | How far one fill goes: line length, hand sides per fill, tube waste and bubble size. Uses guessed hand sizes and coverage. | Checked on the test machine |
| [retune.py](retune.py) | Tests whether setting the timing again for each session helps. | **Retired.** It does not run. It raises `KeyError: 'Cartridge, 150 mm tube'` because sim.py no longer has design names like that. The names were changed in sim.py. |

## Limits

- Nothing is measured. Every number comes from the model and the ranges above.
- The model is one-dimensional. It is a row of parts, not a 3D shape. Real tubes bend.
- A bubble is only extra air volume. Its position and movement are not modeled.
- Timing is calibrated on one nominal paste and one stroke pattern. Then it is used on random paste.
- The score is defined by the code. It is not a standard and not a measured bridal result.
- The worker pool is fixed at 4 processes (`Pool(4)`), even on a machine with fewer cores.
- Rounds 1 and 2 are superseded by round 3, in [v3/](v3/README.md).

## Expected output to check your setup

Run `venv/bin/python sim2.py 20 'R1' 'A8' 'B8'`. Lines can arrive in any order, so match each line by its name. Your line also starts with the name, the `tuned` timing, and `settle50` and `settle95`. Those were not recorded here, and the bubble and thick lists were not recorded either. Check only the normal lists below, in the 12-value order from the [output](#output) section. These were recorded on the test machine with 20 runs per design.

```
A8 normal: [0.18, 0.75, 2.98, 0.13, 0.07, 0.39, 51.63, 72.0, 0, [1.33, 1.16, 1.6], 1.29, 2.07]
B8 normal: [0.16, 0.21, 1.94, 0.12, 0.06, 0.09, 51.27, 71.51, 0, [0.87, 0.55, 0.74], 0.68, 1.28]
```

Values 1 to 3 are start95, end95 and blob95, in mm of line. Value 4 is width95, in mm. Values 5 and 6 are start50 and end50, in mm of line. Values 7 and 8 are pk50 and pk95, in kPa. Then come `bad`, the three seed medians, the score and p95.

Round 1 check, from `venv/bin/python sim.py 20 'Today'`, run on Jan 1, 2027 in 12 seconds. Normal list only:

```
Today normal: [21.6, 1.03, 2.15, 0.54, 2.47, 0.69, 134.95, 183.97, 0, [4.61, 3.51, 11.63], 4.69, 16.83]
```

Capacity check, from `venv/bin/python capacity.py` (these are the values it printed):

- 10 mL: line 47.7 m, 2.21 hours at 6 mm/s.
- Paste used per hand side, 5th, 50th and 95th percentile: 0.95, 1.77 and 3.05 mL.

## How many runs

The numbers come from random samples. With 20 runs per design, the 95th percentile values jump around. With 200 runs they are steadier. Evidence from normal mode:

| Design | Value | 20 runs | 200 runs |
|---|---|---|---|
| A8 | end95 (mm of line) | 0.75 | 2.09 |
| B8 | end95 (mm of line) | 0.21 | 0.27 |
| A8 | score | 1.29 | 1.31 |
| B8 | score | 0.68 | 0.72 |

Use 20 runs only to check your setup. Use 200 or more to compare designs. The run counts behind earlier written-up dispenser numbers were not recorded, so treat those numbers as unchecked.

## Do we need a tap at all? (2027-01-01)
- `no_valve.py` compares stopping the henna by only pulling the plunger back, with a 220 mm tube, an 80 mm tube, and the syringe right above the tip. `PINCH=1 python3 no_valve.py 12` runs a pinch that pushes out a quarter as much henna.
- `no_valve_calibrated.py 10` does the same after a short test strip for each filling, then makes the pull-back 25% too small and too big. Takes about 3 minutes.
- Result, middle values per filling: syringe right above the tip, no valve, tail about 0.1 mm. Turning tap 1.5 mm, pull-back pin 1.0 mm. With an 80 mm tube and no valve, 2.6 mm.
- Without the test strip, one fixed pull-back sucked air into the tip in about 4 of 12 fillings. Pull-back 25% too big did it in 4 to 6 of 10.
- Only 10 simulated fillings per design. Plunger sticking and henna drying are not included, and the thickness of the henna is a guess. Codex checked it afterwards, see the correction below.
- **Correction after a Codex review:** the 1.5 mm for the tap above is unfair, because that tap had an 80 mm soft tube and the no-tap syringe had none. `fair_tap.py 12` and `fair_tap.py 12 40` put both right above the tip with the same syringe and a similar number of test settings. Tails: no tap 0.04 mm, tap 1.0 to 1.6 mm depending on how much henna sits below it.
- **Plunger sticking can cancel the gain.** If the pull-back arrives 0.1 s later than in the test strip the no-tap tail is 0.5 mm, at 0.2 s it is 1.1 mm, and at 0.3 s it is 1.6 mm. These delays are made up, so a hand test matters more than these numbers.
