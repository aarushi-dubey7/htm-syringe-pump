Read ../common.md, ../params.json, ../v2.md, earlier-report.md. prec2.py is your earlier precision model of machine A2.
# Job: does the detailed design still hold its precision?
The detailed CAD changed these things. Update the model and rerun the full setup (preload, pinch valve, pad and stop, tracking, spring, 6 mm/s), and the same without live tracking (the camera instead re-measures the hand every 60 s, between lines).
- Head mass goes from 0.45 kg to [0.75, 0.90, 1.05] kg: the syringe pump rides on the head, centred about 45 mm in front of the cross bar.
- Pinch valve is 50 mm above the tip opening instead of 15 mm: 50 mm of 2 mm bore silicone tube plus tapered tip lies below it. Work out the extra start and stop delay and drool from the tube's stretch and paste (assumptions in ../detail/report.md, paste yield 30 to 200 Pa), and also give the 15 mm and 30 mm cases.
- Rail wheels: two above and two below each rail, 24 mm diameter, 80 mm apart along the rail and 40.8 mm apart in height. Head wheels 68 mm apart sideways, 40.8 mm in height. Lower wheels are pressed by eccentric nuts.
- Height slide is an MGN12 rail and block instead of a printed slide: play assumed [0.005, 0.015, 0.03] mm over a 35 mm long block. Report the sideways error at the tip, about 60 to 150 mm below it.
- Lean pivot is an M5 screw in two MR115 bearings; stops as before.
- Head plate bends 0.037 mm at the tip per 1 N sideways (simulated); use stiffness 27 N/mm in series with everything else.
- Cradle roll drive is 60:20 teeth instead of 40:20.
- Speeds 6 mm/s drawing, 60 mm/s moves, acceleration 200 mm/s2: does the heavier head overload an LK4-type NEMA17 or excite visible vibration at line starts and corners? Estimate the lowest natural frequency.
Report before and after for small, medium and large hands, back and front: machine repeatability 95 percent and builds passing out of 200, edge error 95 percent, line-end error 95 percent, and the spread (sigma) between two neighbouring lines drawn 60 s apart, which must stay at or below 0.15 mm for 0.5 mm lines with 0.4 mm gaps and 0.20 mm for 0.6 mm gaps. Say in plain words whether the pump should stay on the head or move to the frame with a tube of about 500 mm (work out that delay too), and which valve position to use.
Files: prec3.py, test_prec3.py, results.json, report.md under 600 words, chart.png.
