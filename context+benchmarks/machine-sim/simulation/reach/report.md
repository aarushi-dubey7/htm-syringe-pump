# Henna machine reach and cost

**D reaches the most skin in one session. E reaches the most across two sessions and has the best chance of costing under $150.** D also reaches more hand-edge area in one session than any other machine manages in two.

## Calculated reach

Area percentages below cover the medium hand. “Both” counts each point once across palm-down and palm-up sessions. Camera percentages use only reached points. [The chart](chart.png) shows all sizes and regions. [Full results](results.json) include marginal reach, misses and camera visibility for every region.

|Machine|Sessions|Reached|Marginal|Angle|Travel|Collision|Camera|
|---|---|---:|---:|---:|---:|---:|---:|
|A|Down|34.1|2.9|62.1|0.5|0.3|96.9|
|A|Both|69.5|4.4|24.0|0.8|1.3|96.5|
|B|Down|34.1|2.3|62.7|0.0|0.9|98.6|
|B|Both|69.1|3.8|24.6|0.0|2.5|98.7|
|C|Down|29.7|1.3|68.9|0.0|0.1|90.4|
|C|Both|60.8|1.9|36.9|0.0|0.4|87.5|
|D|Down|66.5|3.1|13.7|7.7|9.1|99.0|
|E|Down|36.3|3.6|58.8|0.0|1.3|96.1|
|E|Both|73.4|8.3|16.6|0.0|1.7|97.2|
|F|Down|30.6|0.6|68.7|0.0|0.1|99.3|
|F|Both|60.7|0.9|36.6|0.0|1.7|99.5|

**Sourced inputs** come from the supplied geometry, checks and brief. I clipped buried faces from the hand mesh, including overlap with the forearm, then sampled by exposed area. Medium used 1,500 points, small and large 800 each. The assumed tip gap is 1 mm.

**Assumed conventions.** Within 45° of vertical defines upper and lower surfaces. The wrist joins the hand, the four distal caps are fingertips and the thumb stays separate. Turning rotates the hand 180° about its length and seats its lowest vertex at support height. The separate forearm stays fixed.

Reached means within 20° of square, marginal above 20° through 30°. A uses the full roll range in 1° steps plus ideal tilt. C and E use all supplied candidates. B, D and F use their supplied inverse solutions. I checked limits and collisions, including neighbouring fingers, then tested sight to the tip at the best aligned clear pose. Either session can supply visibility.

Misses use the furthest successful step. Collision means an aligned pose fit the travel limits but was obstructed. Travel means no solution or no aligned candidate within limits. Angle means no candidate pointed closely enough. These static tests omit continuous motion, skin deformation and camera focus.

## Calculated outside dimensions

The supplied limit is 600 × 500 × 500 mm. All fit, including the phone holder. Dimensions include the shell, side, stop and parked parts. Moving clearances are unverified.

|Machine|Width × depth × height, mm|Height with holder, mm|
|---|---:|---:|
|A|436.2 × 466 × 368|405|
|B|422.2 × 406 × 448|485|
|C|426.2 × 359 × 306|343|
|D|430.2 × 496 × 421|458|
|E|421.2 × 359 × 376|413|
|F|446.2 × 454 × 401|438|

## Calculated cost

Assumed inputs from the brief include henna, independent triangular prices and 10% tax/shipping. Risk adds a 40% chance of replacing belts and wheels at $15–35 before tax, most likely $25, except on E. Each case uses 20,000 draws. Brackets show the middle 90% in USD. Probability pairs give percentages under $150 and $200 respectively. Sample extremes of 0% and 100% are estimates.

|Machine|Reuse median [90%]|Under budgets|Risk median [90%]|Under budgets|
|---|---:|---:|---:|---:|
|A|158 [145–172]|15.7 / 100|166 [147–197]|9.2 / 97.3|
|B|196 [181–212]|0 / 64.7|205 [184–236]|0 / 39.3|
|C|156 [143–170]|23.2 / 100|164 [145–194]|13.6 / 98.3|
|D|188 [174–203]|0 / 91.0|197 [176–227]|0 / 56.1|
|E|133 [117–148]|97.1 / 100|133 [117–148]|97.1 / 100|
|F|197 [181–213]|0 / 63.8|205 [184–237]|0 / 38.8|

## Calculated checks

Nine tests passed, including back and palm access, zero position error, isolated slide and roll errors, and likely totals. Doubling samples and changing seeds moved whole-hand reach by at most 1.0 percentage point, camera visibility by 1.85, price quantiles by 0.27% and budget chances by 1.24 points.

**Regional stability failed** the five-point tolerance for 17 of 264 reach estimates. Fingertips had only 27–46 samples. Reach there shifted by up to 12.1 points and camera visibility by 33.3. Marginal and miss estimates also varied. See `checks.reach.unstable` for every flagged comparison.
