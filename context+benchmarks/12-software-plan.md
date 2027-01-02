# Henna machine software plan

_Checkpoint: Jan 2, 2027. A plan only: no code has been written and nothing has been built._

_Status: draft, awaiting review. Not reviewed yet._

The machine draws one short stroke at a time. It looks at the hand, draws for a second or two, lifts, checks the line and looks again. That suits simple designs with gaps of about 1 mm or more. Bridal detail probably needs the machine to follow the hand while it draws, decided after a test on a real hand.

Nothing here has been built. Numbers marked *start* are first guesses to tune on the machine.

## How the parts connect

![Your laptop decides, two small boards move the machine](images/software-parts.png)

Three choices shape everything else:

- **Two small boards, no Linux computer.** The recommended motor board is a [FYSETC E4](https://fysetc.github.io/E4), which has four motor drivers built in. It runs FluidNC, free motion software set up with one settings file. A Pico you own runs everything else. Both plug into your laptop by USB. The choice isn’t confirmed and nothing has been bought.
- **Only one stroke is ever waiting.** The app sends the next stroke only after the last one has finished and been checked.
- **The cradle and nozzle lean move only between strokes, with the nozzle raised.** During a stroke, only the frame, lift and pump move. This is much easier to write, test and keep safe.

## One session, start to finish

![The machine looks again before every short stroke](images/software-session.png)

One session covers one side of one hand. The palm is a separate session with its own scan. A full design with 4 m of lines would take roughly 30 minutes of drawing: 11 minutes with henna flowing at 6 mm/s, and the rest for lifting and looking about 400 times. That is my estimate, and the first simple flower should take only a few minutes.

## Measuring the hand

The phone finds the outline and the webcam measures the height. A photo alone can’t give height well enough, because the nozzle has to stay about 1 mm above curved skin.

The webcam doesn’t look straight down. It sits beside the nozzle and tilts about 33° toward the tip, so the app must use its measured position and angle whenever it aims at a marker or turns a picture into positions. The laser must hit the skin from a clearly different angle than the webcam’s, at least 25° apart (*start*), or the line won’t shift enough to show height.

1. **Find the hand.** [MediaPipe Hand Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker/python) marks 21 points, such as knuckles and fingertips, and says left or right. Use it only for rough placement.
2. **Set the scale.** Small printed square markers on the cradle rim tell [OpenCV](https://docs.opencv.org/4.x/df/d4a/tutorial_charuco_detection.html) how many pixels make a millimeter.
3. **Scan the shape.** A low-power laser draws a thin line across the hand while the webcam passes over it. Where the skin is higher, the line shifts in the picture, and that shift gives the height. Expect a few minutes for several passes at a few cradle angles.
4. **Build one surface.** [Open3D](https://www.open3d.org/) joins the passes into a 3D skin surface. Fill small holes, and mark anything the camera couldn’t see as “do not draw”.
5. **Check it.** If two passes disagree by more than 0.5 mm (*start*), the hand moved, so scan again.

The laser is a new part. Buy a line laser labeled Class 2 or lower (1 mW or less), run it only while scanning with the lid closed, and don’t look into it. Until it is fitted, paper and a 3D-printed hand work without it, because their shapes are already known.

## Placing the design

Designs are SVG files made of center lines, not filled shapes, because the nozzle draws lines. [Inkscape](https://inkscape.org/) makes them for free. Each line carries a width, and solid areas become rows of lines.

- **Version 1, a sticker.** The design sits on the hand photo. You drag, turn and resize it. The app wraps it onto the scanned surface by flattening that patch of skin with [libigl](https://libigl.github.io/libigl-python-bindings/tut-chapter4), so a petal keeps its shape on a curve.
- **Version 2, a fitted design.** Pieces attach to knuckles, fingers and wrist, so one design stretches to suit any hand.

Before you can press Draw, the screen colors each line:

- **Green:** the nozzle reaches it within 20° of square to the skin.
- **Yellow:** 20 to 30°, so the line may be rougher.
- **Red:** out of reach, or closer to its neighbor than the gap limit. Move it or leave it out.

Expect the most red at fingertips and hand edges, which the simulation found hardest to reach. Over both sessions it reached 76 to 81% of the hand within 20° and 85 to 87% within 30°, depending on hand size. The screen is a web page on your laptop: [FastAPI](https://fastapi.tiangolo.com/) serves it and [Fabric.js](https://fabricjs.com/) handles the dragging.

## Turning a design into motion

1. **Clean the lines.** [vpype](https://vpype.readthedocs.io/en/latest/reference.html), a free tool for pen plotters, joins lines that touch and removes needless points.
2. **Choose a cradle roll and a lean for each part.** The nozzle leans to exactly three positions: 50° left, upright and 50° right. The app picks the pair that points the nozzle most squarely at the skin and reuses it for as many lines as it can, because every roll can shift the hand. Changing the lean is slow: the cradle must level and the nozzle must go to its lean spot, so do everything at one lean before the next.
3. **Cut lines into strokes.** Start a new stroke where the best angle changes or after about 2 seconds of drawing (*start*, about 12 mm at 6 mm/s). Strokes overlap by 0.5 mm (*start*) so joins don’t show.
4. **Order the strokes.** Draw the far side first and work toward the nozzle’s parking spot, so the machine never leans over wet henna. At each lean, finish one cradle angle before the next.
5. **Work out the motor positions.** The nozzle pivots 62 mm above its tip. Leaning 50° swings the tip 47.5 mm sideways and 22 mm up, so the frame and lift must move to cancel that.
6. **Add travel moves.** Plan a route around the frame, panels and cradle, because a straight line between two strokes can hit them. Use a small set of checked stopping points at full travel height, and go from one to the next. If no clear route exists, skip the stroke and tell you. Between close strokes, lift at least 5 mm above the highest skin nearby (*start*), cross, then come down slowly.
7. **Run the safety check** on every point, described under safety limits.

The simulation code already picks roll and lean and checks for collisions (`a2.py` and `check.py`), so start from that instead of writing it again.

## Henna timing

Henna keeps flowing after the pump stops, so the pump has to act early. The dispenser is a 5 mL syringe right above the tip, with no tap. To end a line, the pump motor pulls the plunger back a little. The software treats each filling as different and measures how much pull-back it needs.

**For each filling**

1. Push out the air, then prime over the waste cup until the flow is steady. Time this on the real syringe.
2. Draw a test strip of short lines with different pull-back amounts and start timings.
3. The webcam picks the setting with the cleanest ends and measures the line width.
4. Save those numbers for this filling. If no setting works, the henna is too thick, lumpy or full of air, or the plunger rubber is sticking.

**For each stroke**

1. Come down to 1 mm above the skin.
2. Push the plunger forward by the last pull-back amount, then start moving.
3. Draw at 6 mm/s (*start*), with the pump matched to the speed.
4. Pull the plunger back just before the end, then lift.

**In FluidNC**, set up the pump as a fourth axis. The app puts a pump distance in every move, so henna flow stays matched to the nozzle. It must also work out each move’s speed so the nozzle, not the pump, sets the pace. With a 12 mm syringe bore and a screw that moves 1 mm per turn, one tiny motor step pushes about 0.035 µL, or one step per 0.18 mm of a 0.5 mm line. That is fine enough.

The pull-back is part of the same motion as the frame, so it stays in step with the nozzle. The risk is a sticky plunger. In simulation, a pull-back that arrives about 0.2 seconds late loses its advantage over a tap, and 25% too much sucks in air. Test this by hand, then on paper. Each time the pump changes direction, a little play is lost before the plunger moves, guessed at 0.05 to 0.1 mm. Measure it once on the real unit and save it as one setting, which the software adds at every change of direction. Keep that setting on while drawing the test strip, so the strip only sets the real plunger movement and the play isn’t corrected twice. Repeat the measurement several times: steady play is harmless, but play that varies from line to line isn’t.

After a pause, draw a 10 mm test line on the card before returning to the hand. How long henna can sit in the tip before it dries is unknown, so measure it on paper.

## Tracking the hand and checking lines

**Before each stroke,** the webcam looks at the skin nearby and compares it with the scan. It matches skin texture, lines already drawn, and four to six small removable dot stickers placed outside the design. The app shifts the next stroke to match.

**After each stroke,** the webcam compares pictures from before and after. Comparing the two works on any skin tone better than looking for a fixed henna color.

| What it sees | What it does |
| --- | --- |
| Line is missing or has a gap | Redraws only the missing piece, once |
| Line is too thin or too thick | Adjusts the pump for the next strokes |
| A blob | Moves or drops nearby lines so nothing merges |
| Line is more than 0.5 mm off | Looks again and shifts the lines around it to fit |
| Three bad strokes in a row | Pauses and asks you |

It can add henna but never remove it. Wiping a mistake is a job for a person, with the machine paused.

### Why bridal detail needs more than this

To follow a moving hand in the middle of a stroke, each correction has to arrive quickly. FluidNC lets the app keep only a few short moves waiting, so a total delay of about 0.45 seconds looks possible, camera included. That is an estimate nobody has tested on this machine. Klipper, the 3D printer software considered earlier, plans about [1 second ahead](https://klipper.discourse.group/t/how-to-make-joystick-jogging-smoother-and-lower-latency/25898) and needs a Linux computer.

Lines 0.6 mm wide with 0.6 mm gaps need the spread between neighboring lines to stay under 0.20 mm. I reused the earlier simulation’s hand-movement model to compare:

| How the hand is followed | Still hand | Restless hand |
| --- | --- | --- |
| Look once a minute | 0.33 mm | 0.74 mm |
| Look before every 2-second stroke | 0.19 to 0.28 mm | 0.40 to 0.45 mm |
| Live tracking, corrections about 0.45 seconds late | 0.16 mm | 0.19 mm |
| Live tracking, corrections about 1.4 seconds late | 0.19 mm | 0.37 mm |

Looking before every stroke helps, but only just reaches bridal detail, and only with a still hand and a very steady camera measurement. Live tracking passes for a restless hand only if the total delay stays under about 0.5 seconds. All of this rests on a guess about how much a resting hand moves, so measure that first. Live tracking would be new app code on the same boards, not a new controller.

Correction, Jan 2: an earlier version of this plan said the live tracking simulation assumed corrections within about 0.1 seconds. It assumed pictures about 0.45 seconds old on average.

## Calibration, in order

Each step relies on the ones before it. Steps 1 to 6 are done once, then again if something is moved or bumped.

| # | What | How | Good enough when (*start*) |
| --- | --- | --- | --- |
| 1 | Motor distances | Move 100 mm, measure with calipers, correct the setting | Within 0.1 mm |
| 2 | Square frame | Draw a 100 mm square with a pen, compare the diagonals | Within 0.3 mm |
| 3 | Camera lens | Photograph a printed [ChArUco board](https://docs.opencv.org/4.x/df/d4a/tutorial_charuco_detection.html) from about 20 angles in OpenCV | Average error under 0.5 pixel |
| 4 | Camera to machine | Move the webcam over one marker at many positions | Within 0.15 mm |
| 5 | Cradle axis | Fix a marker board to the cradle, roll it, find the center it turns around | Within 0.2 mm |
| 6 | Laser line | Scan a flat plate and a printed step of known height. First check that the webcam sees the whole line clearly, above all at the end toward the fingertips, where it is dimmest | Within 0.2 mm |
| 7 | Nozzle tip, every new tip | Touch a plate for height, then draw a small cross at each lean and let the webcam find it | Within 0.15 mm |
| 8 | Henna, every new cone | Prime and draw the test card | Clean ends, right width |

Step 7 needs a small switch that senses the lift being pushed up. The same switch notices if the tip ever touches skin.

## Safety limits and faults

The stop button works without any software. It cuts motor and servo power directly, and only the green button restores it. Everything below is a second layer.

### Limits every move must pass

One piece of code, the gatekeeper, checks every point of every move. Nothing else may send motion. These values come from the computer model, so confirm them on the real machine with no hand inside.

| Limit | Value |
| --- | --- |
| Tip to skin while drawing | 1 mm target, refuse below 0.5 mm (*start*) |
| Tip or nozzle holder to pad and cradle | Refuse below 3 mm (*start*) |
| Cradle roll, palm down | −45° to +15° |
| Cradle roll, palm up | −15° to +45° |
| Lift travel | −15 to 62 mm. A few hand-edge points need about 1 mm lower, so treat them as out of reach |
| Lean change | Only at one spot: head −75, beam 185, lift 55, with the cradle level. Arrive upright, drop to 55, lean fully, then rise. Never at the parking spot or with the cradle rolled |
| Cradle roll change | Only with the nozzle raised clear of everything |
| Travel moves | Lift at 60 mm or higher, along a planned route around obstacles. Every move, at any height, has its whole path checked for collisions at its own lean and roll |
| Speed near skin | 6 mm/s drawing, 2 mm/s coming down (*start*) |

Also set FluidNC’s own travel limits: head −150 to 150 mm, beam 6 to 240 mm, lift −15 to 62 mm, pump 0 to 44 mm. The head’s range also depends on the lean, so the gatekeeper must check it: −150 to 135 mm upright, −150 to 10 mm at +50°, and −75 to 150 mm at −50°. The nozzle tip sits 99 mm forward of the beam. Park upright at head −100, beam 185, lift 58. These numbers come from the 3D model with the 5 mL syringe, and nothing is built yet. The model found no clash at the drawing positions it tried, palm up or palm down, but straight travel moves did hit the frame or panels. FluidNC’s limits still apply if the app has a bug, but they can’t prevent every crash, because each number can be within its limit while the syringe unit still hits something. Only the gatekeeper’s full path check catches that.

The stand beside the hand holds three places the nozzle visits upright: the touch spot (head 105, beam 107), the test card (head 105, beam 71) and the waste cup (head 105, beam 134). Its top is at 12 mm, so keep the tip above that everywhere except inside the cup. Measure the real cup’s rim and depth before lowering the nozzle into it.

### What happens when something goes wrong

| Fault | How it is noticed | What the machine does |
| --- | --- | --- |
| Hand moved more than 3 mm | Phone or webcam | Finishes the stroke (2 seconds at most), lifts, rescans |
| Tip touched something | Lift switch on the Pico, opened outside a planned touch-down | Pico drops the relay itself, without waiting for the laptop. Green button, then home again |
| Camera stops sending pictures | Picture is over 0.5 seconds old | No new stroke starts |
| App crashes, laptop sleeps or the Pico’s cable falls out | Pico hears nothing for 1 second (*start*) | Pico cuts motor power. The nozzle stays where it stopped and can ooze, so lift it by hand |
| Pico freezes | Its own watchdog timer restarts it, and the app stops hearing from it | The relay drops out and cuts motor power |
| E4 disconnects or restarts | App stops hearing from it | App tells the Pico to cut motor power. Home again before drawing |
| Motor slips | Recheck at the home switch between sections, over 0.2 mm off | Stops and asks for a new home |
| Henna runs out or clogs | Two missing lines, or pump at its end | Pulls the plunger back, parks, asks for a refill |
| Pump pushes too hard | Overload switch on the syringe unit opens at about 34 to 36 N of plunger force (calculated, test it). A broken wire reads the same way | The app stops the motion, pulls the plunger back, lifts and parks, then asks you to clear the clog. Until you confirm, the pump may only pull back, never push. After a trip, the first 0.3 mm of pulling back only resets the switch and doesn’t move the plunger. If the switch is still open after 1 second (*start*), the Pico cuts motor power. The pump motor’s current is also set low as a backup |
| Pull-back is wrong | Too little: tails or drips. Too much: gaps at line starts | Parks and draws the test strip again, then asks you if it still fails |

Before every session, test the pump over the waste cup: push a little henna out, pull back, and watch the tip for 3 seconds (*start*). Don’t draw on a hand if it drips.

Seven things to know:

- **A touch is sensed by software, so it isn’t instant.** The lift screw only pushes up, so in the designed machine a tip on skin carries the lift’s own weight and not the motor’s force. A spring carries most of that weight, leaving about 1.6 N on the tip. If the spring fails it could reach about 7 N, so the touch stop still matters. Both are estimates.
- **Planned touch-downs get a short window.** The laptop asks the Pico to allow one slow touch-down, and the Pico ends that window by itself after a time limit. Inside it, the relay still drops if the switch stays open longer than 0.5 seconds (*start*). Outside it, any opening longer than 5 to 10 milliseconds (*start*) drops the relay, so vibration doesn’t trip it.
- **After a touch trips the relay, start again.** The lift shouldn’t drive down without power, and the nozzle can be raised by hand. The plunger can’t pull back without power, so the tip may drip. Take the hand out, press green, home again, and set the pump’s starting point again because its position is no longer known.
- **A software stop has its own command.** FluidNC acts on its hold and reset characters as soon as they arrive, while ordinary commands wait in line. The stop button is still the real stop.
- **The Pico’s cutoff must be proven.** Close the app, pull each USB cable and time how long the motors take to lose power. Time the touch switch the same way. The Pico’s “relay on” signal must match the wiring, because a low-triggered relay module works the opposite way from a transistor. Repeat the bench tests after any change.
- **After any power cut, the tip may drip.** The pump has stopped, but leftover pressure can drip. Lift the lid, slide the hand out, and always home again before drawing.
- **Set the pump’s overload switch by measured force.** Normal pushing is expected to take 21 to 30 N, which is close to the 34 to 36 N trip point. On the bench, adjust the springs while pushing on a scale (1 N is about 100 g), and trip it ten times to see how much it varies. Then measure real henna flowing. If normal pushing comes within about 4 N of the trip point (*start*), thin the henna or slow down, and don’t just tighten the springs. Last, set the motor current so the motor stalls a little above the highest measured trip force.

Before any real hand goes in, test every fault above with an empty cradle, then a dummy hand, and have someone qualified check the machine.

## Build order

Each stage ends with a test, and the next one waits until it passes. The dates are targets I worked back from May 15, and they assume parts arrive in January.

| Stage | What you build | It passes when | Target |
| --- | --- | --- | --- |
| 0. No parts needed | Draw a five-petal flower in Inkscape. Film your resting hand from above for 3 minutes beside a ruler. | You know how far a resting hand drifts | Jan 8 |
| 1. Boards talk | FluidNC on the E4, the watchdog on the Pico, both plugged into the laptop, one loose motor turning | The stop button kills the motor, and it stays off until green | Jan 24 |
| 2. Pen on paper | Frame moves and homes. A pen draws the flower. | Two drawings of the flower match within 0.5 mm | Feb 14 |
| 3. Henna on paper | Pump, priming and test strip. Test the pull-back at line ends first. | 1 mm lines with 1 mm gaps don’t merge, and line ends land within 0.8 mm | Mar 7 |
| 4. Curved dummy hand | Cradle roll, lean, scanning and the gatekeeper, on a 3D-printed hand | The nozzle follows the curve without ever touching | Apr 4 |
| 5. The full app | Pick, place, draw and check, still on the dummy | Someone else can run it from the screen alone | Apr 18 |
| 6. Break it on purpose | Every fault in the table, plus a qualified check | Each fault ends the way the table says | Apr 25 |
| 7. Real hand | The simple flower, 1 mm gaps, a second person at the stop button | A clean flower with no touch | May 2 |
| 8. Bridal detail | Build live tracking, if the stage 0 film shows it’s needed | 0.6 mm lines and gaps stay separate | After May 15 unless stages run early |

### Parts of the app

Build these as separate Python files so each can be tested alone.

| File | Job | Needed by stage |
| --- | --- | --- |
| `designs` | Read an SVG into lines with widths | 2 |
| `planner` | Strokes, order, roll, lean, motor positions | 2 (flat), 4 (curved) |
| `gatekeeper` | Refuse unsafe moves | 2 |
| `machine` | Talk to the E4 and the Pico, one stroke at a time. The Pico also needs its own small program for the watchdog, relay, switches, servos, laser and roll motor. | 2 |
| `henna` | Priming, test card, timing for each cone | 3 |
| `cameras` | Pictures, lens correction, markers | 3 |
| `scan` | Hand shape from the laser line | 4 |
| `tracker` | Find hand movement before each stroke | 4 |
| `checker` | Compare before and after pictures | 5 |
| `screen` | The page you use | 5 |

Write `planner` and `gatekeeper` with a preview that draws the planned path on screen. Then most mistakes show up before a motor moves, and you can start before any parts arrive.

## To settle before buying and CAD

### Changes this plan asks of the machine

The first five fit in the working copy of the 3D model, which isn’t published yet. The touch plate, test card and waste cup share a stand to the right of the hand.

- [ ] **A mount for a small line laser** on the opposite side of the nozzle from the webcam, leaning about 25° from upright, with its line running along the hand through the tip point. It needs a wide lens, at least 45° each side (sold as 90°). Finger sides may hide the line in places, so expect gaps in the scan.
- [ ] **A switch between the lift nut and the lift body** that trips when the tip is pushed up, and a flat touch plate at the parking spot.
- [ ] **Flat spots for four printed markers** on hard parts of the cradle, about 15 mm square, never on foam and never where a hand or thumb rests. At least three must show at every cradle roll, and not in one line. Spread them toward the wrist and fingertip ends on both sides. The two front tabs in the first model get covered, so they need new places. One more marker stays fixed on the base, in view when the machine parks, so a shifted camera can be told from a shifted cradle (30 mm square at x −78, y 86, top at z −20 mm).
- [ ] **A test card holder and waste cup** the nozzle can reach without crossing the hand.
- [ ] **One of your two 5 V relay modules** wired in series with the restart circuit, powered from the Pico’s USB supply. Losing USB power should drop it. Check on the bench that the Pico’s 3.3 V signal switches it fully off, because some 5 V modules don’t release at 3.3 V.
- [ ] **Space for the new boards** in the electronics box: the E4 (90 × 67 mm), the Pico and one small TMC2209 driver for the roll motor. Without the rolling cradle, the extra driver isn’t needed.

### Which board runs what

| Board | Motors and outputs | Switches |
| --- | --- | --- |
| FYSETC E4, 12 to 24 V | Two frame motors, lift motor, pump motor | Beam home, head home, lift home |
| Pico, by USB | Roll motor (through a TMC2209), lean servo, laser, relay | Tip touch, roll zero, pump overload (wired COM and NO, held closed in normal use) |

- **All four E4 motor drivers and all three of its switch inputs are used.** Anything added later goes on the Pico.
- **The pump has no home switch.** Set its starting point by hand at each refill.
- **Touch down slowly when measuring tip height.** The touch signal goes from the Pico to the laptop to the E4, which adds a small delay.
- **Give the servos their own 5 V supply**, with its ground joined to both boards. The lean servo needs a metal-gear type of about 9 kg-cm, which can briefly draw 2 to 3 A (from memory, so check its data sheet). Allow at least 3 A at 5 V, with its own fuse.
- **Cost:** I found the E4 at [$43.90](https://www.esp32s.com/product/3d-printer-motherboard-e4-v1-0-esp32-motherboard-control-board-integrated-tmc2209-driver-with-wifi/) and [$48.68](https://www.newegg.com/p/2S7-09SZ-005R9) before delivery, and the extra driver is about $6. The Jackpot3 is about $77 with six drivers. If delivery brings the E4 close to that, buy the Jackpot3.

### Still unknown

- Whether a phone or the Logitech webcam takes the whole-hand photo. One webcam could do both by taking several pictures and joining them.
- Whether the E4 and Pico are the final choice. Using your own ESP32 with plug-in drivers is cheaper but needs much more wiring.
- Whether the Logitech can focus close enough to see a 0.5 mm line. It has to be opened and refocused by hand.
- The 5 mL syringe unit’s final size, weight and overload force, which are still being checked.
- The budget, which now also includes the laser, a switch and the motor board.

## Sources

Pages are linked where they are used. Machine sizes, limits and simulation figures come from this project's own work, described in [09](09-corexy-cradle-design.md). The hand-following table comes from [look_interval.py](software/look_interval.py) and the earlier retest.

I linked Open3D, Inkscape, FastAPI and Fabric.js from memory and did not open their pages today. The laser’s safety class limit is also from memory, so read the label and the seller’s data sheet before buying.
