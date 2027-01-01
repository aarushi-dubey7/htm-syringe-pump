# A2 repeats within 0.5 mm, but line ends get worse

**Keep the pump on the head, use the 15 mm valve position and keep live tracking.** The 50 mm tube more than doubles line-end P95. Even with tracking, 0.4 mm gaps fail. The 0.6 mm gaps pass narrowly. Minute scans fail both.

## Calculated precision in the hand frame, mm

Read before → detailed CAD (50 mm tube), normal/bad motion. **200/200 builds passed** every case. Repeat is paired 3D tip distance P95, independent of tracking. Each build must reach ≤0.50 mm.

Edge P95 includes width and timing on 145 points. Ends use ten starts/stops. Both retain 1 mm lines. σ measures relative sideways spread between parallel 0.5 mm lines 60 s apart. Tables show 0.6 mm gaps (limit 0.20). At 0.4 mm (limit 0.15), σ differs by <0.00015.

### Live tracking

|Hand|Repeat|Edge|Ends|σ|
|---|---|---|---|---|
|Small back|.293→.320|.575/.606→.636/.673|.668/.693→1.741/1.749|.155/.188→.168/.199|
|Medium back|.292→.319|.572/.603→.633/.669|.669/.696→1.744/1.750|.154/.187→.167/.198|
|Large back|.286→.317|.547/.580→.630/.668|.671/.696→1.747/1.753|.153/.186→.166/.197|
|Small front|.283→.315|.541/.576→.629/.666|.657/.683→1.737/1.746|.153/.186→.166/.197|
|Medium front|.282→.314|.540/.574→.626/.664|.661/.690→1.740/1.751|.152/.185→.166/.197|
|Large front|.278→.312|.537/.572→.624/.662|.666/.689→1.736/1.748|.150/.184→.165/.196|

### Camera remeasures between lines every 60 s

|Hand|Edge|Ends|σ|
|---|---|---|---|
|Small back|.674/1.478→.749/1.534|.756/1.511→1.770/2.123|.331/.735→.337/.738|
|Medium back|.671/1.476→.746/1.532|.753/1.506→1.770/2.119|.330/.735→.336/.738|
|Large back|.653/1.467→.744/1.528|.756/1.508→1.773/2.124|.329/.735→.336/.738|
|Small front|.651/1.470→.743/1.530|.745/1.506→1.768/2.125|.330/.735→.337/.737|
|Medium front|.650/1.469→.740/1.530|.746/1.505→1.768/2.124|.329/.735→.336/.738|
|Large front|.648/1.468→.739/1.528|.751/1.507→1.769/2.125|.328/.735→.335/.739|

## Calculated fluid delay beyond valve actuation

Assumptions from `detail/report.md` include air-free silicone plus the full 30 mm taper, 0.5 mm opening, 6 mm/s, 80 Pa yield, K=30, n=0.4. Tube/tip expansion is 10%/1% per MPa. Tail is equivalent line length.

|Tube mm|Restart to 90% s|Stop to 10% s|Tail µL|Tail mm|
|---:|---:|---:|---:|---:|
|15|.080|.091|.058|.297|
|30|.163|.183|.118|.603|
|50|.288|.325|.210|1.069|
|500|7.78|8.71|5.73|29.18|

At 50 mm, varying yield alone from 30–200 Pa gives .269–.323 s restart, .308–.360 s stop and .98–1.22 mm tail. Varying all paste inputs gives .29–4.01 mm tail. A frame pump needs 14.14 s cold. A primed local valve isolates upstream storage. With 80% timing compensation and 15% scatter, medium-back normal tracked ends reach .879/1.199/1.744 mm for 15/30/50 mm.

## Calculated mechanics and checks

Both runs use preload, spring, pad and stop. Tooth counts correct the earlier implicit 3.08:1 reduction to 2:1 before and 3:1 after. MGN12 tilt contributes .026–.064 mm at typical play over 60–150 mm, up to .129 mm before translation. Assuming 8 instead of 12 mm MR115 spacing raises tracked medium-back bad-motion σ from .198 to .212.

At 200 mm/s², peak estimated demand is .046 N·m versus assumed .10 running at ≤125 rpm. With the supplied 27 N/mm plate, lowest XY mode ≈17 Hz nominal, 14.7 Hz worst. Cradle bending could reach 10.5 Hz. Isolated starts should barely show (≤.048 mm). Corners could show (≤.095 mm). Test resonance and drool on paper. Measure bearing spacing. Damping, actual torque, squeeze and spreading are unknown.

All 18 tests pass after fixing a missing flat test pose. Doubling 64 drawings and reseeding changed metrics ≤2.83%. Only the earlier large-front normal 0.4 mm verdict flipped on doubling (.1503→.1498).
