# Phase 0: Three Pump Layouts for the Robot Arm

_Dec 13, 2026. From the branch `astra/phase-0-bootstrap`. This was a paper design. Nothing was built or tested, and its numbers were marked unverified._

## What I had

A plan for a syringe pump on the SO-ARM101, drawing on a practice board. Before buying anything, it compared three places to put the drive.

![Side views of the wrist, bench and bus servo layouts](phase-0-original-files/cad/layouts/comparison.svg)

| Layout | Idea | Good | Risk |
|---|---|---|---|
| A. Wrist pump | The whole pump rides on the arm | Short paste path, so quicker starts and stops | The weight can make the arm sag |
| **B. Bench pump** | The pump stays on the table and a hose feeds the tip | Least weight on the arm | The hose stores pressure, so paste can keep flowing after a stop |
| C. Extra bus servo | A matching servo pushes the plunger | One set of wires controls everything | May not have enough travel or force |

**It leaned toward B**, with A as the backup. That was never signed off.

## What was worked out

- **Weight on the arm:** estimated at 110 g for A, 35 g for B and 145 g for C. A and C went past the shoulder's limit in an example calculation.
- **Hose waste:** a 300 mm hose with a 2 mm bore holds about 0.94 mL, nearly a fifth of a 5 mL syringe.
- **Timing:** a 0.1 second delay at 10 mm/s moves the start of a line by 1 mm.
- **Pump mechanics:** hold the screw in both directions, and grip the plunger on both sides so it can pull back.
- **Test order:** simulation, then pen on paper, then henna on the bench, then both together.
- **Control:** a separate controller times the pump, and a hardware stop works without the software.

## What carried over

- The pump stays off the moving part and feeds the nozzle through a tube.
- Hold the screw both ways and be able to pull the plunger back.
- A stop button that cuts motor power directly.
- Test with a pen first, then henna on card.

## What was dropped

- The SO-ARM101 as the drawing machine. See [Phase 3](phase-3-corexy-cradle.md).
- Layouts A and C, and the plan to share the arm's servo bus.

## Original files

These are exact copies. Their rules about who does what, and some links, are out of date.

| File | What it covers |
|---|---|
| [README](phase-0-original-files/README.md) | Overview of the three layouts |
| [Architecture](phase-0-original-files/docs/ARCHITECTURE.md) | Load estimates, henna calibration steps and test gates |
| [Decisions](phase-0-original-files/docs/DECISIONS.md) | Pump location and pump timing messages |
| [Mechanisms guide](phase-0-original-files/docs/MECHANISMS_GUIDE.md) | What each pump part does and how it fails |
| [Electronics guide](phase-0-original-files/docs/ELECTRONICS_GUIDE.md) | Power, wiring and stop design to check |
| [Onshape workbook](phase-0-original-files/docs/ONSHAPE_WORKBOOK.md) | How to model it, with a list of measurements |
| [Parts list](phase-0-original-files/docs/BOM.csv) | Parts and estimated prices |
| [CAD notes](phase-0-original-files/cad/README.md) and [wrist measurements](phase-0-original-files/cad/WRIST_REFERENCE.md) | CAD rules and the arm's wrist geometry |
| Layout drawings [A](phase-0-original-files/cad/layouts/A.dxf), [B](phase-0-original-files/cad/layouts/B.dxf), [C](phase-0-original-files/cad/layouts/C.dxf) | DXF sketches in mm, for reference only |
| [Stroke viewer](phase-0-original-files/cad/layouts/stroke.html) | Download and open it to move the three plungers |
| [Handoff](phase-0-original-files/HANDOFF.md), [AGENTS](phase-0-original-files/AGENTS.md), [CLAUDE](phase-0-original-files/CLAUDE.md) | Old working rules for the AI helpers |
