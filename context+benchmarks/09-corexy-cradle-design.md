# CoreXY + Rolling Cradle

_Checkpoint: Dec 31, 2026. This is the chosen machine. It replaces the SO-ARM101 plan in notes 01 to 08. The syringe pump work in [08](08-current-design.md) still applies._

**Nothing here has been built.** Every accuracy and coverage number below comes from simulation, and most of the error values fed into it (wheel wobble, hand movement, henna delay) are assumptions.

## The goal it has to meet

The user picks a design and places it on a picture of their hand on a screen. The machine draws it in natural henna on the front and back of the hand. A camera checks the lines and adjusts while it draws. The target style is **bridal henna**, because it is very detailed and needs precision. It should fit anyone's hand, with the cameras measuring each one.

- **Front hand** = palm side. **Back hand** = knuckle and nail side.
- Front and back are two separate sessions. One hand is done at a time, with a break before the other.
- The finished project is due before May 15, 2027.

## How it works

![Mockups of six machine types; A is the CoreXY frame with a rolling cradle](images/six-machine-mockups.jpg)

_A, top left, is the chosen design. These mockups show layout only and are from before the leaning nozzle was added._

1. **CoreXY frame:** two motors stay fixed on the frame and move the nozzle left-right and forward-back through belts. A third motion lifts it.
2. **Rolling cradle:** the hand rests in a cradle that rolls, which brings the curved sides up toward the nozzle.
3. **Leaning nozzle:** the nozzle leans 50° left or right against hard stops, for skin the cradle cannot turn far enough.
4. **Pinch valve:** a small valve squeezes the henna tube shut at the end of each line.
5. **Cameras:** a phone above sees the whole hand. A webcam near the nozzle watches the line and follows small hand movements.
6. **Steadying the hand:** a pad and a fingertip stop.

## Why it was chosen

Six machine types were compared, each from a different mechanical family. Results are for a medium hand with the printer wheels tightened.

| Design | 95% of the line lands within | Likely cost |
|---|---|---|
| **CoreXY + rolling cradle** | **0.51 mm** | **$145 to $172** |
| Delta with a tilting tip | 0.69 mm | $181 to $212 |
| SCARA with a bent, spinning tip | 0.74 mm | $143 to $170 |
| Orbiting ring | 0.89 mm | $174 to $203 |
| Six-legged platform | 1.11 mm | $181 to $213 |
| SO-ARM101 | 1.57 mm | $117 to $148 |

![Simulated line error for the six designs with worn and tightened wheels](images/six-machine-line-accuracy.png)

**The catch:** it only wins if the old printer's wheels are tightened so they cannot wobble. With worn wheels its line error is 0.93 mm and the delta is more accurate.

## Improved version

The first version covered about 97% of the back of the hand but only 18% of the finger sides and 13% of the hand's edges. The leaning nozzle and the changes above were added to fix that.

**Coverage, medium hand, front and back sessions combined**

| Area | Nozzle within 20° of square | Within 30° |
|---|---|---|
| Whole hand | about 82% | about 89% |
| Finger sides | not reported | 87% |
| Thumb | not reported | 84% |
| Hand edges | not reported | 62% |
| Fingertips | not reported | 43% |

The palm and the back of the hand are nearly fully reached.

**Precision, 95% of the time**

| | Before | Now |
|---|---|---|
| Line edges | within 0.92 mm | within 0.57 mm |
| Line starts and ends | within 2.75 mm | within 0.66 mm |

_This is a later test than the six-machine table, so do not compare 0.57 mm with 0.51 mm directly. Line edges still miss the 0.5 mm target slightly._

**Bridal detail**

![Simulated bridal flower for a normal hand, a restless hand, and a restless hand without tracking](images/bridal-flower-simulated.png)

- Comfortable: 0.6 mm lines with 0.6 mm gaps.
- At the limit: 0.5 mm lines with 0.4 mm gaps, only if the hand stays still.
- A restless hand needs gaps of about 0.8 mm.

## Cost

- **Original budget:** $150 for everything, including syringes, tips, tubing and henna. $200 is the hard cap.
- **First version:** $151, using owned parts at $0.
- **Improved version:** roughly $170, **approved Dec 31**. This is still a rough guess until the parts list is done. The extra over $150 mostly pays for the leaning nozzle and the valve.
- **Reused from the Longer LK4 printer:** four stepper motors, control board, power supply, frame bars, wheels, belts and end switches, if they pass a check.
- **Other owned parts:** ESP32, SG90 servos, M6 rod, filament, laptop, phone and webcam.
- Most prices come from search listings and need checking before buying.

## What is still unknown

- How much the nozzle wobbles on the LK4's real wheels.
- How much a loaded cradle sags and twists.
- How long real henna takes to start and stop flowing. Clean line ends are the least certain result.
- Which motor drives the pump. The parts list reuses four LK4 motors and buys one more NEMA 17.
- Safety: someone qualified should check the machine before it touches anyone's skin.

## Now in progress

The detailed design: a full-size 3D model with real part sizes, a check for clashes and stiffness, then a build order and final parts list.
