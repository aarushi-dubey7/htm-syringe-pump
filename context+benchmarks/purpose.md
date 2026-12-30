# Purpose

**HTM (Henna Tattoo Machine):** an SO-ARM101 desktop robotic arm with an attachable syringe-pump end-effector that extrudes natural henna paste onto skin.

This folder holds checkpoint updates for the project: context, design decisions, test results and benchmarks. Day-to-day build notes go in `Build Logs/Day-work/`. Project tracking lives in Notion ("HTM w/ SO-ARM101").

## Current direction (v1 proof of concept)

- **Motion:** SO-ARM101 (standard kit, not Pro) instead of the earlier Cartesian gantry idea.
- **Extrusion:** one-motor positive-displacement syringe pump: 28BYJ-48 stepper → M6×1.0 lead screw → nut carriage → 5 mL Luer-lock syringe → 18–22G tapered tip.
- **Paste:** natural premade henna cones, loaded into syringes from the back (no powder mixing or straining).
- **Build order:** prove extrusion on the bench first, then mount to the arm (short tube from bench, or the whole pump on the wrist if it stays under ~150 g).
- **Control:** laptop commands the arm (Waveshare bus-servo board) and the pump (Arduino Uno) separately, synced per stroke.

## Current status (Dec 30, 2026)

- Pump layout sketched (see [08](08-current-design.md)). No CAD or prints recorded yet.
- M6 nuts and washers bought. The nuts bind on the existing M6 bolt, so a new threaded rod is needed.
- 28BYJ-48 stepper test run; motor **suspected dead**, LED diagnostic still to do (see [04](04-stepper-test-and-wiring.md)).
- Materials list built; ~$60 budget cap (see [06](06-materials-and-budget.md)).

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
| [08-current-design.md](08-current-design.md) | **Start here.** Current pump design with sketch, photos, parts and open choices |
