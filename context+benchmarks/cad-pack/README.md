# CAD pack

_Jan 1, 2027. Nothing here has been built. Nothing has been tested on a real machine or a real hand._

> **Warning: version 3 is out of date.** It was made before the late Jan 1 decisions: the 5 mL syringe with no tap, and the old LK4 printer no longer being used. It shows an older design. Check the [09 update](../09-corexy-cradle-design.md#late-jan-1-update) before using it.

This folder has the computer drawings for the machine described in [09](../09-corexy-cradle-design.md).

## What is here

| File | What it is |
|---|---|
| [henna-cad-pack-v3.pdf](henna-cad-pack-v3.pdf) | CAD pack, version 3. It has 39 parts, each as sketch and extrude steps, a wiring drawing and the relay bench tests |
| [step-files/](step-files/) | Finished part models as STEP files |
| [step-files/00-whole-machine.step](step-files/00-whole-machine.step) | The whole machine in one file |

## Measure first

Some sizes are marked "Measure first" in the pack. They depend on the old printer, which has not been measured yet. Do not cut or print those parts until the printer is measured.

## Safety

- Someone qualified must check the machine before any hand goes in.
- The relay must be open when the Pico is off. Run the four bench tests in the pack first.
- The tap servo may be too weak for a stiff medical tap. _Replaced late Jan 1: the chosen dispenser has no tap._
- Pressure limits are in [09](../09-corexy-cradle-design.md). _The spring that slips at about 30 N is replaced by an overload switch expected at 34 to 36 N._
