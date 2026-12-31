# Hardware & Inventory

> **Updated Dec 31, 2026:** the machine is now a [CoreXY frame with a rolling cradle](09-corexy-cradle-design.md). A working Longer LK4 3D printer is also owned, and its motors, control board, power supply and frame parts are planned for reuse. The SO-ARM101 is no longer the drawing machine, and both arms have an unsolved teleop or voltage issue.

_Source: "Henna extrusion system with robotic arm" chat, Nov–Dec 2026._

## Fabrication and tools

- Bambu Lab X2D printer. Filament on hand: Black PLA, Pink PLA Alloy (Tough PLA), Inland Clear TPU (30 MPa).
- Maker space access: more Bambu printers and a wood CNC.
- Soldering iron, digital calipers.
- CAD: Fusion 360 and Onshape (beginner).

## SO-ARM101 arm

- Standard SO-ARM101 kit (not Pro). Kit power supply and bus-servo adapter board (Waveshare) are on hand.
- Six Feetech STS3215 servos, about 1.4 N·m stall at 5 V. Exact servo variant (7.4 V vs 12 V) still unconfirmed.
- Sources: TheRobotStudio SO-ARM100 GitHub (CAD/STEP, includes SO-101), Seeed Studio wiki, Hugging Face LeRobot docs.
- **Payload is not published.** Estimates:
  - 300 g at ~30 cm reach ≈ 0.88 N·m on the shoulder, while the shoulder holds ~0.5–0.7 N·m continuously.
  - **Target tool mass ≤150 g; 200 g hard cap.** The earlier 250–500 g assumption is too high for precise work.
- **Accuracy:** ~4096 encoder counts/rev, so one base count ≈ 0.38 mm at 25 cm, plus gear backlash. Expect ~±1 mm. Accuracy worsens at full reach; keep the work area close and low.
- Height (Z) error matters more than XY error, so the nozzle needs a floating/compliant mount.

## Electronics inventory

| Part | Qty | Use in HTM |
|---|---|---|
| 28BYJ-48 5 V stepper (+ ULN2003 board) | 1 | **Main pump motor.** ~64:1 gearbox, ~2048 steps/rev, ~33 g. Suspected dead (see 04). |
| L298N motor driver | 2 | Can drive FA-130 motors (~2 V drop). |
| L293D | 1 | Backup driver for the 28BYJ-48. |
| SG90 micro servo | 3 | Pinch-valve cutoff, or rack-and-pinion backup pump. |
| FA-130-style brushed DC motor (1.5–6 V) | 6 | Only with ~300:1 reduction plus turn counting. Last-resort actuator. |
| Hall sensor (49E/KY-024) | 1 | Plunger homing, or counting turns. |
| IR obstacle sensor | 1 | End-of-travel or "hand present" check. |
| 5 V relay (SRD-05VDC-SL-C) | 2 | Software motor-power kill (not a substitute for an e-stop). |
| Arduino Uno R3 | 1 | **Pump controller for v1.** |
| ESP32 | 2 | Alternative pump controller. |
| ESP8266 | 1 | — |
| Raspberry Pi **Pico** | 2 | Spare microcontrollers (the brief's "Pi Zero" was actually Pico). |
| OLED 1.3" | 5 | Status display. |
| Active buzzer | 1 | Alerts. |
| Power MB V2 (Elegoo) | 1 | 5 V rail for the stepper. |
| MT3608 boost module | 9 | Low-current rails only. |
| PN2222A, 1N4007, joystick, PIR, tilt switch, nRF24L01+, photoresistors, DS1307, 74HC595, speaker, prototype board | various | Not needed for v1 (joystick maybe for manual jogging). |

## Probably need to buy (beyond the materials list)

- Physical e-stop button, limit switches, a proper 5 V/12 V supply (later, before arm integration).
