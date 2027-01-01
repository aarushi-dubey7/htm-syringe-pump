# A2 motion control for a bench prototype

**Choose (c), one ESP32.** It gives CoreXY, pump and valve one clock. For every proposed rating, pin, timing assumption and mechanical response in these files, **check on the real part**. The design requires additional hardware.

## Controller choices

- **(a) Stock LK4.** Put A/B, lift and pump together. Roll needs two ESP32 outputs plus enable, two more for servos and a Hall input. Verify CoreXY, extrusion interlocks and queue behavior. Command acceptance may precede motion. Independent valve timing could miss 20 ms.
- **(b) Reflash LK4.** Verify schematic, processor, timers and firmware recovery. A fifth driver needs two spare outputs plus enable (possibly shared), servos need two timed outputs, sensing needs six inputs before added feedback. I’d switch if one planner supports all five axes, live corrections and synchronized valve edges under measured load.
- **(c)** Reuse four removable, documented A4988 carriers or buy four. Add the NEMA17 and standalone TMC2209 for pumping. Target classic WROOM-32 without PSRAM. Reserve USB serial. Allocate 19 more pins (10 STEP/DIR, two PWM, two I²C, watchdog, four inputs). Add U1 for enable and slow inputs, U2 for servo signals. Remap if board markings differ.

## Pulse and transport plan

Assume 200 steps/rev, 1/16 microsteps and 20-tooth pulleys at 2 mm pitch. A/B = X ± Y gives 80 pulses/mm and 679 Hz worst-case at 6 mm/s. Both screws give 3,200/mm (6.4 kHz at 2 mm/s), 20:40 roll gives 17.78/degree (356 Hz at 20°/s). Use a 40 kHz hardware timer with fractional accumulators, 5 µs high, ≥5 µs low and 5 µs direction setup/hold. Verify pulses with an oscilloscope. Meter pump steps from corrected distance. Calibrate volume by weighing.

Send sequenced, timestamped 48-byte frames with CRC every 20 ms at 115200 8N1. Synchronize clocks and bound drift. Queue motion 180 ms ahead. Advance valve commands three aligned 20 ms PWM periods. Apply fresh camera trims on the next 5 ms tick outside that queue.

Run `python3 sim.py` then `python3 -B -m unittest -v`. Ordinary corrections took 55–80 ms. With 100 ms spikes, 95% arrived at the planner within 115 ms, all within 150 ms versus 220 ms queued. At 6 mm/s, 200 ms means 1.2 mm. Offline replay missed zero deadlines in 20 s (14.83 ms minimum margin). A 100 ms queue missed 140. Worst replay pump/XY edge difference was 1.60 ms, valve error 16.39 ms assuming 45–75 ms travel. Slower travel failed at 40.69 ms. **Live logic would stop at 400 ms** because the previous exposure aged out. Replay held observations up to 250 ms between updates. Resolve these stalls before continuous use. Measure capture delay. Film valve travel and fluid onset.

## Power and isolation

Estimated typical / simultaneous peak amperes at 24 V, excluding inrush

| Branch | Typical | Peak |
|---|---:|---:|
| Five drivers, supply side | 1.75 | 4.50 |
| Two servos via 85% buck | 0.17 | 0.74 |
| 24 V strip | 0.30 | 0.50 |
| Relay controls | 0.10 | 0.20 |
| Total | 2.32 | 5.94 |

Allow 56/143 W. Require verified enclosed 24 V ≥8 A, regulated 5 V 5 A buck (servo pair 0.7/3 A), separate USB logic 5 V 0.25/0.5 A. Use wiring.csv for branch protection and 16 AWG trunk. Verify DC interruption, fault clearing, inrush, bundled wire heating and voltage drop.

The 22 mm latching button S0 directly opens motor and servo positives. Contact three trips reset module R1 and contactor K1. Unlatching alone must never restart motion. Reject buttons lacking specified DC ratings. Measure rail decay and coast. Isolate USB and supply before rewiring.

## Loss of power and faults

Assume XY coasts, lift can drop, lean swings, cradle rolls and pump pressure persists. Fit a lift catch, lean detents, restrained roll with stops, breakaway tip and spring-closed pinch decoupled from stalled gears. Closure is meant to block the 2 mm bore. Leave an open withdrawal path without straps. Verify unpowered withdrawal using a dummy hand at every extreme.

Latch faults, halt steps, flush queues, request closure, disable drives and cease watchdog pulses. Require manual reset and rehome.

- Trip on camera loss, exposure age ≥200 ms, hand shift >3 mm, late frame or 150 ms laptop silence. USB loss or controller freeze drops K1 through the independent watchdog.
- Trip on unexpected limits, position mismatch or missed servo feedback deadline (valve by gate +20 ms, lean before descent). Open-loop stalls can escape detection. Add encoders before relying on stall detection.
- On skin contact the tip is meant to release and open K1’s hardwired control loop. Press S0 on unexpected contact or motion.

## Start empty

1. Disconnect loads. Check polarity, coils and stop operation. Set each current limit from motor rating, sense resistor and carrier instructions. Retest under dummy load with cooling. Boot disabled. Confirm sensors, camera timestamps and watchdog. Release S0, reset R1, then arm separately.
2. Mechanically establish Y ≥0. Home lift clear, XY, roll Hall and unloaded pump slowly with travel timeouts and backoff. Leak-test. Set light lean preload against each stop.
3. Check every interpolated move and correction. Require Y ≥0 mm whenever lift exceeds 60 mm. Raise lift above the measured swept envelope before roll or lean (−50°, 0°, +50°). Limit roll to −45°…+15° palm down, −15°…+45° palm up.
