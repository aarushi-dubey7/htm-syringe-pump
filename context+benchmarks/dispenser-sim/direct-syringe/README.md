# 5 ml henna pump: syringe right above the tip, no tap
Akash chose this on 2027-01-01 (5 ml, no tap, M2 and M3 screws). Nothing here has been printed or tested.

- **How it works:** a NEMA 17 motor (42 x 42 x 23 mm) turns an M6 screw with 1 mm of travel per turn. The printed pusher moves down to draw and up well under 1 mm to stop.
- **Loads:** 180 kPa on a 12 mm bore is about 21 N, plus a guessed 10 N of plunger friction. At a guessed 20% screw efficiency that needs about 0.024 N·m, and the motor can hold 0.17 N·m.
- **Push limiter:** the screw pushes up on a 608 bearing. The bearing sits on a ledge, held down by a printed plate under two yellow printer-bed springs (8 x 4 x 20 mm, 7.6 N/mm by the DJ-8X20YCS listing). Turn each M3 screw 4.5 turns past touching (2.25 mm) for about 34 N in total. Above that the plate lifts and a small button switch lets go after about 0.2 to 0.3 mm, so at about 37 to 39 N on paper (at most about 340 kPa in the henna). Full lift of 2 mm would be 65 N, so the software must stop at once, stay stopped, and only allow pulling back. Wire the switch as COM and NO, so a broken wire also reads as a stop.
- **Jaw coupling, not a slit one:** the motor is bolted down and the screw has to lift, so the coupling must be able to slide apart. A one-piece slit coupling would pull on the motor's shaft (rated 10 N along the shaft) and upset the limiter.
- **After a blocked tip** the first 0.3 mm or so of pulling back only returns the bearing to its ledge. The switch does not sense pulling, so the software has to limit the pull-back.
- **Play on every line:** the 0.3 mm above is only after a trip. In normal use the plate does not move, and what is left is the play inside the 608 bearing and small gaps, guessed at 0.05 to 0.1 mm. `../play_in_pump.py` adds steady play at every change of direction: 0.1 mm gives about a 0.1 mm tail, and even 0.3 mm stays near 0.1 mm, as long as the pull-back is set on a test strip with that play present. Play that changes from line to line is the risk, because it acts like a late pull-back. Measure it with a dial or caliper on the first build.
- **Why upright and not sideways:** a sideways syringe needs a bend to the tip. In `../sideways.py` (12 fillings each) a pull-back 25% too small leaves a 0.2 mm tail upright, about 0.75 mm with a stiff 25 to 45 mm bend, and 1.8 mm with a soft tube. Sideways would save about 100 mm of height (a guess) but stick out about 200 mm.
- **Bowden layout (Akash's drawing, pump at the side and a long tube):** `../bowden.py`, 500 mm PTFE tube with a 3 mm bore, 6 fillings: 2.6 mm tail without a shut-off, 0.7 mm with a tap at the nozzle, against 0.1 mm here. Thick paste needs about 36 N instead of 5 N, and 3.5 ml stays in the tube. Kept as plan B if the head is too heavy or tall.
- **Bowden with a pull-back valve at the nozzle:** `../bowden_valve.py 20`, 400 mm tube, 20 fillings. With a test strip for each filling the typical line error is 0.28 for the upright pump and 0.71 for the tube (worst 1.2 for both). With one fixed setting for every filling it is 0.75 and 0.73, but the upright pump's worst filling is 52 against 1.4. So the upright pump depends on the test strip.
- **Replaced by the 1,000-filling comparison** in `../bvu-results/README.md`: 20% flawed lines upright, 58% with a tube and a turning tap. The upright result needs the plunger to come back within about 0.02 mm after each pull-back.
- **Setting it:** normal use is 21 to 30 N by estimate, close to the 34 N preload. Measure the real plunger force first, then turn the two M3 screws to suit. As a backup, set the motor current so it stalls a little above the trip force.
- **Use a screw-on (luer-lock) syringe and tip.** 40 N is up to 350 kPa (51 psi), which could pop off a push-on tip. Check the rating of the real ones.
- **Screws:** M3 wherever there is load (motor, clip, knobs, limiter, mounting). M2 for light holding only (guide rods, sliding bearings, switch). The motor's holes may be only 3 mm deep, so its M3 x 10 screws go through a 7 mm shelf with a washer. Bond the knob screws into the knobs. The lead screw stays M6.
- **Size:** see `balance.py` for weight and balance point. All z sizes are measured up from the tip.
- **Syringe sizes are typical ones. Measure the real one before printing:** barrel outside diameter (13.6 here), flange width and thickness (26, 2.5), stem width (10.2), end disc diameter and thickness (17, 2). Also measure from the underside of the flange to the underside of the end disc: about 13 mm when empty, and no more than 57 mm when drawn to 5 ml, or the pusher will not reach. The first sizes in `pump.py`, and "1 Pump sizes" in Onshape, are the ones to change.
- **Motor cable:** the plug faces the back, below the flat back plate. Keep the plug and the cable's bend within y = 41 mm, and lead the cable down or to the right, never up, because the lean linkage passes there. Check this with the real connector.
- **Printing:** the holder prints on its back, the pusher upside down, the limiter plate on its back edge, the clip and clamp flat.
- **Lower pusher nut spring:** must push harder than the plunger's friction, about 15 to 20 N at 3.8 mm long.
- **Guide rods:** hardened, ground 6 mm shafts. Plain soft rod wears under ball bearings.
- **Codex check (gpt-6.3-astra, 2027-01-01, on commit a53b97b), fixed since:** coupling that pulled on the motor, limiter plate that could bend and bind (now 6 mm thick with 0.6 mm gaps), lever switch with too much play (now a button switch under an adjustable screw), mounting screw heads in the pusher's way (the two right ones are recessed), M2 screws 0.1 to 0.2 mm too long, motor screws too deep, spring pockets breaking through an edge, anti-play spring length.
- **Codex recheck (commit 79aaa21):** the fixes hold. It asked for a smaller bevel and longer screw slots in the limiter plate, and a corrected syringe reach (57 mm), all done. It expects the switch to let go nearer 34 to 36 N, because the printed plate gives a little, so set the springs by measured force.
- **Still to prove by testing:** the real trip force, play when pulling back, how PETG creeps under the springs, and the real syringe's fit.

| File | What it does |
|---|---|
| `pump.py` | every part and every size, once |
| `partdown.py` | writes the 3D view from `pump.py` into `project/` |
| `feature.py` | writes `onshape_pump.fs`, the same parts for an Onshape Feature Studio |
| `tryit.py` | writes the moving scenes |
| `balance.py` | weight and balance point by a separate method |
