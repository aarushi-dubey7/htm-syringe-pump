# 5 ml henna pump: syringe right above the tip, no tap
Akash chose this on 2027-01-01 (5 ml, no tap, M2 and M3 screws). Nothing here has been printed or tested.

- **How it works:** a NEMA 17 motor (42 x 42 x 23 mm) turns an M6 screw with 1 mm of travel per turn. The printed pusher moves down to draw and up well under 1 mm to stop.
- **Loads:** 180 kPa on a 12 mm bore is about 21 N, plus a guessed 10 N of plunger friction. At a guessed 20% screw efficiency that needs about 0.024 N·m, and the motor can hold 0.17 N·m.
- **Push limiter:** the screw pushes up on a 608 bearing. The bearing sits on a ledge, held down by a printed plate under two yellow printer-bed springs (8 x 4 x 20 mm, 7.6 N/mm by the DJ-8X20YCS listing). Turn each M3 screw 4.5 turns past touching (2.25 mm) for about 34 N in total. Above that the plate lifts, and a small lever switch lets go at about 40 N, which is at most 350 kPa in the henna. Wire the switch as COM and NO, so a broken wire also reads as a stop. Pulling back stays stiff, because the bearing then rests on the ledge. The switch does not sense pulling, so the software has to limit the pull-back. About 7 mm of spring travel is left after the switch opens.
- **Setting it:** normal use is 21 to 30 N by estimate, close to the 34 N preload. Measure the real plunger force first, then turn the two M3 screws to suit. As a backup, set the motor current so it stalls a little above the trip force.
- **Use a screw-on (luer-lock) syringe and tip.** 40 N is up to 350 kPa (51 psi), which could pop off a push-on tip. Check the rating of the real ones.
- **Screws:** M3 wherever there is load (motor, clip, knobs, limiter, mounting). M2 for light holding only (guide rods, sliding bearings, switch). The lead screw stays M6.
- **Size:** see `balance.py` for weight and balance point. All z sizes are measured up from the tip.
- **Syringe sizes are typical ones.** Measure the real syringe before printing: barrel diameter, flange thickness and width, plunger end disc, length from flange to luer tip, and how far the plunger moves. The first sizes in `pump.py` are the ones to change.
- **Printing:** the holder prints on its back, the pusher upside down, the limiter plate on its back edge, the clip and clamp flat.
- **Lower pusher nut spring:** must push harder than the plunger's friction, about 15 to 20 N at 3.5 mm long. A printed TPU ring is a possible stand-in.

| File | What it does |
|---|---|
| `pump.py` | every part and every size, once |
| `partdown.py` | writes the 3D view from `pump.py` into `project/` |
| `feature.py` | writes `onshape_pump.fs`, the same parts for an Onshape Feature Studio |
| `tryit.py` | writes the moving scenes |
| `balance.py` | weight and balance point by a separate method |
