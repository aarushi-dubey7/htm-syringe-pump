# HTM project rules

The builder owns final design choices, Onshape modeling, fabrication, wiring and physical tests. The work area is a fixture or practice board. No human testing is authorized by this repository.

- Astra owns the system interfaces, mechanical trade studies, dispensing experiments and Onshape reviews. Use `astra/<topic>`.
- Claude owns component selection, the [electronics guide](docs/ELECTRONICS_GUIDE.md), firmware, LeRobot, IK, simulation and software checks. Use `claude/<topic>`.
- Start each new topic from reviewed main. Commit small changes with a prefix such as `[astra] docs:` or `[claude] sim:`. Keep changes on your own branch for review. Preserve open pull requests and builder notes.
- Check [HANDOFF.md](HANDOFF.md) and [decisions](docs/DECISIONS.md) before editing. Record proposed changes, alternatives and evidence. Only the builder can mark a design decision accepted.
- Explain each mechanism in everyday language. State its job, why it beats the closest alternative for this use, and what failure would look like. Give a test the builder can understand.
- Cite the exact part, revision and source for ratings and dimensions. Mark gaps **[UNVERIFIED — VERIFY BEFORE ORDERING]** with a way to resolve them. Separate calculations, examples, simulated outputs and measurements.
- Keep GitHub and the separate AI Engineering Hub aligned. Record the mirrored revision and outstanding differences in the handoff. Preserve the original Notion notes.
- Keep private transcripts, credentials and personal identifiers out of public commits. Only publish reviewed exports with their Onshape version, units and coordinate frame. Never invent geometry or report an unrun test as passed.
- Before handoff, run the checks relevant to your change, inspect the staged diff and record results and unresolved risks. Do not energize hardware, order parts or initiate machine movement from an agent session.
