# How to rerun the henna machine simulations

Everything here is a computer simulation. Nothing has been built, and most fault values (wheel play, paste behaviour, hand movement) are assumed. Each folder's `report.md` labels its numbers as calculated, sourced or assumed.

## Setup
Python 3.13. From the folder that holds this file:

    python3.13 -m venv .venv
    .venv/bin/pip install -r requirements.txt

Then run each command below **inside the named folder**, with that Python. Scripts read `../params.json` and import `core.py`, `mach.py` and others from their own folder, so keep the folder layout. Most scripts use several processor cores. **Main scripts overwrite `results.json` and `chart.png`**, so work on a copy to compare with the published numbers.

Package versions: numpy 2.6.0, scipy 1.18.1 and matplotlib 3.11.2 were recorded when the setup was first made. numba was added before these runs and its version was not recorded. Installing it today moves numpy to 2.5.5, so the versions in `requirements.txt` are a likely match, not a confirmed one. Random seeds are fixed in the code.

## Shared inputs
- `simulation/params.json`: fault values (play, belt stretch, paste delay, hand movement) with sources or "assumed".
- `simulation/seating.md`: wheel play and tightening assumptions. `simulation/common.md`: rules every study followed.
- `core.py`: geometry, and the hand, made in code from simple shapes in sizes small, medium and large (`setsize`). There is no scanned hand mesh.
- `mach.py`: the six machines A to F. `check.py`: drawing paths and collision checks.
- `bridal/v2.md`: the improved machine. `a2.py`: its shape.

## Run order
| # | Study | Folder (in `simulation/`) | Command | Seeds | Results |
|---|---|---|---|---|---|
| 1 | Six machines, accuracy | `accuracy` | `python sim.py` | 78301 | `results.json`, `report.md` |
| 2 | Six machines, worn and tightened wheels (the comparison used for the choice) | `fair` | `python sim2.py` | 78301, 74199 | same |
| 3 | Six machines, skin reached | `reach` | `python reach.py` | 7123, 5191; cost 9031, 4512 | same |
| 4 | Separate simpler check of accuracy | `mine` | `python mysim.py ABCDEF` | 4 | printed only |
| 5 | CoreXY + cradle in depth | `adeep` | `python adeep.py` | 31871 | `results.json`, `report.md` |
| 6 | CoreXY + cradle, fixes compared | `afix` | `python afix.py` | 31871, 92417 | same |
| 7 | Improved machine, precision | `bridal/prec2` | `python prec2.py` | 31871, 91427 | same |
| 8 | Improved machine, full patterns and collisions | `bridal/audit2` | `python audit2.py` | 812, 1312 | same |
| 9 | Bridal detail: lines, gaps, paste flow | `bridal/detail` | `python detail.py` | 708 for the picture, others in `results.json` | same |
| 10 | Separate check of neighbouring lines | `bridal/mine2` | `python rel.py` | 11 | `rel-rerun.txt` |
| 11 | Coverage of the corrected shape | `bridal/machine-v3` | `python three.py` | 7123 | `three-rerun.txt` |
| 12 | Corrected shape, collisions on a drawing path | `bridal/machine-v3` | `python pathtest.py medium` (or small, large) | none | printed only |
| 13 | Heavier head retest | `bridal/prec3` | `python prec3.py` | 31871, 91427 | `results.json`, `report.md` |
| 14 | Retest with the shape as drawn | `bridal` | `python prec3/make_drawn_shape.py`, then `python prec3/drive3.py prec3_4.5` (and `_12`, `_16`) | 31871 | `prec3/bearings-*.txt`, `prec3/drawn-shape.md` |
| 15 | Electronics timing | `bridal/electronics` | `python sim.py` | 714 | `results.json`, `report.md` |

`bridal/machine-v3/sweep.py` was used while choosing the shape and is not behind a published number. Studies 7 to 9 used the shape before the last clash fixes. Study 11 uses the corrected shape.

Tests: run `python -m unittest` followed by the test file's name without `.py`, for example `python -m unittest test_prec3`. In `fair`, run `test_sim2`. The older `test_sim` there reports 2 errors, because `sim2.py` replaced the results file it reads. It passes in `accuracy`.

## Checked on 2027-01-01 with `requirements.txt`
- Tests passed in accuracy, reach, adeep, afix, prec2, detail, audit2, prec3 and electronics, and `test_sim2` in fair.
- Study 10 gave the published spread (0.133 to 0.146 mm with tracking). Study 11 gave the published medium-hand coverage (82% within 20 degrees, 89% within 30).
- Study 14 at 16 mm bearing spacing gave every one of the 75 recorded lines exactly. Study 12 ran cleanly for the medium hand.
- The long main scripts (studies 1 to 3, 5 to 9, 13 and 15) were not rerun.

## Put back or changed for this package
- `bridal/v2.md` and `bridal/prec3/brief.md` were recovered from saved history. Both match the SHA-256 fingerprints in `bridal/prec3/results.json`.
- The helper files in `bridal/prec3`, its `earlier-report.md`, and the shared inputs in `bridal/` were copied back to where the scripts expect them, and the ones with recorded fingerprints were checked against them.
- `common.md` (both copies): one personal folder path was replaced with `python`, so its fingerprint no longer matches.
- `make_drawn_shape.py`, `*-rerun.txt`, `requirements.txt` and this file are new.

## Missing
- The original printed output of studies 4, 10, 11 and 12. Studies 10 and 11 were rerun.
- `prec3_*/mini.json`, the full data behind `bearings-*.txt`.
- The scripts for the final 3D model's slightly lower coverage (medium 80% within 20 degrees, 89% within 30). Stress tests were run in the 3D design tool, not here.
- The exact numba version.
