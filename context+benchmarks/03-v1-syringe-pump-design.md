# v1 One-Motor Syringe Pump

> **Updated Dec 30, 2026:** see [08-current-design.md](08-current-design.md) for the current layout and lead screw plan. The head-cutting steps below no longer apply.

_Source: "Henna extrusion system with robotic arm" chat, Nov–Dec 2026. Numbers are estimates; confirm on the bench._

## How it works

The motor turns a threaded rod. The nut in the carriage can't spin, so it slides along the rod and pushes the syringe plunger. Rod and syringe sit side by side (motor low, syringe high, carriage links them).

```
 28BYJ-48 ─ coupler ─ [608 bearing] ═══ M6 threaded rod ═══►
                                         │ nut carriage (slides in slot)
                                         ▼ pushes
                        ┌──── 5 mL Luer-lock syringe ────┐── Luer tapered tip ▼
```

## System layout

```
Laptop ──USB──► Waveshare bus-servo board ──► SO-101 arm (motion)
   │
   └──USB──► Arduino Uno ──► ULN2003 ──► 28BYJ-48 ──► M6 rod ──► syringe plunger
                  ├──► SG90 / gripper servo (optional pinch-valve cutoff)
                  ├──◄ Hall / IR (plunger home)
                  └──► Relay (motor power kill)
```

One stroke: start extrusion (with pre-push) → move along path → stop → retract.

## Parts

| Part | Status | Note |
|---|---|---|
| 28BYJ-48 stepper + ULN2003 | Have (test pending) | ~33 g |
| Arduino Uno | Have | `Stepper`/`AccelStepper` libraries |
| 5 V power | Power MB V2 | Never power the motor from the Uno 5 V pin |
| M6 bolt | Have | See below |
| M6 nuts ×4, washers ×4 | Buy | Jam nut stopper + carriage nut |
| 608 bearing | Buy | Takes plunger back-force off the gearbox |
| 5→6 mm coupler | Print (PETG) | Motor shaft 5 mm, rod 6 mm |
| 5 mL Luer-lock syringes | Buy | Must be Luer **lock** |
| Tapered Luer-lock tips 18/20/22G | Buy / have | Start 18G |
| Frame + carriage | Print | PETG preferred (see 06) |

## Rough numbers (M6×1.0)

| | M5 (original plan) | **M6 (chosen)** |
|---|---|---|
| Travel per turn | 0.8 mm | 1.0 mm |
| Push force (est.) | ~40–45 N | **~32–36 N** (~3 bar on 5 mL) |
| Top flow (~15 rpm, 5 mL) | ~1.3 mL/min | **~1.7 mL/min** |
| Plunger travel per step | 0.4 µm | **0.5 µm** |
| Nut across flats | 8 mm | 10 mm |

- Henna lines need ~0.05–0.5 mL/min, so plenty of margin.
- Module mass with paste ~80–110 g, under the 150 g wrist target.

## Lead screw: the M6 bolt

- Measured: 6.0 mm diameter; 10 threads = 9.84 mm → **M6×1.0 coarse**, standard nut fits.
- Bolt in use (second photo): ~0–50 mm head + smooth shank, ~110 mm of threads (≈100 mm nut travel; 5 mL needs ~45 mm, 10 mL would fit too).
- (An earlier bolt had a fixed dome nut and only ~55–65 mm of thread; set aside.)
- **Cut only the head** (vise, ~2 mm below the head, file flat, deburr). Or skip cutting with a printed coupler that has a pocket trapping the head.
- **Order along the rod:** motor → coupler (~20 mm of smooth shank) → 608 bearing on the smooth shank where threads start → M6 washer + nut + second nut tightened together (jam nut) against the bearing to take the paste back-force → carriage nut on threads → syringe plunger.
- Trim extra shank once the frame is printed.

## CAD dimensions

| Feature | Size |
|---|---|
| Bearing sleeve | 8.0 mm OD; ID = measured shank Ø + 0.1 mm (shank often ~5.3 mm, **measure**); length ~7 mm |
| Nut pocket | 10.2 mm across flats, 5.2 mm deep |
| Rod clearance holes | 6.4 mm |
| Washer between stop and bearing | M6 (8 mm OK); bears on the inner ring |
| Thread length needed | ≥80 mm (60 mm stroke + nut + bearing) |

- Print a small test piece for every fit (FDM holes come out 0.1–0.2 mm small).

## Build order

1. Print frame and carriage; bench-test pushing by hand, then with the motor.
2. Uno sketch with commands like PUSH (steps, speed), PULL (retract), STOP.
3. Draw lines on paper by sliding paper under a fixed tip (no arm) to find tip size, speed, retraction.
4. Mount to the arm: bench + short tube, or straight onto the wrist.
