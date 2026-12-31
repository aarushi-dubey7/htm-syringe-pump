# v1 Design Review: Concepts, Blind Spots, Solutions

> **Updated Dec 31, 2026:** the machine is now a [CoreXY frame with a rolling cradle](09-corexy-cradle-design.md). The arm-specific notes below are kept for reference. The henna flow notes still apply.

_Source: "Henna extrusion system with robotic arm" chat, Nov–Dec 2026. Numbers are estimates until measured on the bench._

## Key concepts

- **Compliance** = the "spring" between motor and tip (air bubbles, soft tube walls, flexing syringe, flexing printed brackets). More compliance → start delay, ooze, blobs at corners. This is the main thing to fight.
- **Pressure drop** grows with tube length and with 1/d⁴. Paste needs a short, wide path that narrows only at the tip.
  - 1 m × 2 mm tube ≈ 2× the pressure of 0.5 m × 2 mm; 0.5 m × 1.5 mm ≈ 3×.
- **Positive displacement vs pressure-driven:** a stepper pushing a plunger commands a *volume* (predictable); pneumatics command a *force* (output drifts with paste thickness, temperature, clogs). Positive displacement chosen for v1.

## Blind spots found

**Arm**
- 250–500 g payload assumption too high; target ≤150 g tool, 200 g cap.
- ~±1 mm accuracy, so v1 targets ~1 mm lines and large patterns.
- Z error can scrape or break lines; needs a floating nozzle.
- LeRobot is built for teleop/learned policies, not exact paths. Need IK from the SO-101 URDF plus direct servo position commands.

**Fluids**
- Pressure lag and ooze is the #1 fluid problem; a remote tube makes it worse.
- **Liquid-phase migration:** under too much pressure, water squeezes out of the paste and leaves a dry plug ("mystery clogs").
- Slip-fit Luer and push-on barbs pop off. Use **Luer-lock** everywhere.
- Dead volume: a 50 cm × 3 mm tube wastes ~3.5 mL per session.

**Integration**
- Paste-filled tube is stiff and side-loads the wrist differently in each pose.
- Two controllers (arm board + pump MCU). In v1, sync per stroke: start extrusion → move → stop → retract.
- FDM holes print 0.1–0.2 mm small; syringe barrel diameters vary by brand. Caliper-measure and print test pieces first.
- Tool center point must be repeatable after tool or tip swaps.

**Material, cleaning, safety**
- Paste consistency changes over hours; calibrate per session and record the recipe.
- Henna dries at the tip in minutes and hardens in tubes overnight; clean right after sessions.
- A clog can stall the plunger while the arm keeps moving with nothing noticing; needs detection before any hand testing.

## Proven solutions (top picks)

**Extrusion drive**

| Option | Pros | Cons |
|---|---|---|
| A. Remote (bench) pump + tube | Lightest wrist | Most lag/ooze, tube drag, wasted paste |
| B. Wrist pump | Best start/stop, no paste tube, owned parts | More arm load, smaller syringe |
| C. Pneumatic | Light wrist, industry standard | Air is the biggest spring; ~$60–100; v2 at most |

- **Decision:** build one pump module that mounts either place. Start on the bench with a short tube (also the test rig); move to the wrist if lag/ooze is bad. The 28BYJ-48 is light enough that B likely fits under 150 g.

**Stopping ooze**
1. Retraction after each stroke + extra push at start (software only; hurt by gearbox backlash).
2. Pinch valve near the nozzle: a servo squeezes a short soft-tube section. Could reuse the gripper STS3215 (already on the arm bus, so it syncs with motion) or an SG90.

**Nozzle**
1. Buy wetted parts, print only the holder. Luer-lock tapered tips; start 18G (~0.84 mm), then 20G/22G. Hand-drawn henna lines are ~0.5–0.9 mm.
2. **Floating nozzle mount** (pen-plotter style sprung slide or TPU flexure, 3–5 mm vertical float). Biggest single win for v1.

**Clogging**
- Body-art-quality, consistent paste; tip opening ≥5–10× largest particle.
- Smooth taper, short narrow section, no long narrow tubing, no over-pressurizing.

**Drying**
- Park station: tip rests in a cap with a damp sponge; purge a blob before each job.
- Keep syringes capped, short sessions, sugar in the recipe slows drying, flush or discard tip/tube after each session.

**Tube (if using A)**
- Medical Luer-lock extension lines (1.5–3 mm bore, disposable), or PU tube 3–4 mm bore with Luer barbs. Avoid silicone except for a pinch-valve section.
- Manage drag: clip along the arm with slack loops at joints, or hang from an overhead stand.

**Mounting**
- Remove the moving gripper jaw and bolt a tool plate to the static jaw/wrist using existing STEP-file holes.
- Dovetail quick-release with one thumbscrew for repeatable tool position. Tough PLA/PETG frame, TPU flexure, heat-set inserts.

**Calibration drift**
- Each session: extrude 60 s, weigh it (0.01 g scale), update steps-per-mL.

## Reference

- WASP robotic-arm fluid extrusion: https://www.3dwasp.com/en/robotic-arm-3d-printing/
