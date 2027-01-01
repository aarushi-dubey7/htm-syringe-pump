Read ../common.md and ../v2.md.
# Job: try to break the A2 geometry
Using your own path and collision code (not check.run), for small, medium and large hands, palm down and palm up:
1. Make a full pattern: strokes covering back of hand, all finger tops, finger sides, thumb, both hand edges; and palm, finger undersides, sides and edges for palm up; only points within 30 degrees of square. Order it to limit roll and lean changes. Include lifts, lean flips in mid-air, roll moves, coming from park and returning.
2. Check every pose and in-between poses for collisions (hand never exempt except its rest on the cradle), joint limits, loose parts, everything staying in the box, and that at every 10th pose the hand can pull straight back out toward the wrist without being caught by any part of the machine except the nozzle lifting off. No part may trap a finger between ridges, stop, plate and frame.
3. Check that the nozzle camera sees the tip.
4. Report the percent of skin reached for the back half (normal up) and front half (normal down), within 20 and 30 degrees, and what blocks the rest by region. Say which misses are only because the simplified hand has flat ends.
5. List real defects by severity with pose, hand size, numbers, and the smallest fix. Do not edit a2.py.
Files: audit2.py, test_audit2.py, results.json, report.md.
