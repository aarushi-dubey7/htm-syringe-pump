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

## Codex check (gpt-6.3-astra, 2027-01-02)

Formulas, units and the sucked-back henna were right. It pointed out that the result leans on things nobody has measured:

- **How exactly the plunger comes back after a pull-back.** The first runs let it return perfectly. With a random error of 0.005, 0.01,
  0.02 and 0.04 mm (`back005` to `back04`, 100 fillings each, `plunger-return.txt`) the upright pump's flawed lines go from 22% to
  25, 33, 52 and 76%. The Bowden pump never pulls back, so it is not affected. Break-even with the turning tap is a little over 0.02 mm.
- **The valve.** The pin drawn in `four-feeds` pulls back about 4.2 uL; only 0.07 to 2.2 uL was tried, so that exact pin is untested.
- **The flaw rule.** On the combined error score the ideal valve beats the upright pump (1.14 against 1.44); on flawed lines it loses
  (27% against 20%). The turning tap and the pin lose to the upright pump on both.
- **The tube** acts 6 to 8% short, because the valve replaces its last half piece. In Codex's small test, fixing it moved the tap from 44% to 40%.
- Lumps are averaged out along the tube. If the whole tube thickened at once, the Bowden numbers would be worse.
