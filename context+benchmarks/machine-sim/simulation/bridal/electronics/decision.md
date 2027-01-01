# Which electronics to build first (my call after reading Astra's report)
- Start with ready-made firmware (Klipper): the old LK4 board runs its four motors, a Pico already owned runs the fifth motor and the two servos. Klipper is made to run several boards together. CHECK FIRST: the label on the LK4 board (LGT_KIT_...), because support depends on the exact board.
- Fallback: Astra's single ESP32 design, with custom firmware. It gives faster live camera corrections but needs new motor drivers and much more code.
- First version re-checks the hand with the camera between lines instead of following it live. Simulated edge error 0.61 mm instead of 0.57 mm for a still hand, but about 1.0 mm for a restless one. Live following is a later upgrade.
- Simplified from Astra's design: one ordinary two-pole relay that holds itself on, plus a separate restart button, in place of the monitored reset module and contactor. Pressing the stop button opens motor and servo power directly. Releasing it is meant not to restart anything.
- None of this is tested. Someone qualified should check the wiring before a hand goes in.

## Update after the precision retest
The first version (hand re-checked between lines) is only good enough for simple designs with gaps of about 1 mm or more (calculated spread 0.33 mm). Bridal detail needs live hand tracking, so that upgrade is required before bridal work, not optional.

## After the safety look
- Buy a sealed, UL or ETL marked 24 V 5 A adapter. The old printer's mains supply is not reused.
- wiring.png is the drawing for the chosen parts (old board, Pico, plain two-pole relay). It replaces the ESP32 wiring table.
- Before each session: press stop, release it, and check that nothing has power until green is pressed. If something does, a relay contact may have stuck: replace the relay.
- Open question: may the TMC2209 logic pin stay powered from the Pico while motor power is off? Check its data sheet.
