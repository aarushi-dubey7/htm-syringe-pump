# Four ways to feed henna (A, B, C, E) in 3D

Standalone cutaway models of four of the six ideas in `original-drawing.png`. None is chosen yet.
Everything is cut in half at y = 0 so the henna path (brown) shows. `sheet.png` has front views, the
shut pull-back valve (bottom left) and the taps of C while refilling (bottom right).

- `gen.py` writes the parts and `main.asm.txt` into `project/`. Sizes are in mm, tip opening at z = 0.
- `tryit.py` writes the moving scenes (`project/try_it.tab.txt`).
- The model is opened with a 3D Builds artifact. The scenes are illustrated, not simulated: plunger travel,
  line thickness and rotor speed are exaggerated so they can be seen. Nothing here has been built or tested.

| | How it meters | How it stops |
|---|---|---|
| A | motor and screw push a 10 ml syringe | a servo turns a one-way tap a quarter turn |
| B | same as A | a pin slides 3.6 mm right: 3 mm shuts a 3 mm seat, the last 0.6 mm draws henna back up the tip |
| C | a 1 ml syringe, refilled from a 10 ml one through a three-way tap | a second tap just above the tip |
| E | a rotor in a twisted hole carries pockets of henna down; a spring keeps the feed syringe pushing | the rotor stops |
