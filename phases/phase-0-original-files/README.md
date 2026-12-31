# HTM · SO-ARM101 henna extruder

A modular syringe pump and nozzle for tracing vector patterns on a practice board. Phase 0 compares three ways to move the plunger before the builder commits to hardware.

[AI Engineering Hub](https://app.notion.com/p/436aeeb338e481a6a799f50d51be410e) (workspace access required) · [Architecture](docs/ARCHITECTURE.md) · [Decision log](docs/DECISIONS.md) · [Parts register](docs/BOM.csv)

[Interactive stroke comparison](cad/layouts/stroke.html) · Download and open locally to move all three plungers.

![Three proposed layouts for the wrist, remote and bus-servo drives](cad/layouts/comparison.svg)

| Concept | Why consider it | First question to settle |
| --- | --- | --- |
| A · Wrist pump | A short paste path can reduce delay. | Can the arm hold position with a full syringe at the far edge of the drawing? |
| B · Bench pump | The frame carries the drive. This is the starting preference. | Does the hose leave a tail of paste after a stop? |
| C · Extra bus servo | One command bus can coordinate both actuators. | Can a compatible servo provide enough stroke and force within the power and mass budgets? |

## Start here

1. Read the [mechanisms guide](docs/MECHANISMS_GUIDE.md) and [electronics guide](docs/ELECTRONICS_GUIDE.md). Confirm physical labels and dimensions before buying or wiring.
2. Use the [Onshape workbook](docs/ONSHAPE_WORKBOOK.md) and [CAD handoff](cad/README.md) to compare layouts and record the nozzle position.
3. Review the offline path first, then plot with a pen on paper. Test paste separately before attempting synchronized drawing on a board. Human use is outside this test plan.

## Collaboration

The builder owns Onshape, physical testing and final decisions. Astra handles system and mechanical reviews on `astra/*`. Claude handles electronics, control software and simulation on `claude/*`. Read the [shared rules](AGENTS.md) and [current handoff](HANDOFF.md) before opening a review.

[MIT license](LICENSE)
