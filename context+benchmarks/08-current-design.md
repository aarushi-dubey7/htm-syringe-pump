# Syringe Pump Design

_Checkpoint: Dec 30, 2026. Where this differs from notes 00 to 07, this file is newer._

> **Updated Dec 31, 2026:** the machine is now a [CoreXY frame with a rolling cradle](09-corexy-cradle-design.md), not the SO-ARM101. This file covers the pump only. The Dec 30 model review also recommended nuts on both sides of the bearing, a carriage that can pull the plunger back, and 3 mm steel guide rods instead of bamboo.

## The sketch

![Notebook page dated 12/4/26 showing the full syringe pump design](images/pump-sketch-2026-12-04.jpg)

_Original notebook sketch, dated 12/4/26._

![Labeled side view of the same layout](images/pump-layout-diagram.svg)

_Diagram redrawn from the sketch so the labels are easier to read. It is not to scale and is not CAD._

## How it works

1. The stepper turns the threaded rod through a flexible coupler.
2. The carriage holds a nut that cannot spin, so the nut and carriage slide along the rod.
3. The carriage pushes the plunger, and henna comes out of the tip.
4. The paste pushes back on the rod. Two nuts locked against each other press a washer against the bearing, so that force goes into the frame and not the motor.

The syringe sits above the rod, on its own stand. The guide rods keep the carriage from twisting.

## Parts

| Part | Job | Status |
|---|---|---|
| 28BYJ-48 stepper + ULN2003 board | Turns the rod | Have. It did not move in the first test, and the cause is not confirmed ([04](04-stepper-test-and-wiring.md)) |
| Flexible coupler, 5 mm to 6 mm | Joins motor shaft to rod | Needed |
| M6 x 1.0 threaded rod | Lead screw | Replacement needed, see below |
| 608 bearing | Supports the rod and takes push-back | Needed |
| Sleeve, 8 mm outside, about 6 mm inside | Fills the gap between the 6 mm rod and the 8 mm bearing bore | To print |
| M6 nuts | Two jam nuts, one carriage nut | Have (2 packs of 5) |
| M6 flat washers | Between jam nuts and bearing | Have (pack of 5) |
| M6 split lock washers | Not in the sketch | Have (pack of 4) |
| Guide rods | Keep the carriage straight | Bamboo skewers in the sketch, see open choices |
| 5 mL Luer-lock syringe and 18 to 22G tapered tips | Hold and dispense paste | Purchase not confirmed |
| Frame, carriage, syringe stand | Hold everything in line | To model and print |

## The lead screw

![M6 bolt in the caliper beside packs of M6 nuts and washers](images/m6-bolt-and-hardware.jpg)

_The bolt on hand, with the M6 nuts, flat washers and lock washers that were bought._

![Caliper reading 6.0 mm across the bolt threads](images/m6-bolt-caliper-6mm.jpg)

_The threads measure 6.0 mm across._

- **Problem:** the M6 x 1.0 nuts do not thread fully onto this bolt.
- **Likely cause:** a burr and damaged threads at the tip. This comes from looking at close-up photos and is not proven.
- **Check:** thread a nut on from the undamaged side. An earlier measurement of 10 threads in 9.84 mm points to the right 1.0 mm pitch, but the failed fit means it should be measured again.
- **Plan:** use a new rod instead of repairing or cutting this bolt.

**Rod to buy:** a headless, fully threaded M6 x 1.0 rod. A bolt head would get in the way of the coupler. A 5 mL syringe needs roughly 45 to 60 mm of plunger travel, and the rod also has to pass through the coupler, bearing, washer and three nuts. 150 mm leaves the most room, and it can be trimmed.

## Changes since the earlier notes

| Topic | Earlier notes | Now |
|---|---|---|
| Lead screw | Existing M6 bolt with its head cut off | New headless M6 x 1.0 rod. Keeping a bolt's head on was also considered on Dec 13, before the coupler layout was reviewed |
| Coupler | Rigid printed coupler | Flexible coupler |
| Carriage guide | Slot in the frame | Guide rods |
| M6 nuts and washers | To buy | Bought |

## Open choices

- **Guide rods:** bamboo skewers are cheap but bend. 3 mm steel rods or spare M6 rod would hold the carriage straighter.
- **Swapping syringes:** the sketch leans toward an open-top stand. The clamp is not designed.
- **Inline or offset:** the sketch asks whether the final version should put the syringe directly in line with the rod. The offset layout is shorter, but it tries to twist the carriage.
- **Pulling back:** the jam nuts only stop the rod from moving toward the motor. When the plunger retracts to stop drips, the rod is pulled the other way, and only the coupler resists. A collar or nut on the motor side of the bearing would fix this. _This is a review note, not part of the sketch._
- **Where the pump sits:** on the wrist, or on the bench with a short tube. A separate [three-layout comparison](https://github.com/aarushi-dubey7/htm-syringe-pump/tree/astra/phase-0-bootstrap) leans toward the bench. That branch is not merged, and the choice is not signed off.

## First extrusion test

![Printable sheet with five target strokes: lines, scallops, spiral, leaves and dots](images/stroke-test-sheet.png)

_Stroke test sheet from the project's Drive folder. It compares a hand-squeezed cone with the syringe. No results are recorded yet. Print the original PDF for correct scale, not this preview._

## Images still missing

- CAD views of the frame and carriage (none recorded yet)
- Photos of the stepper and driver wiring
- Close-up of the damaged bolt tip
- Photos of the SO-ARM101 and the assembled pump
