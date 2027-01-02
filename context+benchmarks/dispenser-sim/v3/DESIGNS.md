# Three dispensers fitted to the CoreXY + cradle machine (not built, not tested on real henna)

Shared by all three: the existing NEMA 17 syringe pump behind the beam is filled with water, not henna. Water goes through about 300 mm of 2 mm bore PTFE tube to a small henna pod clipped to the lift. Henna only travels through about 70 mm of soft tube, a bought luer-lock stopcock, and a 32 mm tapered tip with a 0.5 mm opening. An MG92B servo turns the stopcock (BD lists 0.05 to 0.35 N m to turn one; the MG92B stalls near 0.30 N m at 4.8 V, the MG90S near 0.18). The nozzle still leans 50 degrees each side about a pivot 62 mm above the tip.

| | 1. Barrel + pull-back tap | 2. Barrel + simple tap | 3. Whole cone + pull-back tap |
|---|---|---|---|
| Henna pod | 10 cc dispensing barrel, floating piston, water above it | same as 1 | uncut-down cone (135.4 x 22.5 x 16 mm) in a 2 L soda bottle preform full of water; nose cut and pushed on a printed tapered fitting |
| Valve | 3-way stopcock; third port has a rubber injection cap. A second servo presses the cap while drawing and lets go after the tap shuts, to draw henna back | 1-way stopcock | same as 1 |
| Weight on the lift (was about 225 g) | about 285 g | about 270 g | about 375 g with water |
| Lift travel (was -15 to 90 mm) | -15 to 62 mm | -15 to 62 mm | -15 to 70 mm, and the lid, phone and lid posts go up 50 mm with a skirt under the lid |

- The tip moved 6 mm forward so that the stopcock clears the pivot cap. The hand sits 6 mm further forward to match.
- The lift nut only pushes up. If the tip touches the hand, the lift's weight rests on it.
- The lift has a tab, and the motor shelf a hole, for a soft spring (about 1.7 N, no stiffer than 0.01 N/mm) that is meant to leave about 1 N on the tip. Not tested.
- A listed plastic stopcock is rated 29 psi (200 kPa). The pump's slip spring must let go at about 30 N (180 kPa), not the 45 to 50 N first drawn, and a switch should cut the pump when it slips. 200 psi stopcocks exist.
- The head parks on the left so that drips do not land on the electronics.
- Design 3's cap fittings seal from inside with O-rings. Pressure test them with water, behind a cover and with eye protection, before any use near a person.
- Known limit: with the nozzle leaned 50 degrees and the cradle rolled 50 degrees the same way, the tap servo can touch the cradle when the lift is under about 20 mm. That pose does not draw on skin, so software has to forbid it. A later check on the whole machine model raised this limit to 50 mm.

## Results (30 random runs per case, 0.6 mm lines at 6 mm/s, pump cut off at 180 kPa)

Share of line length more than 20% too wide or too thin / 95th percentile width of the dot at a line's start.

| Henna | 1 | 2 | 3 | Machine as first drawn (long soft tube + pinch valve) |
|---|---|---|---|---|
| Thin (0.35 x the middle guess) | 0.4% / 1.1 mm | 0.5% / 1.2 mm | 0.9% / 1.1 mm | 99% |
| Random mix around the middle guess | 2.0% / 1.6 mm | 2.2% / 1.5 mm | 2.8% / 1.6 mm | 99.6% |
| Thick (2.6 x) | 5.6% / 1.9 mm | 4.2% / 1.8 mm | 11.8% / 1.9 mm | 99.7% |
| Like stiff toothpaste (5 x) | fails | fails | fails | fails |

- The three are close to a tie, so the simpler design 2 comes first.
- In a 12-run side test, pulling back 0.6 uL cut the starting dot from 1.4 to 0.8 mm but made more of the line uneven (12% against 3%). See `results/opts.txt`.
- Henna stiffness dominates every result (`results/sens.txt`), and it has not been measured.
- The paste numbers are assumed. No published measurement of henna cone paste was found.
- The original pinch valve result hinges on an assumed 8 to 15 uL squeezed out by the pinch, which is not measured either.

## Rerun

Python 3.13.18, numba 0.68.1, numpy 2.5.3, scipy 1.18.1.

- `python3 sim3.py 30 -,0.35,2.6,5` : all tables above. Random pastes use seed 11, strokes use seeds 100 to 129, tuning uses stroke seed 1. Takes about 20 minutes on 4 cores.
- `python3 validate.py` : checks against the textbook pipe-flow formula, a water-like limit, an independent scipy solver, and smaller time steps, and compares with published paste printing data.
- `python3 opts.py` : the pull-back side test, 12 runs per row. `python3 sens.py` : which unknown matters most.
- Optional environment variables: SPEED (mm/s, 6), DT (s, 2.5e-4), PLIM (kPa, 180).

Replaces rounds 1 and 2 (`sim.py`, `sim2.py`, `retune.py`), which used a narrower range of guessed paste values. `retune.py` is retired.

`cad/generator/` holds the scripts that made the parts. `cad/` holds only the Partdown part files that differ from the machine model. `sim3.py` is the simulation and `validate.py` its checks.
