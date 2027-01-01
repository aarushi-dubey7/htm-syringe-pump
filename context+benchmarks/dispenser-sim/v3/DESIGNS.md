# Three dispensers fitted to the CoreXY + cradle machine (not built, not tested on real henna)

Shared by all three: the existing NEMA 17 syringe pump behind the beam is filled with water, not henna. Water goes through about 300 mm of 2 mm bore PTFE tube to a small henna pod clipped to the lift. Henna only travels through about 70 mm of soft tube, a bought luer-lock stopcock, and a 32 mm tapered tip with a 0.5 mm opening. An MG90S servo turns the stopcock. The nozzle still leans 50 degrees each side about a pivot 62 mm above the tip.

| | 1. Barrel + pull-back tap | 2. Barrel + simple tap | 3. Whole cone + pull-back tap |
|---|---|---|---|
| Henna pod | 10 cc dispensing barrel, floating piston, water above it | same as 1 | uncut-down cone (135.4 x 22.5 x 16 mm) in a 2 L soda bottle preform full of water; nose cut and pushed on a printed tapered fitting |
| Valve | 3-way stopcock; third port has a rubber injection cap. A second servo presses the cap while drawing and lets go after the tap shuts, to draw henna back | 1-way stopcock | same as 1 |
| Weight on the lift (was about 225 g) | about 285 g | about 270 g | about 375 g with water |
| Lift travel (was -15 to 90 mm) | -15 to 66 mm | -15 to 66 mm | -15 to 70 mm, and the lid, phone and lid posts go up 50 mm with a skirt under the lid |

- The tip moved 6 mm forward so that the stopcock clears the pivot cap. The hand sits 6 mm further forward to match.
- The lift nut only pushes up. If the tip touches the hand, the lift's weight rests on it.
- The pump's slip spring lets go at about 45 to 50 N, which is about 270 to 300 kPa in the 14.5 mm syringe.
- Known limit: with the nozzle leaned 50 degrees and the cradle rolled 50 degrees the same way, the tap servo can touch the cradle when the lift is under about 20 mm. That pose does not draw on skin, so software has to forbid it.

`cad/` holds only the Partdown part files that differ from the machine model. `sim3.py` is the simulation and `validate.py` its checks.
