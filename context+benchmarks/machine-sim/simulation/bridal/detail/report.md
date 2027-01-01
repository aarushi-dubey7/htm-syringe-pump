# Can A2 draw bridal henna?

**Enough thrust, unproven stops.** Try a 0.50 mm tip at 6 mm/s, air-free, with the pinch valve primed. Target 0.60 mm lines and at least 0.40 mm **clear after spreading**. Keep relative placement and net end mismatch each within 0.15 mm standard deviation (σ), with negligible bias.

Sourced from brief — fine cones 0.32–0.52 mm, bottles 0.5/0.7/0.9 mm. Assumed five-particle rule — wet-sift to ≤0.10 mm including clumps. The 0.40 tip needs ≤0.08 mm. None handles 0.20 mm reliably by this rule.

## Calculated flow

Assumed exit speed equals travel speed, so flow equals opening area times speed. Width is 1–1.5 times bore. A2's assumed 1 mm standoff requires a free strand. Bridging is unverified. Integrated circular Herschel–Bulkley flow through the 30 mm taper, tube and full barrel, ignoring slip and entry losses.

Calculated at assumed 80 Pa yield, K=30 Pa·sⁿ, n=0.4. Cells give **µL/s · kPa · plunger N** before seal drag.

|Bore → width, mm|4 mm/s|6 mm/s|10 mm/s|
|---|---|---|---|
|0.4 → 0.40–0.60|0.50 · 33.9 · 5.59|0.75 · 36.1 · 5.96|1.26 · 39.4 · 6.50|
|0.5 → 0.50–0.75|0.79 · 33.2 · 5.49|1.18 · 35.4 · 5.85|1.96 · 38.7 · 6.40|
|0.6 → 0.60–0.90|1.13 · 32.9 · 5.43|1.70 · 35.1 · 5.80|2.83 · 38.5 · 6.35|
|0.8 → 0.80–1.20|2.01 · 32.7 · 5.39|3.02 · 35.0 · 5.78|5.03 · 38.5 · 6.35|

Calculated across paste corners, 10.9–125.6 kPa and 1.8–20.7 N. NEMA17/M6×1 gives 126 N assuming 0.10 N·m running torque, 20% efficiency. Allowing 5 N drag leaves ample margin for unclogged flow.

## Calculated timing at recommended settings

Assumed tube/tip volume expansion 10%/1% per MPa stores 0.491/0.009 µL. Isothermal air sits upstream. Without valve, storage fills against rising flow and drains down to yield.

|Air mL|Stored air compression µL|Cold start to 90% s|Stop to 10% s|Tail equivalent mm|
|---|---|---|---|---|
|0|0|0.56|0.40|1.33|
|0.05|13.0|14.0|8.07|27.7|
|0.20|51.8|54.4|31.1|107|

An ideal primed pinch 15 mm upstream isolates the upstream tube and any air. Distal restart/stop take 1.25/1.42 ms plus actuator time. The first cold start still takes the times above. Tenfold stiffer or softer tubing changes the air-free cold start to 0.066 or 5.51 s. Actual squeeze, stringing and compliance are unknown. A2's separate 0.5 s lag assumption leaves 0.60 mm mean overshoot after 80% compensation, already excessive.

## Calculated legibility

Independent Gaussian stroke offsets and widths vary smoothly over 10 mm. Relative σ measures the difference between neighbours in the hand frame. End σ measures signed axial mismatch per join. Dots move along their row. Pass requires <2% neighbouring 10 mm pieces touching and <5% round joins open beyond 0.3 mm or overshooting beyond 0.5 mm. Exclude intentional crossings.

Largest tested relative σ (mm), assumed 0.15 mm end σ. Entries show 8%/15% width variation.

|Width ∖ gap|0.4|0.6|0.8|1.0|1.5|
|---|---|---|---|---|---|
|0.5|.15/.15|.2/.2|.3/.3|.4/.3|.4/.3|
|0.8|.15/.10|.2/.2|.3/.3|.4/.4|.5/.5|
|1.0|.15/.10|.2/.2|.3/.3|.4/.4|.5/.5|

|Assumed level|Width/gap mm|Calculated σ ceiling at 8%|
|---|---|---|
|Simple|1/1.5|0.50 mm|
|Medium|0.8/0.8|0.30 mm|
|Bridal|0.5/0.4|0.15 mm|

At target, 8% variation gives 1.01% merges, 0.85% dots touching and 0.043% bad joins. At 0.20 mm placement σ, merges reach 4.71%. At fixed 1 mm pitch, spreading to 0.75 mm raises merges to 9.84%. Flush joins without cap overlap fail at 0.20 mm end σ (7.30%). These are local risks. A2's actual relative error remains unmeasured.

Print `patterns.png` at 152 mm wide and check its 10 mm bar.

## Paper test

1. Sift, de-air and fill the syringe. Prime over paper.
2. Rest the plunger on a tared kitchen scale. Press the barrel down. Record sliding drag separately.
3. At target flow, advance 0.1 mL in 85 s. Convert scale grams to newtons by multiplying by 0.00981.
4. Draw timed paper coupons at all three speeds and 1 mm clearance. Film starts and stops with and without pinching.
5. Measure settled widths, gaps and tails against a printed ruler. Count clogs, merges and failed joins. Paper cannot establish skin spread.

All 14 tests passed. Doubling and reseeding changed sampled checks by ≤0.81%. Full sweeps and assumptions are in `results.json`.
