# Architecture decisions

## ADR-001 · Pump location

**Recorded direction, pending bench acceptance.** Build the measurement plan around v1. Compare a direct tip with B, a remote pump and short replaceable line. Preserve A, a wrist actuator, as a fallback. C adds a matched servo and is exploratory. Each concept uses the same nozzle datum, board and test pattern.

B reduces wrist mass but adds compliance, waste and hose torque. Use B only if measured lag, drag and cleaning are acceptable. Revisit A if B fails the [line tests](ARCHITECTURE.md) and A passes loaded joint checks. C additionally requires confirmed voltage, connector polarity, unique ID, current headroom, working range and a safe homing mode. One turn of a single-start 1 mm lead screw moves only 1 mm. A position servo with less than one usable turn cannot directly cover a long stroke. A rack gains travel at the cost of lower force and more lash.

**Builder sign-off pending** — record the test log, loaded mass and reach, selected configuration and dated Onshape version.

## ADR-002 · Synchronization

**Proposed for review.** Use a timestamped pump queue alongside the host arm schedule. Sending PUSH after each waypoint lets USB jitter and changing arm speed produce gaps or corner blobs. A common bus alone does not guarantee simultaneous execution.

Draft frame in ASCII, comma separated, terminated by LF. All protocol constants are proposals.

```text
version,session,seq,execute_us,duration_us,op,absolute_step_target,crc16
```

- CRC-16/CCITT-FALSE covers bytes before the final comma. Reject invalid CRC, unknown version, wrong session, late commands, invalid stroke or rate, and full queue. Return NACK with reason and sequence.
- Use monotonic device time, synchronized by repeated round-trip timestamps. Report clock uncertainty. Queue only while uncertainty plus measured tracking delay times tip speed stays inside the agreed distance tolerance.
- HOME establishes zero with timeout and bounded travel. MOVE interpolates to an absolute target. HOLD ends feeding. ACK means accepted, DONE reports completion and commanded step count. Open-loop counts cannot prove motion.
- Repeated sequence with identical data returns prior status without moving twice. Conflicting duplicates fault. Generate a fresh session after reconnect. Never replay stale frames.
- A valid STOP preempts the queue. Missing heartbeat, underrun during a stroke, tracking fault or limit event stops feed and requests arm halt. Latch faults, discard queued moves and require deliberate reset and homing. Hardware stop remains independent.
- Test clock drift, stale targets, duplicate ACK, corrupt CRC, disconnect, limit and restart in simulation before live motion. Log scheduled and observed timestamps, arm feedback and video of deposition.

**Builder sign-off pending** — confirm the controller and timing budget against measured lag and queue tests.
