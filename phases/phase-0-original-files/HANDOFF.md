# Engineering handoff

## Baseline

The starting point is [main at 1945125](https://github.com/aarushi-dubey7/htm-syringe-pump/tree/19451252f528274d274d7951e83223f10d60505c). It contains the license, a title and two early note files. [Claude PR #1](https://github.com/aarushi-dubey7/htm-syringe-pump/pull/1) contains a separate historical import. Review its inventory and observations against the current bench before reusing any dimensions or wiring.

## Phase 0 · Astra

Prepared the collaboration rules, subsystem folders and electronics review template. The [architecture](docs/ARCHITECTURE.md), [decision log](docs/DECISIONS.md), [Onshape workbook](docs/ONSHAPE_WORKBOOK.md) and [parts register](docs/BOM.csv) are the review surfaces. Hardware and drawing performance remain unvalidated.

## Builder decisions

1. Confirm the actual follower supply, servo labels and board revision, plus calibration status and an unobstructed test area.
2. Record syringe and screw measurements, nozzle selection and materials on hand. Confirm the fixed practice surface, required stroke width and available budget.
3. Review the three layouts against measured mass, reach, line quality and cleaning time. Select the first physical configuration before ordering.

## Claude queue

| Work | Deliverable | Review evidence |
| --- | --- | --- |
| Component education | Expand [electronics guide](docs/ELECTRONICS_GUIDE.md) and reconcile the BOM | Exact model, source links, power budget, candidate comparison and annotated diagram |
| Simulation | Pin an official model revision, document frames and load a deterministic square with travel lifts | Plot path error and joint margins. Log collisions, unreachable poses and any assumed TCP |
| Synchronization | Connect a mock pump to the planner and inject delayed, missing, corrupt and duplicate messages | A repeatable test showing no double dose, no dispensing during travel and no automatic restart after a fault |
| Pen plot | Prepare a paper-only test after simulation review | Builder records pen offset, commanded and measured dimensions, closure error and overshoot before any paste trial |

## Update record

For each handoff, add the date, branch and commit, matching hub revision, checks run, evidence links, outstanding differences and next owner. If a guide changes on one surface, identify the pending mirror explicitly.

## Review snapshot

The nine Notion guides mirror the phase-0 review at 214a68c, with [wrist measurements](cad/WRIST_REFERENCE.md) added afterward. Updates are manual. DXF files are reference elevations, not release parts. The local viewer checks ideal travel only. Native modeling, arm simulation, physical tests and final approval are pending.
