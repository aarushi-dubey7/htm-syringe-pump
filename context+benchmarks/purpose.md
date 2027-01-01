# Purpose

**HTM (Henna Tattoo Machine):** a tabletop machine that draws natural henna on the front and back of a person's hand. The user places the design on a screen, and a camera checks and adjusts the lines as it draws.

This folder holds checkpoint updates for the project: context, design decisions, test results and benchmarks. Day-to-day build notes go in `Build Logs/Day-work/`. Project tracking lives in Notion ("HTM w/ SO-ARM101").

## Current direction (Dec 31, 2026)

- **Motion:** CoreXY frame with a rolling hand cradle and a leaning nozzle ([09](09-corexy-cradle-design.md)). It replaces the SO-ARM101 plan.
- **Extrusion:** motor-driven syringe pump with an M6 x 1.0 lead screw ([08](08-current-design.md)), feeding the nozzle through a tube with a pinch valve.
- **Paste:** natural premade henna cones, loaded into syringes from the back.
- **Target style:** bridal henna, in separate front-hand and back-hand sessions.
- **Budget:** about $170 approved, $200 hard cap. The parts list came out higher, so this is being decided ([09](09-corexy-cradle-design.md#cost)).
- **Deadline:** before May 15, 2027.

## Current status

- Design chosen after comparing six machine types in simulation. The detailed 3D design is drawn.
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
| [dispenser-sim/](dispenser-sim/README.md) | Henna dispenser simulation (rounds 1 and 2), with setup, commands, output columns, settings and expected output |
| [machine-sim/](machine-sim/RUN.md) | Machine simulations (six machines, CoreXY + cradle studies), with run order, seeds and checks |
