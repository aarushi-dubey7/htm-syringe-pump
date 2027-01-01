"""A2 serial timing experiment. Run python3 sim.py. Only standard library needed.

All hardware, timing, travel and dosing assumptions: check on the real part.
Times in ms. Clocks aligned, no retransmits. Ordered USB stalls before a
rate-limited UART. Each packet carries a future segment, heartbeat and
optionally an immediate correction. This is a timing model, not firmware.
"""
import json
import math
import random
from pathlib import Path

FRAME, LOOKAHEAD, LEAD = 20, 180, 60
WIRE = 48 * 10 * 1000 / 115200  # 8N1
TICK, TTL, LINK = 5, 200, 150
DURATION, SEED = 20000, 714


def ceil_to(t, interval):
    return math.ceil(t / interval) * interval


def arrivals(delays):
    end = 0
    for i, delay in enumerate(delays):
        end = max(end, i * FRAME + delay) + WIRE
        yield end + 1  # decode and validate


def pulses(start, end, trims, distance=0.0):
    """Interpolate a straight X stroke. Floor cumulative distance on a
    25 us step grid. Carry fractional steps across stops via the path distance.
    Each trim requests a signed 0.1 mm/s speed change until superseded.
    """
    edges = [[], []]
    trim = 0
    for t in range(start, end, TICK):
        trim = trims.get(t, trim)
        velocity = (6 + trim) / 1000
        new = round(distance + velocity * TICK, 9)
        for out, scale in zip(edges, (80, 320)):  # 0.1 mm plunger / mm X
            for k in range(int(distance * scale) + 1, int(new * scale) + 1):
                when = t + (k / scale - distance) / velocity
                out.append(ceil_to(round(when, 9), 0.025))
        distance = new
    return edges[0], edges[1], distance


def run(spikes=True, ahead=LOOKAHEAD, enforce=True, lag=(45, 75),
        seed=SEED, delays=None, duration=DURATION, camera_until=DURATION):
    rng, servo = random.Random(seed), random.Random(seed + 1)
    if delays is None:
        delays = [100 if spikes and rng.random() < .02 else rng.uniform(5, 30)
                  for _ in range(duration // FRAME)]
    received = list(arrivals(delays))
    # End before stream teardown. Keep sending heartbeats during idle segments.
    until = min(duration, len(received) * FRAME)
    faults, margins, corrections = [], [], []
    last_rx = 0
    for i, ready in enumerate(received):
        send = i * FRAME
        deadline = send + ahead - LEAD
        if ready - last_rx >= LINK:
            faults.append((last_rx + LINK, 'link timeout'))
        last_rx = ready
        if deadline < until:
            margins.append(deadline - ready)
            if ready > deadline:
                faults.append((deadline, 'late segment'))
        if send % 100 == ceil_to(25, FRAME):  # exposure + vision, then batch
            captured = send - ceil_to(25, FRAME)
            if captured >= camera_until:
                continue
            apply = ceil_to(ready, TICK)
            corrections.append((captured, apply))
    # Age of the last usable exposure, including time between updates.
    stale, held = [], []
    previous = None
    for capture, apply in corrections:
        if previous is not None and previous < until:
            held.append(min(apply, until) - previous)
            if held[-1] >= TTL:
                stale.append(previous + TTL)
        previous = capture
    if previous is None:
        stale.append(0)
    elif previous + TTL < until:
        stale.append(previous + TTL)
    if enforce:
        faults.extend((t, 'camera age') for t in stale)
    stop, reason = min(faults + [(until, 'end')])
    applied = [(c, t) for c, t in corrections if t < stop and t - c < TTL]
    changes = {t: (0.1 if (c // 100) % 2 == 0 else -0.1) for c, t in applied}
    trims, value = {}, 0
    for t in range(0, int(stop), TICK):
        value = changes.get(t, value)
        trims[t] = value
    # Exercise both gate edges once per second. Commands and PWM frames
    # share an epoch. A late block trips before its valve command.
    xy_skew, valve_error, counts = [], [], [0, 0]
    distance = 0.0
    for start in range(ahead, math.ceil(stop), 1000):
        end = min(start + 600, int(stop // TICK) * TICK)
        x, pump, distance = pulses(start, end, trims, distance)
        counts[0] += len(x)
        counts[1] += len(pump)
        if not x or not pump:
            continue
        for idx, gate in [(0, start), (-1, start + 600)]:
            if gate >= stop:
                continue
            pwm = ceil_to(gate - LEAD, FRAME)
            valve = pwm + servo.uniform(*lag)
            xy_skew.append(abs(x[idx] - pump[idx]))
            valve_error.append(max(abs(valve - x[idx]), abs(valve - pump[idx])))
    ages = [t - c for c, t in applied]
    return dict(stop_ms=round(stop, 3), reason=reason,
                spike_packets=delays.count(100), ahead_ms=ahead,
                min_stream_margin_ms=round(min(margins), 3) if margins else None,
                late_packets=sum(m < 0 for m in margins),
                completed_gate_edges=len(xy_skew), step_counts_X_pump=counts,
                max_X_pump_edge_ms=round(max(xy_skew, default=0), 3),
                max_valve_vs_either_ms=round(max(valve_error, default=0), 3),
                observed_edges_within_20_ms=bool(xy_skew) and max(xy_skew + valve_error) <= 20,
                camera_age_ms_by_capture_index=ages,
                camera_samples=len(ages), max_age_ms=max(ages, default=None),
                p95_age_ms=sorted(ages)[math.ceil(.95 * len(ages)) - 1] if ages else None,
                max_held_age_between_updates_full_trace_ms=max(held, default=None),
                held_age_timeouts_full_trace_ms=stale,
                fifo_age_ms_if_queued=ceil_to(25, FRAME) + ahead)


def results():
    return {
        "assumptions": "check on the real part",
        "model": "20 s, seed 714, 48 B 115200 8N1 every 20 ms, 5-30 ms uniform + 2% replacement by 100 ms, FIFO, 1 ms decode, synchronized clocks",
        "camera": "Capture i at 100*i ms, 25 ms vision, send at +40, next 5 ms trim tick. Ages from exposure to first planner update, including pre-roll and idle. Held age trips at 200 ms.",
        "motion": "600 ms strokes per second, 6 mm/s with +/-0.1 mm/s trim, 80 X and 320 pump pulses per path mm. Compare first and last pulses to valve transition. No acceleration, slip, flow or post-trip dynamics.",
        "valve": "20 ms aligned PWM, 60 ms advance, assumed uniform 45-75 ms transit including PWM decode. Slow case 80-100 ms.",
        "scope": "Margins and held timeouts scan whole input. Edges and applied ages stop at first trip. Offline replay and short buffer ignore held age trips only.",
        "ordinary": run(spikes=False),
        "with_spikes": run(),
        "offline_replay": run(enforce=False),
        "short_buffer": run(ahead=100, enforce=False),
        "camera_lost": run(spikes=False, camera_until=1000),
        "slow_valve": run(spikes=False, lag=(80, 100)),
        "delay_reference_ms": TTL, "travel_at_reference_mm": 6 * TTL / 1000,
    }


if __name__ == '__main__':
    Path(__file__).with_name('results.json').write_text(
        json.dumps(results(), indent=2) + '\n', encoding='utf-8')
