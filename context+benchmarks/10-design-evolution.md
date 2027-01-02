# How the Design and the Process Changed

_Last updated: late Jan 1, 2027. Add a row or section here whenever the direction changes. Older entries stay, so the reasoning is not lost._

## The short version

```mermaid
flowchart TD
    A["1. Gantry<br/>Oct 2026"] -->|"cannot follow the curves of a hand,<br/>and a robot arm was already owned"| B["2. SO-ARM101 arm + pump attachment<br/>Nov to Dec 2026"]
    B -->|"looseness adds up at every joint"| C["3. Only the joints henna needs<br/>Dec 30"]
    C -->|"concepts felt too similar;<br/>optimize for performance"| D["4. Six different machine types<br/>Dec 31"]
    D -->|"most accurate in simulation"| E["5. CoreXY + rolling cradle<br/>Dec 31, chosen"]
```

The design came back to a gantry-style frame, but not to the first idea. The first gantry could not follow a curved hand. This one **rolls the hand and leans the nozzle**, so it keeps the steadiness of a frame and still reaches the curves.

## Design changes

### 1. A gantry (October 2026)

- **Idea:** a small enclosed machine like a 3D printer, with a place to rest the hand.
- **Why it appealed:** steady, simple to position, and easier to package with a henna pump.
- **Why it changed:** a nozzle that only points straight down cannot follow the curves of a hand. An SO-ARM101 arm was also already on hand, so there was less to build.

### 2. SO-ARM101 with a syringe pump attachment (November to December 2026)

- **Idea:** use the robot arm to reach around the curves, with a pump that pushes henna from a syringe. The pump sketch is dated Dec 4 ([08](08-current-design.md)).
- **What was learned:** the pump should be light, and clean line starts and stops are the hard part.
- **Why it changed:** a small looseness in each joint adds up at the tip. The arms also have an unsolved teleop or voltage problem.

### 3. Only the joints henna needs (December 30, 2026)

- **Question that changed things:** does it need a robot arm at all, or just the motions that henna designs use?
- **What was explored:**
  - A high-end version around a bought robot arm ($8,000 to $11,000, far over budget).
  - Three slides plus a nozzle tilt ($750 to $1,350, still too much).
  - A handheld pen that corrects its own tip. It was designed but not chosen.
  - Simple arms built from the parts of an old Longer LK4 printer (about $98 to $114).
- **Leading option that day:** a turning base with a sliding arm that nods. It was never approved.
- **The goal also got clearer:** draw the front and back of the hand on its own, with the design placed on a screen and a camera checking the lines.

![Four arm-style mockups built from old printer parts](images/four-arm-mockups.png)

### 4. Six different machine types (December 31, 2026)

- **Why:** the earlier concepts felt too similar. The rule against gantries was dropped, and performance decided.
- **Compared:** CoreXY with a rolling cradle, delta, SCARA, orbiting ring, SO-ARM101 and a six-legged platform.
- **Result:** CoreXY + cradle had the smallest simulated line error, 0.51 mm. The SO-ARM101 had the largest, 1.57 mm.

### 5. CoreXY + rolling cradle (chosen December 31, 2026)

- **First weakness found:** it reached only 18% of finger sides and 13% of hand edges.
- **Fix:** a nozzle that leans 50° each way, plus separate sessions for the front and back of the hand.
- **Result in simulation:** about 82% of the whole hand with the nozzle within 20° of square, or 89% within 30°.
- **Detailed design, same day:** checks moved the stop button, added covers and a lid, and replaced the old printer's power supply. The parts list came out at about $246 to $324, over the $200 cap, so the cost is being decided.
- **Details:** [09-corexy-cradle-design.md](09-corexy-cradle-design.md)

### 6. Dispenser (January 1, 2027)

- **Goal:** a henna dispenser that is simple, quick to refill and draws for a long time per fill. One fill per hand is fine.
- **Compared:** 14 variants in round 1 and 13 in round 2, all simulated. An outside check found the first accuracy numbers were too good, and they were corrected.
- **Result (earlier Jan 1):** three options were shortlisted: a syringe on the lift with a turning medical tap, the same with a pull-back valve, and a whole cone squeezed by water.
- **Decided:** the dispenser may ride on the lift if its weight is counted. No bench test for now. _Replaced later on Jan 1: a hand test of the pull-back now comes first._
- **Round 3 (later on Jan 1):** finished and recommended to build first: a 10 cc barrel with a turning tap, with the fewest parts. _Replaced later the same day by the 5 mL syringe below. Round 3 stays in the repo as a record._
- **Chosen (late Jan 1):** a 5 mL luer-lock syringe standing right above the tip, with no tap. The motor pulls the plunger back a little to stop each line. Four other feeds were first modeled in 3D ([four-feeds](dispenser-sim/four-feeds/README.md)). The syringe design is in [direct-syringe](dispenser-sim/direct-syringe/README.md).
- **Why:** the simulated tail after a line is 0.04 mm with no tap, against 1.0 to 1.6 mm with a tap in the same place. The gain depends on the plunger. If the plunger sticks and the pull-back is 0.2 s late, the gain is gone. So a hand test decides, and each filling needs a short test strip.
- **Still unproven:** nothing has been printed or tested. Henna stiffness is still an unmeasured guess.
- **Also on Jan 1:** the head weighs about 1.55 kg, not 0.9 kg, and a rerun barely changed line precision (simulated). The CAD pack version 3 was finished. It was made before the 5 mL syringe and the LK4 change, so it shows an older design. See [09](09-corexy-cradle-design.md#late-jan-1-update).
- **Details:** [dispenser simulation](dispenser-sim/README.md) and [day 4 log](../Build%20Logs/Day-work/day4.md)

### 7. A smaller box (being decided)

- **New limit:** the box must be much smaller. First 7.5 x 10 in, then 7.5 x 14 x 7 in was asked about. Not final. The upright pump is 206 mm tall, so it does not fit.
- **Idea:** a Bowden layout. The same pump lies flat at the side, with about 300 mm of stiff PTFE tube with a 3 mm bore, and a small pull-back valve at the nozzle. See [the picture](images/henna-bowden-drive.png). This is an idea drawn by the builder, and it is not confirmed.
- **Simulated line error,** with a test strip for each filling (lower is better): 0.28 for the upright pump, 0.71 for the tube. The upright pump stays the chosen design until the box question is settled.
- **Estimate for the 7.5 x 14 x 7 in box:** pump outside, flat hand, no rolling cradle or lean, about $435. It would cover about 43 to 45% of the hand, against 85 to 87%.
- **Open:** a small box, or full bridal coverage.

## What stayed the same

- Natural henna only, never PPD or "black henna".
- A syringe pushed by a motor and a threaded rod, so the amount of henna is controlled directly.
- Clean line starts and stops are the hardest henna problem.
- Reuse what is already owned before buying anything.

## How the requirements changed

| | Earlier | Now |
|---|---|---|
| Budget | $60, then $100 | About $170 approved (raised from $150), $200 hard cap. Being decided again |
| Style | Lines about 1 mm wide, large patterns | Fine bridal detail, lines around 0.5 to 0.6 mm |
| Area | Flat patches first | Front and back of the hand, including fingers and edges |
| Whose hand | One user | Any hand, measured by the cameras |
| Gantry | First idea, then ruled out | Allowed, if it performs best |

## How the process got faster

| Earlier | Now | What it saves |
|---|---|---|
| Work through one idea at a time | Compare four to six at once, side by side | Weak ideas drop out early |
| Buy a part, then find it does not fit (the M6 nuts bound on the bolt) | Finalize the design before buying | Money and waiting on wrong parts |
| Judge ideas from sketches | Moving 3D mockups first, then simulations of the ones worth testing | No long simulations on designs that already fail on looks or layout |
| Ideal numbers | Simulations include gear slack, belt stretch, frame flex and henna lag | Problems show up before anything is built |
| One AI model does everything | Work is split by strength: Claude builds the models, Codex runs simulations and rechecks the math, Gemini reviews pictures | Checks run side by side, and mistakes one model misses get caught |
| Notes written up now and then | The repo is updated on a schedule | Less time spent on write-ups |
| Simulation code kept outside the repo | Anyone can rerun the simulations from the repo, with steps in [11](11-how-to-run-the-simulations.md) | Results can be checked, not just trusted |
| Dispenser designs compared on different terms | Dispenser designs are now checked with a fair, side by side simulation. Codex's review corrected an unfair comparison: a tap had an 80 mm soft tube that the no-tap syringe did not have | Winners that only come from unequal setups are caught before a design is chosen |

**Real mistakes this caught before any building:** the ring design swung through the hand, the first CoreXY cradle trapped the thumb, and two designs clipped the hand on the way to parking.

**The pace:** the first two months, from late October to mid-December, went into research, one pump sketch and early parts. On Dec 30 and 31 the project went from that sketch to a comparison of six machines and a chosen design.

**What this does not prove:** faster design is not a finished machine. No part of the new design has been built, so the next real test is measuring wobble and henna flow on actual hardware.
