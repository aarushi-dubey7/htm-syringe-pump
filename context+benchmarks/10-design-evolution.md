# How the Design and the Process Changed

_Last updated: Jan 1, 2027. Add a row or section here whenever the direction changes. Older entries stay, so the reasoning is not lost._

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
- **Result:** three options are shortlisted, and none is chosen yet: a syringe on the lift with a turning medical tap (suggested to build first), the same with a pull-back valve, and a whole cone squeezed by water.
- **Decided:** the dispenser may ride on the lift if its weight is counted. No bench test for now.
- **Round 3 (later on Jan 1):** finished, and replaces rounds 1 and 2. Recommended to build first: a 10 cc barrel with a turning tap. Not confirmed. In simulation the three designs nearly tie, and this one has the fewest parts. Henna stiffness is still an unmeasured guess. A $122 henna test is suggested, not decided.
- **Also on Jan 1:** the head weighs about 1.55 kg, not 0.9 kg, and a rerun barely changed line precision (simulated). The CAD pack version 3 was finished. The full machine now costs about $437 to $475, and the safety limits tightened. See [09](09-corexy-cradle-design.md#jan-1-2027-update).
- **Details:** [dispenser simulation](dispenser-sim/README.md) and [day 4 log](../Build%20Logs/Day-work/day4.md)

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

**Real mistakes this caught before any building:** the ring design swung through the hand, the first CoreXY cradle trapped the thumb, and two designs clipped the hand on the way to parking.

**The pace:** the first two months, from late October to mid-December, went into research, one pump sketch and early parts. On Dec 30 and 31 the project went from that sketch to a comparison of six machines and a chosen design.

**What this does not prove:** faster design is not a finished machine. No part of the new design has been built, so the next real test is measuring wobble and henna flow on actual hardware.
