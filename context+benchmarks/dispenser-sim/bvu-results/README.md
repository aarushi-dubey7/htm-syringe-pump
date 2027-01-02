# Bowden against upright: 1,000 fillings each

Code: `../bowden_vs_upright.py` (written from scratch, `../sim2.py` used only as a cross-check), `../bvu_report.py`, `../bvu_checks.py`.
Rerun: `KS=upright OUT=/tmp/a.jsonl python3 bowden_vs_upright.py 1000 normal`, the same with `KS=tap,pin,ideal`, then `python3 bvu_report.py /tmp/a.jsonl`.

- Every drive gets the same henna filling and the same lines, sets itself on a 6-line test strip, then draws 12 other lines
  (11 are judged) with henna that has changed a little since the strip.
- Flaw = start or end more than 1 mm off, more than 1 mm of tail, or 1.5 mm of line too much or too little henna at the start.
- Valves: `tap` turns and moves almost nothing. `pin` is the sliding pin drawn in `../four-feeds`, whose rod also shifts henna at
  the valve. `ideal` only pulls back, moves nothing else, and has not been designed.
- Steps: 4e-4 s and 8 tube pieces for the tube (2e-4 s and 16 pieces change the share of flawed lines by about 2 points, 40 fillings);
  2e-4 s and 2 pieces for the upright pump (2, 4 and 8 pieces agree within 1 point, 20 fillings).
- With all new effects off, both programs agree within 3% of the wanted flow.
- Not counted: rubber friction on the plunger (adds to the push force), clogs, air in the tube, and the weight of the head.
- Nothing is measured on real henna. The ranges in `fill()` are assumptions, so the confidence ranges only cover the number of fillings.
