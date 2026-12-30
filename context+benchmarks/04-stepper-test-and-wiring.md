# Stepper Test & Wiring

_Source: "Henna extrusion system with robotic arm" chat, Nov–Dec 2026._

## Status

- Test run attempted with the 28BYJ-48 + ULN2003. **Motor did not appear to work.**
- Not yet confirmed dead: run the LED diagnostic below before buying a replacement.

## Wiring (ULN2003 board)

| Connection | Status |
|---|---|
| IN1→D8, IN2→D9, IN3→D10, IN4→D11 | ✅ Correct (PWM "~" pins don't matter) |
| Driver + / − → Power MB V2 5 V / GND | ✅ Correct |
| Uno GND → power module GND | ✅ Correct (all grounds shared) |
| 5 V → Uno **VIN** | ❌ Wrong. VIN needs 7–12 V (goes through the regulator); 5 V in gives ~3.5–4 V and random resets. **Power the Uno from USB.** |

- Power MB V2 jumper must be on **5 V**, not 3.3 V.
- A 9 V battery drains fast with a stepper; fine for a short test, use a 7–12 V wall adapter for real use.

## Test sketch

```cpp
#include <Stepper.h>
Stepper m(2048, 8, 10, 9, 11);   // ULN2003 on pins 8-11: note 10 before 9
void setup(){ m.setSpeed(10); }  // keep speed <= 10 rpm
void loop(){ m.step(2048); delay(1000); m.step(-2048); delay(1000); }
```

- With an **L293D** instead: leave the red wire off; orange+pink on one output pair, yellow+blue on the other; use `Stepper m(2048, 8, 9, 10, 11);`.

## Diagnostic

| What you see | Likely cause | Fix |
|---|---|---|
| LEDs blink, motor silent | Motor not powered | Jumper on 5 V, battery charged, white plug fully seated |
| LEDs blink, motor buzzes/shakes | Pin order wrong or too fast | Use `8, 10, 9, 11`; speed ≤10 |
| No LEDs | Uno not running code | Power from USB, re-upload sketch |
| All checks pass, still no motion | Motor or driver broken | Buy a 28BYJ-48 + ULN2003 5-pack (~$10–13) |

## Backup actuators from owned parts

| Option | How | Trade-off |
|---|---|---|
| 1. SG90 servo (best backup) | Printed rack and pinion (10 mm gear pushes a toothed bar) | ~15 mm stroke ≈ 1.5–2 mL from 5 mL syringe; jerky, weaker |
| 2. Gripper STS3215 | Same rack and pinion | Strongest, syncs with arm; lose the gripper |
| 3. FA-130 + printed worm gear | ~300:1 reduction, Hall sensor counts turns | Most work; last resort |

L298N, relay and PN2222A only switch motors; they can't act as actuators.

## Test log

| Date | Test | Result |
|---|---|---|
| late Nov 2026 | 28BYJ-48 spin test (Uno on VIN at first) | No motion; LED diagnostic pending |
