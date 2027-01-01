"""Run python3 -B -m unittest -v in this directory."""
import json
from pathlib import Path
import unittest

import sim


class Timing(unittest.TestCase):
    def test_wire_and_head_of_line_blocking(self):
        a, b, c = sim.arrivals([100, 5, 5])
        self.assertAlmostEqual(a, 105.1666667)
        self.assertAlmostEqual(b - a, sim.WIRE)
        self.assertAlmostEqual(c - b, sim.WIRE)

    def test_ordinary(self):
        r = sim.run(spikes=False)
        self.assertEqual(r['reason'], 'end')
        self.assertEqual(r['completed_gate_edges'], 40)
        self.assertEqual(len(r['camera_age_ms_by_capture_index']), 200)
        self.assertLessEqual(r['max_age_ms'], 80)
        self.assertTrue(r['observed_edges_within_20_ms'])

    def test_spikes_and_short_buffer(self):
        r = sim.run(enforce=False)
        self.assertGreater(r['spike_packets'], 0)
        self.assertEqual(r['late_packets'], 0)
        self.assertAlmostEqual(r['min_stream_margin_ms'], 14.833, places=3)
        self.assertEqual(r['completed_gate_edges'], 40)
        self.assertLess(r['max_X_pump_edge_ms'], 2)
        self.assertLess(r['max_valve_vs_either_ms'], 20)
        self.assertEqual(r['max_age_ms'], 150)
        self.assertEqual(r['max_held_age_between_updates_full_trace_ms'], 250)
        x, pump = r['step_counts_X_pump']
        self.assertTrue(0 <= pump - 4 * x < 4)
        self.assertGreater(r['fifo_age_ms_if_queued'], 200)
        self.assertEqual(sim.run(ahead=100, enforce=False)['reason'], 'late segment')

    def test_fresh_arrivals_can_leave_stale_gaps(self):
        d = [5] * 100
        d[12] = 100  # capture 200 would arrive after the previous expires
        r = sim.run(delays=d)
        self.assertEqual((r['reason'], r['stop_ms']), ('camera age', 300))
        self.assertEqual(r['camera_age_ms_by_capture_index'], [55, 55])
        self.assertEqual(sim.run(spikes=False, camera_until=1000)['stop_ms'], 1100)

    def test_disconnect_and_slow_servo(self):
        r = sim.run(delays=[5] * 10 + [500] * 10, ahead=300, enforce=False)
        self.assertEqual(r['reason'], 'link timeout')
        self.assertFalse(sim.run(lag=(80, 100), spikes=False)['observed_edges_within_20_ms'])

    def test_trim_affects_both_pulse_trains(self):
        a, p, _ = sim.pulses(0, 600, {0: .1})
        b, q, _ = sim.pulses(0, 600, {0: -.1})
        self.assertGreater(len(a), len(b))
        self.assertGreater(len(p), len(q))
        for xy, pump in [(a, p), (b, q)]:
            self.assertLess(abs(len(pump) - 4 * len(xy)), 4)
            self.assertTrue(all(abs(x-y) < .026 for x,y in zip(xy,pump[3::4])))

    def test_saved_run(self):
        saved = json.loads(Path(sim.__file__).with_name('results.json').read_text())
        self.assertEqual(sim.results(), saved)


if __name__ == '__main__':
    unittest.main()
