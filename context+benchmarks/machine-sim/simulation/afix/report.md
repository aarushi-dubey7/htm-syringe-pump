# Machine A can repeat within 0.5 mm

**Preload all head and rail wheels.** This single change passed on every hand size in 509 of 512 simulated builds (99.4%). Keep the original bar. With normal motion and the earlier camera tuning, expect about **0.84 mm** edge error. Even all changes miss 0.5 mm at the edge.

## Calculated results

Each build had 64 drawings per size. Passing requires the 95th percentile (P95) of 3D tip differences in the hand frame to stay within 0.5 mm on each size. We paired drawings at fixed load, path and direction. Reversing direction brings back friction and slack.

Preloaded, calculated | Small | Medium | Large
---|---:|---:|---:
Passing builds |509|510|511
Pooled repeat P95, mm |0.347|0.342|0.327
Reverse P95, mm |0.573|0.604|0.630
Normal edge P95, mm |0.845|0.843|0.837

Medium hand, calculated P95 in mm | Repeat | Edge
---|---:|---:
Earlier report, sourced |1.26|1.214
Earlier model rerun |1.219|1.196
New clearances, random |1.216|1.196
Seating rule, 20% lag left |1.135|1.306
Preload |0.342|0.843
Vertical span 48 / 80 mm |1.122 / 1.110|1.234 / 1.168
Lower bar |0.625|0.922
Spring take-up |1.135|1.287
Untuned / 10% lag left |1.135|3.689 / 1.264
Strap and peg |1.135|1.257
Preload and lower bar |0.191|0.802
All, 48 mm, 20% / 10% left |0.203|0.656 / 0.596
All, 80 mm, 20% / 10% left |0.247|0.666 / 0.606

The worse corresponding edge includes width and endpoint delay. All 128 drawing points count equally, including eight ends. Assumed speed is 10 mm/s with 0.3 mm RMS drift plus tremor. Camera tuning leaves 15% run-to-run variation around the corrected timing, measured against the original mean.

Preloaded medium hand, calculated edge P95 | mm
---|---:
Machine alone |0.390
Add camera uncertainty |0.499
Add movement and slip |0.683
Add paste, untuned / 20% / 10% left |3.837 / 0.843 / 0.799
Endpoints alone, 20% left |2.718

## Why seating matters

Assume a 0.45 kg head centred 39 mm forward. Gravity gives 172 N mm. At tip height 30 mm, maximum tube pull gives 110 N mm about the upper wheels. Gravity beats 1.5 times that. Beam pitch also faces slide friction, giving 241 N mm combined at 3 N.

Calculated stock head pitch holds 80/81/96% of small/medium/large poses. Beam pitch and roll hold under 2%. Head roll, yaw, axial translation and sideways shaft play stay loose. Gravity seats vertical shifts and front rollers. Loose modes redraw once per line. Held modes retain 10% scatter. The camera removes initial bias, but changing seats can worsen edge placement. Moving assumed tube pull from syringe top to tip raises medium preloaded repeat to 0.365 mm.

## Calculated minimum bar centres above model zero, mm

Vertical span | Small | Medium | Large
---|---:|---:|---:
38 |92|104|112
48 |102|114|122
80 |134|146|154

Sourced from mach.py, 28 mm runs horizontally and 38 vertically. Widening only the horizontal pair to 48/80 gives 0.804/0.697 mm repeat. Lowered trials use the large-hand heights. Rails sit 28 mm lower. Move wheel holes and belt tab, retaining the Z drive. Continuous ±48° bounds and check.py passed, including both camera views. Camera clearance exceeds 2.24 mm along the path. Lift before rolling freely. One millimetre lower hits the thumb at −48°. Submillimetre gaps leave inadequate build margin.

## Assumed parts cost and limits

Incremental parts, assumed | USD
---|---:
Preload alone |0–5
Track / mounts |0–8 / 0–3
Springs / strap and peg |2–6 / 3
All, reusing cameras |5–25

Check worn LK4 wheels for flats and binding. Replacement parts and labour are excluded. A 48 mm span needs a 10 mm track, while 80 needs rigid spacers. Springs ideally hold belt teeth, screw and roll drive against one face without extra drag. Friction remains. Strap assumes 40% less movement. Linear play, rigid mounts and ideal camera correction omit binding, print creep and occlusion. Measure full-extension scatter on a dummy hand first.

All 22 tests passed. Doubling builds or drawings and reseeding kept final millimetre estimates within 5%. `results.json` records 89 unstable seating or pass percentages and pilot failures. Preload passed across reruns.
