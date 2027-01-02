# CoreXY + Rolling Cradle

_Checkpoint: Dec 31, 2026. This is the chosen machine. It replaces the SO-ARM101 plan in notes 01 to 08. The syringe pump work in [08](08-current-design.md) still applies._

**Nothing here has been built.** Every accuracy and coverage number below comes from simulation, and most of the error values fed into it (wheel wobble, hand movement, henna delay) are assumptions.

## Jan 1, 2027 update

_Nothing here has been built. The results below are simulated or calculated._

- **Dispenser.** Round 3 is finished and replaces rounds 1 and 2 ([design notes](dispenser-sim/v3/DESIGNS.md)). The pump stays behind the beam, is filled with water, and pushes henna from a small pod on the lift. Recommended to build first: a 10 cc barrel with a turning tap. This is not confirmed yet. In simulation the three designs nearly tie, and this one has the fewest parts. An outside review by Codex also said to build it first. Henna stiffness is an unmeasured guess, and it matters most. Lines start with a dot up to about 1.5 mm wide on a 0.6 mm line. The turning tap adds about 45 g to the lift.
- **Moving head mass.** The head weighs about 1.55 kg, not the 0.9 kg assumed in an earlier precision test. That test was rerun. Line precision at drawing speed barely changed (simulated). The code for the rerun is not in the repo.
- **Mechanical design.** The CAD pack, version 3, is finished: 39 parts, a wiring drawing and the relay bench tests. See [cad-pack](cad-pack/README.md). Sizes marked "Measure first" depend on the old printer, which has not been measured.
- **Safety limits.**
  - The pump spring now slips at about 30 N, not 45 to 50 N, because a listed plastic tap is rated for 200 kPa. A new switch stops the pump when it slips.
  - Full lean with full roll the same way is forbidden below 50 mm lift. The earlier simulated limit was about 20 mm.
  - The relay must be open when the Pico is off. Four bench tests come first.
  - The small servo may be too weak for a stiff medical tap, so test the tap first.
- **Cost.** The full machine is now about $437 to $475, or $359 to $397 with supplies that may be at home. Both are over the $200 cap. About $250 still falls a little short of even a version that draws henna on paper. Suggested: buy in stages, starting with a $122 henna test. Not decided. The Dec 31 cost text below is replaced by this.
- **Software.** A plan is drafted and awaiting review. No code is written. See [12](12-software-plan.md).
- **Still waiting on.** Measuring the old printer and its control board label. Confirming the syringe and the turning tap. A budget, the phone model, and whether a spare laptop can run Linux. A 3 minute video from above of a resting hand beside a ruler.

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
4. **Pinch valve:** a small valve squeezes the henna tube shut at the end of each line. _Replaced on Jan 1 by the round 3 dispenser. See the update at the top._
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
- At the limit in this earlier test: 0.5 mm lines with 0.4 mm gaps, only if the hand stays still. The detailed design below did not manage it.
- A restless hand needs gaps of about 0.8 mm.

## Detailed design

![Detailed model: a plywood box with a clear lid, a phone above, a stop button in the middle and the cradle inside the opening](images/detailed-design.png)

_Drawn on Dec 31. It is a computer model, not a build._

A full-size 3D model is drawn and has been through several checks. Those checks led to these changes:

- The two bearings that hold the leaning nozzle steady are further apart.
- The stop button moved to the middle, above the arm opening, so either hand can reach it.
- Covers went over the places where the rolling cradle could pinch fingers or a wrist, and a clear lid was added.
- The phone arm bolts to the metal frame instead of thin plywood.
- The lift rod above the hand is shorter.
- A sealed 24 V adapter replaces the old printer's mains power supply.

**Simulated again with the detailed design:** it reaches about 84% to 89% of the hand over the two sessions. It can draw 0.6 mm lines with 0.6 mm gaps, but only if the camera follows the hand live. Without that, the first version suits simpler designs with gaps of about 1 mm. Gaps of 0.4 mm do not work.

### Wiring

![First draft of the wiring, with the stop button and relay cutting motor power](images/wiring-first-draft.png)

_First draft. Nothing here has been built or tested, so do not wire from it without a check._

- The stop button and a relay cut power to every motor. Motors stay off until the green button is pressed.
- The old printer's board runs four motors: two for the frame, one for the lift and one for the pump. A fifth motor rolls the cradle.
- Two small servos lean the nozzle and work the pinch valve. _The pinch valve is replaced on Jan 1. See the update at the top._

## Cost

_Replaced on Jan 1, 2027. See the update at the top. The figures and options below are from Dec 31._

**The detailed design costs more than the limit.** About $170 was approved on Dec 31, with $200 as the hard cap. The full parts list came out higher. These totals are before shipping and tax, and about a third of the prices are guesses.

| Case | Cost |
|---|---|
| Buy everything, reusing what the old printer can give | about $324 |
| Same, with filament, small servos, a lamp, glue and ties already at home | about $246 |

**Options, not decided yet:**

1. Run a paste test first for about $33: syringe, tips, tube and henna, drawing on paper. It tests the biggest unknown before spending more. This is the suggested one.
2. Raise the limit to about $250.
3. Stay near $190 by turning the cradle by hand, and adding the lid and half the box later.

## What is still unknown

- How much the nozzle wobbles on the LK4's real wheels.
- How much a loaded cradle sags and twists.
- How long real henna takes to start and stop flowing. Clean line ends are the least certain result.
- Whether the software can reliably keep the tip from hitting the hand pad.
- Safety: someone qualified should check the machine before it touches anyone's skin.

## Next

Pick a cost option. Nothing should be bought before that.
