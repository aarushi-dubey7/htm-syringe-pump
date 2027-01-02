# Henna machine software plan

_Checkpoint: Jan 1, 2027. A plan only: no code has been written and nothing has been built._

_Status: draft, awaiting review. Not reviewed yet._

The machine draws one short stroke at a time. It looks at the hand, draws for a second or two, lifts, checks the line and looks again. That suits simple designs with gaps of about 1 mm or more. Bridal detail needs a faster control system, chosen after a test on a real hand.

Nothing here has been built. Numbers marked *start* are first guesses to tune on the machine.

## How the parts connect

![Your laptop decides, a small Linux computer times, two boards move](images/software-parts.png)

Three choices shape everything else:

- **A separate Linux computer runs Klipper.** Klipper is free 3D printer software that needs [a Linux computer](https://www.klipper3d.org/FAQ.html), and its makers [advise against virtual machines](https://klipper.discourse.group/t/running-klipper-in-a-virtual-machine-vm/6325). A MacBook can run the app but not Klipper. Use an old laptop with Linux, or a Raspberry Pi. A Pi Zero 2 W was [$15 in August 2026](https://magazinmehatronika.com/en/the-2026-raspberry-pi-pricing-and-buying-guide/), and I’d allow about $40 with its card, power supply and USB hub. The Picos you own can’t do this job.
- **Only one stroke is ever waiting.** The app sends a stroke through Moonraker, Klipper’s web connection, which [answers when the commands finish](https://moonraker.readthedocs.io/en/latest/external_api/printer/). If the app crashes, the current stroke ends with the tap shut and the nozzle raised, and nothing follows.
- **The cradle and nozzle lean move only between strokes, with the nozzle raised.** During a stroke, only the frame, lift, pump and tap move. This is much easier to write, test and keep safe.

## One session, start to finish

![The machine looks again before every short stroke](images/software-session.png)

One session covers one side of one hand. The palm is a separate session with its own scan. A full design with 4 m of lines would take roughly 30 minutes of drawing: 11 minutes with henna flowing at 6 mm/s, and the rest for lifting and looking about 400 times. That is my estimate, and the first simple flower should take only a few minutes.

## Measuring the hand

The phone finds the outline and the webcam measures the height. A photo alone can’t give height well enough, because the nozzle has to stay about 1 mm above curved skin.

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

Expect the most red at fingertips and hand edges, which the simulation found hardest to reach. The screen is a web page on your laptop: [FastAPI](https://fastapi.tiangolo.com/) serves it and [Fabric.js](https://fabricjs.com/) handles the dragging.

## Turning a design into motion

1. **Clean the lines.** [vpype](https://vpype.readthedocs.io/en/latest/reference.html), a free tool for pen plotters, joins lines that touch and removes needless points.
2. **Choose a cradle roll and a lean for each part.** The nozzle leans to exactly three positions: 50° left, upright and 50° right. The app picks the pair that points the nozzle most squarely at the skin and reuses it for as many lines as it can, because every roll can shift the hand.
3. **Cut lines into strokes.** Start a new stroke where the best angle changes or after about 2 seconds of drawing (*start*, about 12 mm at 6 mm/s). Strokes overlap by 0.5 mm (*start*) so joins don’t show.
4. **Order the strokes.** Draw the far side first and work toward the nozzle’s parking spot, so the machine never leans over wet henna. Finish one cradle angle before the next.
5. **Work out the motor positions.** The nozzle pivots 62 mm above its tip. Leaning 50° swings the tip 47.5 mm sideways and 22 mm up, so the frame and lift must move to cancel that.
6. **Add travel moves.** Lift at least 5 mm above the highest skin nearby (*start*), cross, then come down slowly.
7. **Run the safety check** on every point, described under safety limits.

The simulation code already picks roll and lean and checks for collisions (`a2.py` and `check.py`), so start from that instead of writing it again.

## Henna timing

Henna keeps flowing after the pump stops, so the tap has to act early. The software treats each cone as different and measures it. This assumes the turning tap, which isn’t confirmed yet. A pull-back valve would need the same steps and one extra setting.

**For each new cone**

1. Prime over the waste cup. The round 3 dispenser simulation puts the median at about 90 seconds and the 95th percentile at about 200 seconds, using about 0.36 mL at the 95th percentile. These are for the turning tap with middle-guess henna.
2. Draw a test card of short lines with different start and stop timings, from 0 to 0.4 seconds early.
3. The webcam picks the timing with the cleanest ends and measures the line width.
4. Save those numbers for this cone. If no timing works, the cone is too thick, lumpy or full of air.

**For each stroke**

1. Come down to 1 mm above the skin.
2. Open the tap and start the pump slightly before moving.
3. Draw at 6 mm/s (*start*), with the pump matched to the speed.
4. Shut the tap slightly before the end, then lift.

**In Klipper**, set up the pump as the extruder, so henna flow follows nozzle speed automatically. Klipper [insists on a heater and temperature sensor](https://www.klipper3d.org/Config_Reference.html) for an extruder. Leave the printer’s sensor plugged in, unplug the heater itself, and set the minimum extrusion temperature to 0. With a 14.5 mm syringe and an M6 screw, one tiny motor step pushes about 0.05 µL, or one step per 0.26 mm of a 0.5 mm line. That is fine enough.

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

Klipper plans about [1 second ahead](https://klipper.discourse.group/t/how-to-make-joystick-jogging-smoother-and-lower-latency/25898), so it can’t follow a moving hand in the middle of a stroke. The earlier simulation of live tracking assumed corrections within about 0.1 seconds. Live tracking is therefore a different controller, not an add-on.

Lines 0.6 mm wide with 0.6 mm gaps need the spread between neighboring lines to stay under 0.20 mm. I reused the earlier simulation’s hand-movement model to compare:

| How the hand is followed | Still hand | Restless hand |
| --- | --- | --- |
| Look once a minute | 0.33 mm | 0.74 mm |
| Look before every 2-second stroke | 0.19 to 0.28 mm | 0.40 to 0.45 mm |
| Live tracking | 0.16 mm | 0.19 mm |

Looking before every stroke helps, but only just reaches bridal detail, and only with a still hand and a very steady camera measurement. All of this rests on a guess about how much a resting hand moves, so measure that first. If live tracking is needed, the fallback is the single ESP32 controller already sketched for this machine. It needs new motor drivers and custom code.

## Calibration, in order

Each step relies on the ones before it. Steps 1 to 6 are done once, then again if something is moved or bumped.

| # | What | How | Good enough when (*start*) |
| --- | --- | --- | --- |
| 1 | Motor distances | Move 100 mm, measure with calipers, correct the setting | Within 0.1 mm |
| 2 | Square frame | Draw a 100 mm square with a pen, compare the diagonals | Within 0.3 mm |
| 3 | Camera lens | Photograph a printed [ChArUco board](https://docs.opencv.org/4.x/df/d4a/tutorial_charuco_detection.html) from about 20 angles in OpenCV | Average error under 0.5 pixel |
| 4 | Camera to machine | Move the webcam over one marker at many positions | Within 0.15 mm |
| 5 | Cradle axis | Fix a marker board to the cradle, roll it, find the center it turns around | Within 0.2 mm |
| 6 | Laser line | Scan a flat plate and a printed step of known height | Within 0.2 mm |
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
| Lift travel with the tap dispenser | −15 to 62 mm |
| Lift above 60 mm | Forward-back position must be 0 or more |
| Roll or lean change | Only with the nozzle raised clear of everything |
| Full lean and full roll the same way | Forbidden with the lift under 50 mm, because the tap servo or laser can hit the cradle |
| Speed near skin | 6 mm/s drawing, 2 mm/s coming down (*start*) |

Also set Klipper’s own travel limits: head −125 to 125 mm, beam −14 to 190 mm, lift −15 to 62 mm, pump 0 to 56 mm in the current model. Park at head −100, beam 185, lift 58. They still apply if the app has a bug, but they can’t protect the pad alone, because its height changes as the cradle rolls.

### What happens when something goes wrong

| Fault | How it is noticed | What the machine does |
| --- | --- | --- |
| Hand moved more than 3 mm | Phone or webcam | Finishes the stroke (2 seconds at most), lifts, rescans |
| Tip touched something | Lift switch | Emergency stop at once |
| Camera stops sending pictures | Picture is over 0.5 seconds old | No new stroke starts |
| App crashes or laptop sleeps | No next stroke arrives | Current stroke ends with the tap shut and nozzle raised |
| Linux computer freezes or its USB cable falls out | Pico stops hearing from it | Relay cuts motor power within a few seconds |
| One board disconnects | Klipper | Klipper shuts down and the relay cuts power |
| Motor slips | Recheck at the home switch between sections, over 0.2 mm off | Stops and asks for a new home |
| Henna runs out or clogs | Two missing lines, or pump at its end | Shuts the tap, parks, asks for a refill |
| Pump pushes too hard | Pump spring slips at 30 N (about 180 kPa) and opens a switch on the Pico | The spring limits the force. The pump stops within one stroke, then the nozzle lifts, parks and asks you to clear the clog or check the tap |
| Tap doesn’t turn fully | Stuck shut: no line, or the pump spring slips. Stuck open: the webcam sees a drip or a tail | Stops the pump, lifts, parks over the waste cup, tries the tap once more, then asks you |

The tap servo can’t report its position, and a stiff tap may be close to its limit. So test the tap over the waste cup before every session: shut it, build up pressure for 3 seconds (*start*) and look for drips, then open it and check that henna flows. Don’t draw on a hand if either check fails.

Four things to know:

- **A touch is sensed by software, so it isn’t instant.** The lift screw only pushes up, so in the designed machine a tip on skin carries the lift’s own weight, about 270 g, and not the motor’s force.

* **Emergency stop has its own command.** Use Moonraker’s `emergency_stop`. A stop sent as ordinary G-code [waits in line](https://moonraker.readthedocs.io/en/latest/external_api/printer/) behind other commands.
* **The Pico’s cutoff must be proven.** Klipper’s `maximum_mcu_duration` setting should drop the relay when contact is lost, but it has [confusing limits](https://klipper.discourse.group/t/output-pin-maximum-mcu-duration-param/1307). Pull the cable and time it. The pin setting must match the wiring: put `!` before the pin name if the Pico drives a low-triggered relay module directly, and leave it out if a transistor sits between them. The wrong one reverses the relay, so repeat the bench tests after any change.
* **After any power cut, the tap may be stuck open.** The pump has stopped, but leftover pressure can drip. Lift the lid, slide the hand out, and always home again before drawing.

Before any real hand goes in, test every fault above with an empty cradle, then a dummy hand, and have someone qualified check the machine.

## Build order

Each stage ends with a test, and the next one waits until it passes. The dates are targets I worked back from May 15, and they assume parts arrive in January.

| Stage | What you build | It passes when | Target |
| --- | --- | --- | --- |
| 0. No parts needed | Draw a five-petal flower in Inkscape. Film your resting hand from above for 3 minutes beside a ruler. | You know how far a resting hand drifts | Jan 8 |
| 1. Boards talk | Klipper on the Linux computer, both boards connected, one loose motor turning | The stop button kills the motor, and it stays off until green | Jan 24 |
| 2. Pen on paper | Frame moves and homes. A pen draws the flower. | Two drawings of the flower match within 0.5 mm | Feb 14 |
| 3. Henna on paper | Pump, tap, priming and test card | 1 mm lines with 1 mm gaps don’t merge, and line ends land within 0.8 mm | Mar 7 |
| 4. Curved dummy hand | Cradle roll, lean, scanning and the gatekeeper, on a 3D-printed hand | The nozzle follows the curve without ever touching | Apr 4 |
| 5. The full app | Pick, place, draw and check, still on the dummy | Someone else can run it from the screen alone | Apr 18 |
| 6. Break it on purpose | Every fault in the table, plus a qualified check | Each fault ends the way the table says | Apr 25 |
| 7. Real hand | The simple flower, 1 mm gaps, a second person at the stop button | A clean flower with no touch | May 2 |
| 8. Bridal detail | Choose and build live tracking, if the stage 0 film shows it’s needed | 0.6 mm lines and gaps stay separate | After May 15 unless stages run early |

### Parts of the app

Build these as separate Python files so each can be tested alone.

| File | Job | Needed by stage |
| --- | --- | --- |
| `designs` | Read an SVG into lines with widths | 2 |
| `planner` | Strokes, order, roll, lean, motor positions | 2 (flat), 4 (curved) |
| `gatekeeper` | Refuse unsafe moves | 2 |
| `machine` | Talk to Moonraker, one stroke at a time | 2 |
| `henna` | Priming, test card, timing for each cone | 3 |
| `cameras` | Pictures, lens correction, markers | 3 |
| `scan` | Hand shape from the laser line | 4 |
| `tracker` | Find hand movement before each stroke | 4 |
| `checker` | Compare before and after pictures | 5 |
| `screen` | The page you use | 5 |

Write `planner` and `gatekeeper` with a preview that draws the planned path on screen. Then most mistakes show up before a motor moves, and you can start before any parts arrive.

## To settle before buying and CAD

### Changes this plan asks of the machine

All six fit in the working copy of the 3D model, which isn’t published yet. The touch plate, test card and waste cup share a stand to the right of the hand. The main electronics box has room to swap the LK4 board for a single ESP32 controller later.

- [ ] **A mount for a small line laser** on the webcam bracket, 35° from upright, with its line running along the hand.
- [ ] **A switch between the lift nut and the lift body** that trips when the tip is pushed up, and a flat touch plate at the parking spot.
- [ ] **Flat spots for four printed markers** on the cradle rim, about 15 mm square, visible to the cameras as the cradle rolls.
- [ ] **A test card holder and waste cup** the nozzle can reach without crossing the hand.
- [ ] **One of your two 5 V relay modules** wired in series with the restart circuit, powered from the Pico’s USB supply. Losing USB power should drop it. Check on the bench that the Pico’s 3.3 V signal switches it fully off, because some 5 V modules don’t release at 3.3 V.
- [ ] **Space and power** for the Linux computer, if it’s a Raspberry Pi.

### The LK4 board label

The board’s label decides how Klipper is loaded. Look for the words printed on the board itself.

| Label | What it means |
| --- | --- |
| LGT\_KIT\_V1 | [Reported on an LK4 Pro](https://klipper.discourse.group/t/longer-lk4-pro-2019-issues-in-setting-up-biqu-microprobe-v2/24880) running Klipper |
| LGT\_KIT\_V2\_X | Klipper’s 2022 LK4 X [settings file](https://the-tk.com/cgit/kutter/plain/config/printer-longer-lk4x-2022.cfg) is a starting point |
| L3DP04B01 | Found in the [related LK1](https://klipper.discourse.group/t/longer-lk1-alfawise-20-klipper-setup-configuration-issues/17720), where Klipper was made to work. The printer’s touch screen went dark. |
| Anything else | Work out the pins first, or buy a common replacement board |

The label also decides how many switches the board can take. Extra switches can go to the Pico. Klipper then [allows up to 0.25 mm of overshoot](https://www.klipper3d.org/Multi_MCU_Homing.html) when homing at 10 mm/s, so home slowly.

### Still unknown

- Which phone is used, which decides how its pictures reach the laptop.
- Whether an old laptop could run Linux.
- Whether the Logitech can focus close enough to see a 0.5 mm line. It has to be opened and refocused by hand.
- Which dispenser is final.
- The budget, which now also includes the laser, a switch and possibly a Raspberry Pi.

## Sources

Pages are linked where they are used. Machine sizes, limits and simulation figures come from this project's own work, described in [09](09-corexy-cradle-design.md). The hand-following table comes from [look_interval.py](software/look_interval.py) and the earlier retest.

I linked Open3D, Inkscape, FastAPI and Fabric.js from memory and did not open their pages today. The laser’s safety class limit is also from memory, so read the label and the seller’s data sheet before buying.
