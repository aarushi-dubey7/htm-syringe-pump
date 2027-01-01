# How far the henna edge lands

**A leads with correction, B without**, across sizes and assumption extremes. Only corrected A meets the 0.5 mm edge threshold at the 95th percentile at baseline under normal motion. None does under bad motion.

## Calculated · medium hand

Absolute errors weighted by length. Within ≤0.5 mm, touch ≤0 gap, far >2 mm. Worst stroke and fault-removal effects use the 95th percentile. Servo, belt and base denote slack. XY means camera residual.

|Camera/motion|Machine|Median/95th/max (mm)|Within/touch/far (%)|Worst stroke|Leading causes|
|---|---|---:|---:|---|---|
|on/normal|A|0.16/0.44/0.77|97.8/<0.05/0.1|thumb|motion, XY, width|
|on/normal|B|0.24/0.68/1.33|84.7/<0.05/<0.05|index|servo, motion, deadband|
|on/normal|C|0.26/0.70/1.49|81.8/<0.05/<0.05|edge|belt, motion, XY|
|on/normal|D|0.33/0.88/1.63|70.9/0.4/1.0|index|motion, servo, XY|
|on/normal|E|0.68/1.52/2.36|39.4/0.6/2.1|edge|base, motion, XY|
|on/normal|F|0.34/0.99/2.38|68.0/0.2/0.7|edge|deadband, servo, motion|
|on/bad|A|0.49/1.05/1.69|51.0/4.6/7.8|thumb|motion, XY, width|
|on/bad|B|0.50/1.21/2.03|50.1/6.3/6.0|index|motion, servo, deadband|
|on/bad|C|0.50/1.24/2.26|50.2/6.4/5.7|edge|motion, belt, XY|
|on/bad|D|0.97/2.09/3.25|25.3/27.1/27.9|thumb|motion, servo, XY|
|on/bad|E|0.74/1.96/3.32|33.4/7.2/10.3|edge|base, motion, arm slack|
|on/bad|F|0.54/1.42/3.00|46.5/5.6/8.6|edge|motion, deadband, servo|
|off/normal|A|0.96/2.61/4.59|27.6/36.3/5.2|edge|sag, outline, calibration|
|off/normal|B|0.74/1.78/2.95|33.5/24.5/12.0|index|outline, calibration, servo|
|off/normal|C|0.74/1.88/3.40|34.4/31.8/7.4|edge|outline, calibration, belt|
|off/normal|D|0.75/1.90/3.65|34.1/19.5/18.2|flower|outline, motion, calibration|
|off/normal|E|0.91/2.50/5.48|28.8/38.6/5.3|edge|base, outline, calibration|
|off/normal|F|2.37/6.13/11.81|10.6/38.4/6.9|edge|tube, outline, sag|
|off/bad|A|1.03/2.86/5.28|26.0/36.3/8.6|edge|sag, outline, motion|
|off/bad|B|0.80/2.13/3.65|32.4/26.1/15.6|index|outline, motion, calibration|
|off/bad|C|0.81/2.20/4.08|32.5/32.5/11.0|edge|outline, motion, calibration|
|off/bad|D|1.07/2.84/4.97|24.6/27.2/26.5|thumb|motion, outline, calibration|
|off/bad|E|0.97/2.74/5.33|27.2/38.8/8.6|edge|base, outline, motion|
|off/bad|F|2.39/6.23/12.32|10.6/38.8/10.0|edge|tube, outline, sag|

## Calculated · repeatability and uncertainty

Repeat uses 95th-percentile 3D tip separation across all same-build pairs without hand, paste or camera noise. Zero means only deterministic errors remain. Including camera residuals, none passes. Uncorrected A fails both reruns.

|Machine|Repeat off/on, mm|On including camera|Pass ≤0.5 off/on|Corrected normal edge 95th, small/large|Medium low/high|
|---|---:|---:|---|---:|---:|
|A|0.499/0.000|0.829|yes/yes|0.443/0.446|0.364/0.551|
|B|0.475/0.443|0.882|yes/yes|0.678/0.674|0.461/0.921|
|C|0.107/0.000|0.829|yes/yes|0.711/0.701|0.660/0.798|
|D|0.431/0.427|0.876|yes/yes|0.881/0.892|0.717/1.088|
|E|0.508/0.000|0.829|no/yes|1.503/1.532|1.491/1.584|
|F|7.509/1.200|1.368|no/no|0.912/1.016|0.504/1.509|

|Calculated order, best first|Low|Baseline|High|
|---|---|---|---|
|off/bad|BCEDAF|BCEDAF|BCAEDF|
|off/normal|BCDEAF|BCDEAF|BCDAEF|
|on/bad|ABFCED|ABCFED|ACBFED|
|on/normal|ABFCDE|ABCDFE|ACBDFE|

Low/high fix assumed ranges at endpoints. Middle places change. Excluding D’s extra palm stroke shifts corrected normal error by <0.01 mm.

## Calculated · along-stroke lag, all machines

|After tuning|Median mm|95th mm|Opposite direction %|
|---|---:|---:|---:|
|Start short|1.00|2.90|9.4|
|End long|1.11|2.85|9.4|

## Inputs and limits

|Machine|Assumed load path, dimensions from mach.py (mm)|Calculated median/peak sag, mm|
|---|---|---:|
|A|344 span, 48×6 plate over 106|1.56/1.79|
|B|356 ceiling, paired 4×20 brackets, 110×7×14 arms|0.17/0.23|
|C|20×40 column, two 140×30×12 links|0.45/0.92|
|D|389 rails, quarter-ring radius 124.5, 58×20×8 slide|0.14/0.15|
|E|7.5 mm sourced, scaled by (mass/0.3)×(reach/343)³|0.77/1.33|
|F|369 bridge, 45×5×5 horns, Ø3.5 spokes|0.55/3.97|

Cantilever bend FL³/(3EI), supported bend Fa²(L−a)²/(3EIL), I=bh³/12 or πd⁴/64. Support assumptions matter. Removing tube pull cuts F’s uncorrected normal 95th to 2.46 mm.

|Inputs|Values|
|---|---|
|Sourced aluminium, assumed plastic/plywood E, MPa|69000, 1500–3000, 10000|
|Assumed head masses A–F, kg|0.45/0.15/0.25/0.35/0.12/0.20|
|Assumed lag model|10 mm/s, 80% compensation, 15% run variation|
|Assumed sampling|50 builds × 10 drawings per case, ≤0.45 mm spacing|

Hand-frame finite differences include rod closure and reversal slack. Edge displacement adds projected height×tan(tilt) and half the width change to sideways error. Correction replaces slow biases but leaves slack, deadband, later motion and paste variation. Large deflections, assumed motion and perfect camera access limit accuracy. Contact forces are unknown.

## Calculated checks

|Test|Outcome|
|---|---|
|Initial failures|A reseed shifts 5.1–8.5%, zero-error share rounding|
|Balanced hose directions, all pairs, bounded shares|12/12 passed|
|Maximum median/95th/repeat shift, doubled runs|2.94%/1.88%/2.91%|
|Same, new seed|1.50%/2.78%/2.44%|
|Observed maxima|Unstable, up to 12.2% change|

