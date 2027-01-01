# Machine A | Wheel play decides repeatability

**As modelled, A fails the 0.5 mm target.** Tightening wheels passes on average for identical paths, with 47 of 50 builds passing individually per size. Reversing direction brings back friction and slack. Even combined, changes leave 95th percentile (P95) edge error above target.

### Calculated machine-only P95, mm

Ten fixed-load pairs per build, 3D tip distance in hand coordinates. Only wheel seating, bearing seating and tube pull vary.

Size | Original | Tight | Tight reversed | All reversed
---|---:|---:|---:|---:
Small |1.28|0.39|0.60|0.47
Medium |1.26|0.38|0.63|0.47
Large |1.23|0.37|0.65|0.46

### Calculated drawing errors

50 builds × 20 drawings per case, 128 equally weighted points each. Edge measures the worse corresponding edge in the skin plane, including width variation and residual paste delay at endpoints. Touch means gap ≤0, far means >2 mm.

Each cell lists small/medium/large.

Camera | Motion | Median mm | P95 mm | Worst mm | Touch % | Far %
---|---|---|---|---|---|---
Off|Normal|1.40/1.40/1.40|2.52/2.51/2.51|7.25/7.26/7.17|1.05/1.08/1.25|47.29/47.23/46.85
Off|Bad|1.53/1.53/1.53|2.92/2.92/2.91|7.31/7.42/7.27|3.83/3.96/4.17|46.50/46.39/46.01
On|Normal|0.56/0.55/0.55|1.22/1.21/1.20|6.06/6.03/5.97|0.30/0.27/0.31|0.09/0.10/0.11
On|Bad|0.88/0.88/0.87|1.85/1.85/1.84|6.11/6.18/6.06|6.26/6.14/6.29|6.48/6.63/6.60

### Calculated medium-hand edge P95, close-up on

Change | Normal mm | Bad mm | Assumed USD
---|---:|---:|---:
Original |1.214|1.847|0
70% less wheel play |0.838|1.648|0–5
One-sided take-up |1.199|1.841|0
5 mm/s |1.130|1.764|0
0.25 kg head |1.214|1.847|5–12
Look after rolling |1.195|1.836|0
Second bearing |1.214|1.847|3–8
Strap and peg |1.155|1.426|3
Together |0.611|1.039|11–28

Removing causes individually reduces normal P95 most for wheels (0.424 mm), paste lag (0.125) and movement (0.084). Take-up assumes every reversal is compensated. Starts alone give 1.217 mm. Looking again removes roll bias and slip, cutting calculated touch at ≥30° from 4.34% to 0.014%.

Calculated normal P95 | Positions in order | mm
---|---|---
Middle finger sweep, degrees |−48/−24/0/24/48|1.16/1.15/1.07/1.12/1.18
Stroke radius bands, mm |0–15/15–25/25–35/35–45/45–55/55–65/65–80|1.32/1.11/1.22/1.49/1.13/1.12/1.63

Stroke endpoints confound radius. The index sweep exceeded travel. Middle-finger poses passed travel checks.

### Geometry and uncertainty

Sourced geometry comes from mach.py. Each belt gains head travel and gains or loses beam travel, so u=x+y, v=x−y. Hence x=(u+v)/2, y=(u−v)/2. Virtual work gives the same half-sums for belt forces. Each stretches by F/[EA(1/L₁+1/L₂)]. Gravity leaves one tenth of screw slack active. Roll drive compliance adds belt stretch, shaft twist and motor deflection. Angular error moves the tip by radius × radians.

Assumed wheel clearance is 0.05–0.20 mm total, independently reseated per line. A 0.14 mm difference across 28 mm tilts 0.005 radians, shifting a 135 mm lever 0.675 mm and changing height 0.33 mm at 66 mm forward. Calculated bar drops are 151–205 mm. Capping levers at 135 gives 0.99 mm repeatability. Consistent seating gives 0.047 mm. Treating clearance as ± gives 2.52 mm.

Assumed 0.4–1 kg bends a simply supported print and twists it by torque × length/(GJ). Close-up removes flat sag. If phone mapping also sees sag, medium normal far falls to 18%. Linear flex, local skin planes and ideal visibility limit predictions.

### Calculated bridal timing and drift

Assume 200 lines totalling 4 m, 199 transfers of 10 mm at 50 mm/s, 3 mm lifts at 15 mm/s, 60 rolls including 2 s each. Travel, lifts and rolls add 89+109+120 s. Paste uses 2.4 ml at 1×0.6 mm, zero 10 ml refills.

Speed mm/s | Total min | Medium normal edge P95 mm before drift | With 1/5/15 min resets
---|---:|---:|---:
5|18.72|1.11|1.17/1.39/1.81
10|12.14|1.17|1.23/1.45/1.83
20|8.97|1.25|1.32/1.55/1.80

Back and index points represent the pattern. Assume independent planar drift of 0.3 mm/√minute capped at 3 mm. Scheduled hand registration resets drift separately from roll checks.

### Verification

Zero-fault and isolated calculations passed. Doubling builds, doubling drawings and reseeding kept all 117 central comparisons within 2.45%. **56/108 maximum or gap comparisons failed** the 5% test. Failures and sources appear in results.json.

Measure tip scatter after reversals at full extension, loaded cradle sag and twist across roll, and actual paste start/stop delay.
