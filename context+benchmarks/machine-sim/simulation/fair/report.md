# Bearing play changes the winner

**B leads with worn wheels. A leads with preload.** Both results hold across hand sizes, motion levels and input extremes. No machine meets the edge target at baseline. A’s loose head wheels amplify small shifts through a long lever. Preload brings its machine-only repeatability inside tolerance, but hand motion still matters.

## Calculated · close-up on, medium hand

Each motion column gives absolute edge error in mm (median/95th), then the percentage within 0.5 mm, weighted by stroke length. Repeat is the 95th percentile of 3D tip separation across all same-build, same-path pairs. It includes loose play and held scatter, excludes hand, camera and paste, and passes at ≤0.5 mm. Lag is along the stroke, separate from edge error. Median start and stop errors are 1.04 and 1.05 mm.

|Machine|Wheels|Normal|Bad|Repeat mm|Lag 95th mm, start short/stop long|
|---|---|---:|---:|---:|---:|
|A|worn|0.322/0.933 · 70.6%|0.531/1.384 · 47.3%|1.496 fail|2.83/2.82|
|A|preloaded|0.184/0.510 · 94.5%|0.491/1.090 · 50.9%|0.451 pass|2.83/2.82|
|B|none|0.248/0.694 · 83.4%|0.504/1.221 · 49.6%|0.469 pass|2.83/2.82|
|C|worn|0.296/0.838 · 74.9%|0.514/1.326 · 48.8%|0.870 fail|2.83/2.82|
|C|preloaded|0.276/0.737 · 79.4%|0.499/1.260 · 50.1%|0.440 pass|2.83/2.82|
|D|worn|0.332/0.911 · 69.4%|0.970/2.103 · 25.4%|0.568 fail|2.83/2.82|
|D|preloaded|0.327/0.889 · 70.5%|0.971/2.090 · 25.3%|0.446 pass|2.83/2.82|
|E|none|0.667/1.567 · 39.6%|0.746/1.986 · 33.6%|0.512 fail|2.83/2.82|
|F|worn|0.626/1.763 · 40.9%|0.737/2.069 · 35.2%|2.862 fail|2.83/2.82|
|F|preloaded|0.378/1.111 · 62.7%|0.563/1.515 · 45.0%|1.466 fail|2.83/2.82|

### Calculated · causes ranked by drop in edge 95th when removed

Head, beam, lift and carriage mean wheel play. Servo, belt, base and arm mean slack. XY means camera error. Size checks show normal edge 95ths.

|Machine|Wheels|Normal causes|Bad causes|Small/large mm|
|---|---|---|---|---:|
|A|worn|head, beam, motion|motion, head, beam|0.946/0.913|
|A|preloaded|motion, XY, head|motion, XY, head|0.513/0.509|
|B|none|servo, motion, deadband|motion, servo, deadband|0.699/0.687|
|C|worn|belt, lift, motion|motion, belt, lift|0.842/0.836|
|C|preloaded|belt, motion, XY|motion, belt, XY|0.744/0.732|
|D|worn|motion, servo, XY|motion, servo, XY|0.908/0.921|
|D|preloaded|motion, servo, XY|motion, servo, XY|0.888/0.899|
|E|none|base, motion, wobble|base, motion, arm|1.548/1.583|
|F|worn|carriage, deadband, servo|carriage, motion, deadband|1.729/1.764|
|F|preloaded|deadband, servo, carriage|motion, deadband, servo|1.033/1.135|

### Calculated · lowest edge 95th first

Baseline samples triangular ranges. Other columns fix assumed ranges only. Sourced and calculated inputs keep their distributions.

|Wheels|Motion|Low|Likely|High|Baseline|
|---|---|---|---|---|---|
|worn|normal|BACDFE|BCADFE|BCDAEF|BCDAEF|
|worn|bad|BACFED|BCAFED|BCAEDF|BCAEFD|
|preloaded|normal|ABFCDE|ABCDFE|ACBDEF|ABCDFE|
|preloaded|bad|ABFCED|ABCFED|ACBFED|ABCFED|

## Calculated · medium-hand seating

Spans come from `mach.py`. Asterisks mark assumed spans. Levers are effective distances perpendicular to tilt axes, including linkage effects. Mixed means seating varies with pose or load. Percentages show held shares.

|Set|Spacing mm|Lever mm|Held or loose|
|---|---:|---:|---|
|A beam|28/408|66–189|Vertical held, pitch 21%, lateral/yaw loose|
|A head|28/38|66–215|Vertical/roll held, lateral/pitch/yaw loose|
|A cradle|290|20–86|Vertical held, lateral loose|
|B hinges / tilt servo|32 / —|12–96 / 0–52|Hinges mixed, servo loose, magnets zero|
|C lift|40/62|62–294|Y tilt held, X tilt 0.24%, others loose|
|C shoulder/elbow / spin|31.5/14* / —|74–238 / 49.5|Tilts 57–100%, shifts/spin loose|
|D carriage|68/206|77–215|Vertical 97–100%, pitch 4–5%, others loose|
|D ring / swivel|201 / —|55–93 / 0–50|Vertical/X tilt held, others loose|
|E pan/shoulder/elbow/wrist/spin|Angular|238/241/215/92/49 max|Pan 87–100%, spin 0–19%, others loose|
|F bridge|44*/405|0–327|Vertical 99%, others loose|
|F carriage|30/40|0–344|Vertical held, others loose|
|F horns / rod ends|45 horns, 184 rods|4–29 / 0.9–2.1× shift|Both mixed, 2–7%|

## Assumed inputs and limits

|Input|Value or rule|
|---|---|
|Worn/preloaded wheel play, mm|0.05/0.10/0.20 and 0.015/0.03/0.06|
|Printed seats / M3 ends, mm|0.01/0.03/0.06 and 0.02/0.05/0.10|
|Hobby / smart wobble, degrees|0.1/0.2/0.4 and 0.05/0.1/0.2|
|Held|Gravity force or moment exceeds 1.5× maximum combined tube and guide opposition|
|Lag|10 mm/s, 80% compensation, 15% run scatter|
|Sampling|50 builds × 10 drawings, lag alone 5,000 × 10|

Head weight and tube pull act at the tip. Peak tilt equals clearance divided by spacing. Loose axes reseat uniformly per line. Correction removes the initial held offset, retaining pose changes and 10% scatter. The model assumes independent axes, ideal camera access and no contact force. D includes its palm stroke. Preload changes only wheel clearance. A’s height and D’s radial slides show no wheels.

## Calculated checks

|Check|Outcome|
|---|---|
|Zero faults, hand calculations, coverage and stability|20/20 passed after allowing rotation roundoff|
|Removing play|All 12 previous edge 95ths reproduced|
|Largest change in main medium-hand metrics, doubled / new seed|4.47% / 2.64%, within 5%|
|Lag initially unstable, larger sample|0.25% / 0.60%|
|Observed maxima|Unstable, up to 16.36%|
|E repeat, new seed / pooled 500 builds|0.499 / 0.509 mm, borderline|
|*Halving assumed hub or shoe spans|C preloaded repeat 0.440→0.730 mm, F worn 2.862→3.248 mm|
