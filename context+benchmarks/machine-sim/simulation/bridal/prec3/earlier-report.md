# A2 repeats within 0.5 mm. The drawn edges still miss that target.

**Low-cost choice** — preload the wheels, tune the pinch valve, fit the soft pad and fingertip stop, reuse the camera for tracking and draw at 6 mm/s. Add springs for the lowest overall A2 edge error. Skipping them costs about 0.03 mm and slightly improves ends here. The earlier assumed spring price was $2–6. Valve and tracking costs are unknown. An existing preloaded A with the other changes is competitive on these strokes alone.

## Calculated full setup, mm

Pairs give normal/bad motion. Edge P95 measures the worse corresponding edge, combining absolute side error plus half-width error with along-line error by Pythagoras. Side measures absolute centreline error across the stroke. Ends use the same edge measure restricted to starts and stops. Repeat measures paired 3D tip distances at fixed load, path and direction. Each build passes if its own repeat P95 ≤0.5 mm.

|Hand|Side median|Side P95|Edge P95|Ends P95|Repeat P95|Pass /200|
|---|---:|---:|---:|---:|---:|---:|
|Small Back|0.143/0.151|0.421/0.445|0.575/0.606|0.663/0.690|0.293|200|
|Medium Back|0.143/0.150|0.417/0.442|0.572/0.603|0.664/0.691|0.292|200|
|Large Back|0.142/0.150|0.414/0.440|0.544/0.578|0.662/0.687|0.286|200|
|Small Front|0.142/0.149|0.413/0.439|0.540/0.574|0.650/0.675|0.283|200|
|Medium Front|0.141/0.148|0.409/0.435|0.536/0.571|0.651/0.680|0.282|200|
|Large Front|0.139/0.147|0.403/0.429|0.532/0.567|0.650/0.675|0.278|200|

## Calculated P95, mm, normal/bad

The six size columns give edge error for small, medium and large hands. Last two give medium-hand ends. Add changes in order, then remove one at a time from full.

|Setup|Back S|Back M|Back L|Front S|Front M|Front L|Back ends|Front ends|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Preloaded A|0.91/1.69|0.92/1.69|0.93/1.69|0.92/1.69|0.93/1.69|0.94/1.70|2.75/3.02|2.77/3.05|
|A2 frame|0.92/1.68|0.92/1.68|0.90/1.68|0.89/1.68|0.89/1.68|0.89/1.68|2.79/3.06|2.80/3.08|
|+ Pinch|0.76/1.56|0.76/1.56|0.74/1.55|0.73/1.55|0.74/1.56|0.74/1.56|0.92/1.65|0.90/1.64|
|+ Pad and stop|0.64/1.04|0.65/1.05|0.62/1.04|0.62/1.03|0.62/1.04|0.64/1.05|0.80/1.14|0.79/1.14|
|+ Tracking|0.61/0.64|0.61/0.64|0.59/0.62|0.58/0.61|0.58/0.62|0.60/0.63|0.77/0.79|0.76/0.78|
|+ Spring|0.59/0.62|0.59/0.62|0.56/0.59|0.55/0.59|0.55/0.59|0.55/0.58|0.81/0.83|0.81/0.83|
|+ 6 mm/s (full)|0.58/0.61|0.57/0.60|0.54/0.58|0.54/0.57|0.54/0.57|0.53/0.57|0.66/0.69|0.65/0.68|
|Omit frame|0.57/0.60|0.56/0.59|0.54/0.58|0.53/0.57|0.53/0.57|0.53/0.57|0.65/0.68|0.66/0.68|
|Omit pinch|0.67/0.70|0.66/0.69|0.64/0.67|0.63/0.67|0.63/0.67|0.63/0.66|1.71/1.72|1.72/1.73|
|Omit pad and stop|0.63/0.71|0.62/0.71|0.59/0.68|0.59/0.68|0.58/0.67|0.57/0.66|0.72/0.80|0.70/0.77|
|Omit tracking|0.61/1.03|0.61/1.02|0.58/1.01|0.58/1.01|0.58/1.01|0.57/1.01|0.70/1.08|0.68/1.07|
|Omit spring|0.60/0.63|0.60/0.63|0.57/0.61|0.57/0.60|0.57/0.61|0.59/0.62|0.66/0.69|0.62/0.65|
|Omit slowdown|0.59/0.62|0.59/0.62|0.56/0.59|0.55/0.59|0.55/0.59|0.55/0.58|0.81/0.83|0.81/0.83|
|Omit preload|1.05/1.07|1.05/1.06|0.89/0.91|0.85/0.87|0.84/0.85|0.77/0.79|1.09/1.10|0.81/0.83|

## What limits accuracy

Calculated medium-back normal edge P95 falls from 0.572 to 0.516 without XY registration error, 0.517 without height error, 0.521 without wheel play or 0.523 without width variation. The finger side reaches 0.696 versus 0.456 on the flower. The frame mainly improves repeatability. On a medium back, preloaded A gives 0.336 mm and 199 passes. A2 gives 0.292 mm and 200 passes. Removing preload leaves 14 passes. Slowing reduces endpoint delay distance but adds 67% drawing time.

Tracking needs visible skin features, calibrated depth and camera transforms at each lean and roll, timestamps, compensation for camera motion and fast gantry response. Assumed 10 Hz observations arrive 0.2 s late. Averaging five frames leaves roughly 0.45 s effective delay. Slip and 0.05 mm tremor remain. On lost lock, stop flow and re-register. Continuing with tracking disabled gives the “Omit tracking” row. False lock could be worse.

## Calculated full setup at high assumed inputs

Upper bounds include stiffer materials and slower 30 s drift. With 5 s drift instead, medium-back bad-motion edge P95 reaches 1.022 mm.

|Hand|Edge P95 mm|Ends P95 mm|Repeat P95 mm|Pass /200|
|---|---:|---:|---:|---:|
|Small Back|0.922/0.925|1.079/1.081|0.476|145|
|Medium Back|0.916/0.918|1.076/1.079|0.475|148|
|Large Back|0.855/0.858|1.074/1.076|0.467|160|
|Small Front|0.857/0.861|1.052/1.055|0.461|164|
|Medium Front|0.852/0.855|1.056/1.059|0.459|169|
|Large Front|0.839/0.842|1.061/1.064|0.453|175|

## Basis and checks

Sourced geometry comes from core, mach and a2. The rail span is 80 mm, head spans 68 × 38 mm. Lean moves the tip 47.5 mm sideways from its pivot, so head roll also changes height. Five strokes contribute 145 equally weighted points including ten ends, all within 30° of square. The earlier four-stroke 0.843 mm reruns at 0.849 mm. The new model intersects the nozzle axis with local skin planes after hand-frame rotation. It assumes 72° finger sides, hand-vertical height errors, RMS stop scatter, ideal one-sided take-up and linear flex. It omits dynamic collisions, paste spreading and skin deformation.

Gravity must beat 1.5× opposing moments. Vertical shifts and front rollers seat. Head roll, yaw, axial play and sideways shaft play stay loose. Calculated old head pitch holds 83–100%. A2 head pitch holds 70–87%, beam pitch ≤1%, beam roll 6–16%. Held seats retain 10% scatter.

All 15 tests pass after fixing saved rounding. Doubling 64 drawings and reseeding moved distances ≤2.86%. **46 pass-rate comparisons failed 5% stability**, eight without preload and 38 at high inputs. High builds share identical repeat parameters, so their counts reflect limited sampling near threshold. See results.json for every case, isolated effects and failures.
