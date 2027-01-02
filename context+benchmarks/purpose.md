# Purpose

**HTM (Henna Tattoo Machine):** a tabletop machine that draws natural henna on the front and back of a person's hand. The user places the design on a screen, and a camera checks and adjusts the lines as it draws.

This folder holds checkpoint updates for the project: context, design decisions, test results and benchmarks. Day-to-day build notes go in `Build Logs/Day-work/`. Project tracking lives in Notion ("HTM w/ SO-ARM101").

## Current direction (late Jan 1, 2027)

- **Motion:** CoreXY frame with a rolling hand cradle and a leaning nozzle ([09](09-corexy-cradle-design.md)). It replaces the SO-ARM101 plan. The old LK4 printer is no longer used.
- **Extrusion:** a 5 mL luer-lock syringe standing right above the tip, with no tap. The motor pulls the plunger back to stop each line. Chosen in simulation, and a hand test decides ([direct-syringe](dispenser-sim/direct-syringe/README.md)). Round 3, with a turning tap, was recommended earlier the same day and is replaced. The earlier M6 syringe pump is in [08](08-current-design.md).
- **Size:** the box must be much smaller. A Bowden layout with the pump lying flat is an idea for a small box, not confirmed ([10](10-design-evolution.md#7-a-smaller-box-being-decided)).
- **Paste:** natural premade henna cones, loaded into syringes from the back.
- **Target style:** bridal henna, in separate front-hand and back-hand sessions.
- **Budget:** about $400 in total, bought in stages, was called fine on Jan 1, and less is preferred. It replaces the earlier $170 and $200 limits. The machine is about $478 plus about $35 for the syringe unit, before tax and shipping. Not decided ([09](09-corexy-cradle-design.md#late-jan-1-update)).
- **Deadline:** before May 15, 2027.

## Current status

- Design chosen after comparing six machine types in simulation. The 3D model is updated for the syringe.
- Dispenser chosen after modeling four other feeds in 3D ([four-feeds](dispenser-sim/four-feeds/README.md)).
- Mechanical design finished on the computer: CAD pack version 3, with part models. It is older than the 5 mL syringe design.
- Nothing has been built, and no real henna has been tested.
- M6 nuts and washers bought. No other parts until the design is final.

## Files

| File | What it covers |
|---|---|
| [00-research-brief.md](00-research-brief.md) | Original research brief (Nov 2026, gantry era), kept verbatim |
| [01-hardware-and-inventory.md](01-hardware-and-inventory.md) | Owned hardware, SO-ARM101 facts, electronics inventory and what each part is useful for |
| [02-v1-design-review.md](02-v1-design-review.md) | Key concepts, blind spots, and proven solutions for each open problem |
| [03-v1-syringe-pump-design.md](03-v1-syringe-pump-design.md) | One-motor syringe pump: layout, numbers, M6 lead screw, CAD dimensions |
| [04-stepper-test-and-wiring.md](04-stepper-test-and-wiring.md) | Stepper test sketch, wiring, diagnostic table, backup actuators |
| [05-paste-and-syringe-loading.md](05-paste-and-syringe-loading.md) | Cone vs syringe decision, bubble-free loading from henna cones |
| [06-materials-and-budget.md](06-materials-and-budget.md) | Filament choice, shopping list, store findings |
| [07-open-questions-and-next-steps.md](07-open-questions-and-next-steps.md) | What's still unknown and what to do next |
| [08-current-design.md](08-current-design.md) | Syringe pump design with sketch, photos, parts and open choices |
| [09-corexy-cradle-design.md](09-corexy-cradle-design.md) | **Start here.** The chosen machine: how it works, simulated results, cost and unknowns |
| [10-design-evolution.md](10-design-evolution.md) | How the ideas and the process changed, and why |
| [11-how-to-run-the-simulations.md](11-how-to-run-the-simulations.md) | Overview of every simulation, how to rerun it, how results are checked, and what is still a guess |
| [12-software-plan.md](12-software-plan.md) | Software plan for the machine. A draft, awaiting review, with no code written |
| [cad-pack/](cad-pack/README.md) | CAD pack version 3 and finished part models. Nothing built |
| [dispenser-sim/](dispenser-sim/README.md) | Henna dispenser simulation rounds 1 and 2, now superseded. Setup, commands, output columns, settings and expected output |
| [dispenser-sim/v3/](dispenser-sim/v3/README.md) | Dispenser round 3: setup, checks, output columns and results. Replaces rounds 1 and 2. Superseded late Jan 1 by the 5 mL syringe. [Design notes](dispenser-sim/v3/DESIGNS.md) |
| [dispenser-sim/four-feeds/](dispenser-sim/four-feeds/README.md) | Four other henna feeds (A, B, C, E) modeled in 3D before the dispenser was chosen. Nothing chosen from them |
| [dispenser-sim/direct-syringe/](dispenser-sim/direct-syringe/README.md) | **Chosen dispenser.** The 5 mL syringe with no tap: design, loads, sizes and checks |
| [machine-sim/](machine-sim/RUN.md) | Machine simulations (six machines, CoreXY + cradle studies), with run order, seeds and checks |
