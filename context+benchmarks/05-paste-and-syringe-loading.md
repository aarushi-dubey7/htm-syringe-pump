# Paste & Syringe Loading

_Source: "Henna extrusion system with robotic arm" chat, Nov–Dec 2026._

## Decision: syringe pump, fed from henna cones

A motorized cone squeezer was considered and rejected for v1:

| | Cone squeezer | Syringe pump |
|---|---|---|
| Volume per step | Changes as the cone empties | Constant |
| Ooze / lag | High (soft cone stores pressure) | Low |
| Sensors needed | Load cell (e.g. HX711) + control loop | None |
| Repeatable tip position | No (hand-cut tips) | Yes (Luer lock) |
| Leaks | Folded/taped back can burst | Sealed |

Cones stay as the **paste supply**: natural premade cones are squeezed into syringes. A cone "cartridge" is a possible v2 idea once extrusion works.

## Why bubbles matter

Air compresses, henna doesn't. Bubbles mean late line starts, dripping after the motor stops, and gaps when they reach the tip.

## Bubble-free loading from a cone

1. **Cap the tip** (Luer cap, tape or fingertip). Pull the plunger fully out.
2. **Fill bottom-up:** snip the cone, push its tip to the bottom of the barrel, squeeze while slowly withdrawing it, keeping the cone tip buried in henna.
3. **Settle:** tap tip-down on the table 10–20 times, or swing the arm in fast circles.
4. **Plunger in with a "burp wire":** a straightened paperclip or fishing line beside the rubber seal lets trapped air escape; push the plunger to the henna, then pull the wire.
5. **Purge:** tip up, uncap, push until henna comes out.
6. **Rest ~10 min tip-up**, purge again.

## Tips

- **Natural cones only.** Usually sold frozen, short ingredient list, stains orange-brown. Avoid "black henna", "instant", or PPD: chemical burns and lifelong allergy risk.
- Load at room temperature (cold paste traps more air).
- One cone fills ~3–5 syringes; freeze extras with tips capped.
- If lines still drip after the pump stops, air is still in the syringe; software retraction at stroke end also helps.
