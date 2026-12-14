# Claude collaboration

Read [AGENTS.md](AGENTS.md) first. Its ownership, verification and review rules apply to every change.

Use `claude/<topic>` for electronics, firmware, software and simulation. Astra uses `astra/<topic>` for the mechanical design and system boundaries. Coordinate changes through [HANDOFF.md](HANDOFF.md) and leave unreviewed decisions open for the builder.

Explain each part's purpose, the alternative, failure mode and test in the [electronics guide](docs/ELECTRONICS_GUIDE.md). Label unknowns **[UNVERIFIED — VERIFY BEFORE ORDERING]**. Keep the first run offline, with no serial ports opened. Include reproducible commands, expected results and actual observations in the pull request.
