# SO-ARM101 henna extruder · design review

**Use the existing bench pump as a measurement tool first.** Test a direct tip, then fit the shortest workable hose and repeat the same pattern. B is the recorded integration direction. A is the fallback if the hose fails and loaded motion passes. C is a separate feasibility study. No purchase, final CAD or human use is approved here.

The [imported project notes](https://github.com/aarushi-dubey7/htm-syringe-pump/tree/382acad1595057d5c0208bcb84bac0cb9ac0a93b/context%2Bbenchmarks) and builder inventory describe the starting point. All scenario dimensions, masses, timings, limits and estimates below are **[UNVERIFIED — VERIFY BEFORE ORDERING]**. They are hypotheses or proposed tests, never bench results.

## Baseline and open issues

The bench v1 has an Uno R3, ULN2003 and 28BYJ-48 driving an offset screw carriage. Prove motor motion and loaded thrust before considering a larger stepper. Confirm the actual bolt, nut and smooth shank together. A previous M6 × 1 report conflicts with a failed nut fit. The old M5 illustration cannot set the nut pocket. Verify the 5 mL syringe, actual bore, flange, stroke, tip opening and retention before sizing the printed parts. See [mechanisms](MECHANISMS_GUIDE.md).

The builder reports a Standard 5 V system. Photograph the follower servo suffix, controller revision and supply output label. The [arm reference](https://github.com/TheRobotStudio/SO-ARM100/blob/141aea7bcac2744d92998e30268c413202a56f96/README.md) describes 16.5 kgf·cm stall at 6 V for the 7.4 V family and 30 kgf·cm at 12 V for the other variant. The [Feetech catalog](https://www.feetechrc.com/Data/feetechrc/upload/file/20230218/%E4%BA%A7%E5%93%81%E6%89%8B%E5%86%8C20230217.pdf#page=12) lists a generic STS3215 rated at 5 kgf·cm at 7.4 V. None establishes continuous capacity on this 5 V arm. Never change voltage based on a family name. Calibration record, servo suffix, loaded accuracy, motor health, paste force and final drawing envelope remain open.

## Three Onshape configurations

| Variant | What rides on the wrist | Reversal and print risks | Cleanup |
|---|---|---|---|
| A · direct | Compact geared stepper, screw, small syringe and cradle | Gear and nut play. Print stiff aligned guides. Motor heat and cantilever load move with arm. | Short disposable wet path. Cartridge swaps disturb the tool datum. |
| B · remote | Tip bracket, fitting and supported hose loop | Bench frame is easier to stiffen. Hose pressure storage delays reversal. Hose drag varies with pose. | Largest wetted volume. Provide removable tubing and accessible connections. |
| C · bus | Additional matched servo, rack or screw and cartridge | Servo lash plus rack clearance. Rack needs guidance. Screw needs confirmed multi-turn travel. | Short wet path. Keep paste away from gears and connectors. |

### Full horizontal reach screening

For gravity, the component about a joint axis is **axis · (r × mg)**. Use 9.81 m/s². The [follower URDF](https://github.com/TheRobotStudio/SO-ARM100/blob/141aea7bcac2744d92998e30268c413202a56f96/Simulation/SO101/so101_new_calib.urdf) gives shoulder-to-elbow and elbow-to-flex origin distances of approximately 116 and 135 mm. Aligning the links horizontally gives a conservative lever bound before checking joint limits. Add the assumed flex-to-tool-CoM distance for each row. Roll uses only the transverse eccentricity. The worst projections need not occur together.

| Scenario | Loaded mass estimate | Flex / roll offsets, mm | Flex / roll, N·m | Elbow, N·m | Shoulder, N·m | Shoulder reserve at illustrative 0.25 N·m remaining |
|---|---:|---:|---:|---:|---:|---:|
| A | 110 g | 90 / 20 | 0.097 / 0.022 | 0.243 | 0.368 | −0.118 N·m |
| B | 35 g | 75 / 10 | 0.026 / 0.003 | 0.072 | 0.112 | +0.138 N·m |
| C | 145 g | 100 / 25 | 0.142 / 0.036 | 0.334 | 0.499 | −0.249 N·m |

A uses the upper imported estimate. B assumes 20 g bracket plus 15 g of tip, fitting and carried line. C assumes a 55 g servo plus 90 g of other parts. Replace with weighed full and empty assemblies. Treat the 150 g goal and 200 g ceiling as project screening criteria only.

The 0.25 N·m example is a sensitivity test. **Actual margin is unknown.** For each joint subtract retained arm gravity, added tool gravity, acceleration, hose and contact moments from verified allowable torque at the actual duty cycle. Avoid double counting removed gripper parts. With B even a hypothetical 0.5 N perpendicular pull at 0.326 m costs 0.163 N·m and erases the example reserve. Measure hose pull at the extremes. Require positive reserve throughout and verify sag, repeatability and temperature under representative loads before integration.

## Paste calibration on a flat practice board

1. Use a consistent batch of premade paste. Record age, temperature, nozzle type and measured opening. Fill from the back in small portions, gently tap out air, seat the piston and purge into waste until the strand has no visible gaps. Trapped air acts like a spring. Stop and inspect a blocked tip with pressure relieved.
2. Compare tapered Luer-lock and blunt dispensing tips, starting with 18G then 20G and 22G where available. Use the same syringe and travel speed. Finer tips may clog or demand higher force. Record breakaway and sustained force separately. Check published working pressure ratings for every wetted component and define the cutoff below the weakest rating before pressurized trials.
3. Measure unloaded plunger friction and bore D. Area A = πD²/4. Estimate paste pressure from (loaded force − friction)/A. Calibrate delivered mass over timed runs. Divide by measured density to report volume. Use longer runs when the reading approaches scale resolution. Screen the original 0.05–0.5 mL/min range. Treat paste as shear-thinning until characterized. Fit measured speed-to-flow curves rather than assuming a fixed viscosity.
4. Compare direct with the actual B route at identical flow. Tube fill volume = π ID² L/4. A 300 mm × 2 mm ID line holds 942 mm³ or 0.94 mL, nearly a fifth of 5 mL. At 0.5 mL/min initial filling alone takes about 113 s. This is distinct from restart lag once primed. A smaller ID cuts waste but increases resistance. Compare stiff PTFE and flexible silicone for drag, swelling, startup and tail length. Remove or replace the wetted line before paste dries.
5. Start at zero compensating prime and retract. Film ten starts and stops against a scale. Record command, first flow, final flow, tail length and next-start gap. Increase prime by the smallest repeatable measured displacement until starts are continuous. Increase captured-plunger retract in the same increments until tails disappear without sucking air or causing the next gap. Repeat at corners, after pauses and at low fill.
6. Command Q = deposited cross-section × measured path speed. Fit cross-section from volume per length. For example 0.2 mm² × 10 mm/s gives 2 mm³/s or 0.12 mL/min. Halve flow at half speed. Only after fitting lag try bounded Q + K·dQ/dt, with K in seconds. Limit reverse moves independently. A 100 ms delay at 10 mm/s displaces a start by 1 mm.
7. Set standoff with a gauge and map the board plane. Compare repeated lines across the corners. Later, test a height map or travel-limited spring with measured preload on curved fixtures. Compliance can accommodate Z error but also changes standoff. No human trials.

## Motion and power contract

SVG units → scaled board paths → curvature-limited speeds, lifts and flow → calibrated robot frame → IK → collision and timing checks → synchronized queues. Use the [matching model pair](https://github.com/TheRobotStudio/SO-ARM100/tree/141aea7bcac2744d92998e30268c413202a56f96/Simulation/SO101) so101_new_calib.urdf and so101_new_calib.xml only after matching calibration convention. Old calibration variants exist. Use [LeRobot follower code](https://github.com/huggingface/lerobot/blob/main/src/lerobot/robots/so_follower/so_follower.py) and [calibration instructions](https://huggingface.co/docs/lerobot/so101). Model five pose joints plus gripper. Constrain position and tip direction, leaving axial spin free where possible. Reject unreachable or singular segments and joint jumps. Validate FK against measured fiducials. Deterministic paths allow replay and endpoint checks without training data.

Replace the gripper model as appropriate. Use the measured wrist-to-tip transform, inertia, center of mass and collision envelope. Solve flange pose as desired tip pose multiplied by inverse tool transform. Confirm axis directions with a dry waypoint before enabling flow.

The host owns the arm bus. A separate USB pump controller owns step timing. See [ADR-002](DECISIONS.md). Isolate motor power branches and avoid backfeeding USB. Share signal reference only across non-isolated interfaces. Separate motor wiring from sensing. Validate current limits, branch protection, local decoupling and rail droop with both loads. Require independent directional home and empty limits, jam protection and a hardware stop independent of firmware. Support the arm against collapse during power loss and account for stored paste pressure. Reset never starts motion. See [OSHA robot guidance](https://www.osha.gov/enforcement/directives/std-01-12-002) and the [electronics handoff](ELECTRONICS_GUIDE.md).

## Proposed gates

| Phase | Pass evidence before proceeding |
|---|---|
| 0 · simulation | Replay line, corner, circle and lifted travel in MuJoCo. Zero collisions, limit violations or unreachable samples. Confirm calibrated model and log per-joint margins or flag blocked. |
| 1 · pen | On paper repeat each path five times. Provisional maximum centerline error 1 mm on large patterns, zero board strikes. Include reversed approaches. |
| 2 · bench | Ten repeated starts and stops per finalist. Target 0.5–1 mm line width, no skips, tails and start errors ≤1 mm, no leak or stall. Compare hose versus direct. |
| 3 · integration | Repeat the same targets at center and edges. Demonstrate safe abort on disconnect, stale queue and limit activation, no unintended restart. Save logs and approve only for fixtures. |
