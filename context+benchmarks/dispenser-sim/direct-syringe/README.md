# Syringe right above the tip, no tap
One option next to A, B, C and E. Akash has not chosen a dispenser. Nothing here has been printed or tested.

- **How it works:** a NEMA 17 motor (42 x 42 x 23 mm) turns a T8 screw with 2 mm of travel per turn. The printed pusher moves down to draw and up well under 1 mm to stop.
- **Loads:** 180 kPa on a 12 mm bore is about 20 N, plus a guessed 10 N of friction. At 30% screw efficiency that needs about 0.03 N·m, and the motor holds 0.17 N·m. It can therefore push far too hard, so the motor current has to be set low or a pressure switch added.
- **Push path:** the plunger pushes the screw up. A lock collar passes that to a 608 bearing in the top shelf, so the motor shaft does not carry it. A second collar above it takes up play when pulling back.
- **Size:** about 200 mm above the skin, 80 mm wide, 54 mm deep.
- **Weight:** about 436 g modeled with a full syringe, plus about 15 g of screws. The motor's 143 g is a guess from its size.
- **Travel:** 44 mm, which is 5 ml in a 12 mm bore.
- **Lean:** 50 degrees front or back leaves the lowest holder corner about 12 mm above a flat surface through the tip, by hand calculation. The motor sits to the side that the head does not lean to.
- **Syringe sizes are typical ones.** Measure the real syringe before printing.
- `gen.py` writes the part files (it reads helpers from `../four-feeds/gen.py`), `tryit.py` writes the moving scenes.
- **Codex review (2027-01-01), now fixed in the model:** 0.3 mm of play at the plunger clamp, washers too small to hold the 608 bearing, sliding bearings too short for the sideways load (now 35 mm long), no clamp on one side of the syringe flange, and a clip that could split between layers (now a separate flat print). Codex has not checked the fixes.
- **Still open:** the threaded screw runs straight in the 608 bearing, and the nut's spring is not drawn. Fix the M4 nuts and guide rods in place with a drop of glue. Loosen the knobs by only about 1 mm.
