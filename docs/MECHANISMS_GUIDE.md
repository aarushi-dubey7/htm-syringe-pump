# How the pump carries force

The motor turns a screw. A guide prevents the captive nut from spinning, so the carriage translates. The carriage pushes the plunger while a cradle retains the barrel flange. Reaction returns through the frame and screw support. The coupling should transmit torque without carrying the plunger load.

| Part | Why use it | Failure to check |
|---|---|---|
| Screw and nut | Compact reduction at low speed. A belt can travel faster but needs an independent holding strategy. | A damaged or mismatched thread binds. Measure across ten pitch intervals, then test a known matching nut over the entire travel. |
| Nut pocket | Flats prevent rotation. Start with a plain nut because it is easy to inspect. | On reversal the screw may rotate before the carriage moves. Measure this lost travel under load before adding a preloaded split nut, which adds friction. |
| Guide or twin rails | Keeps side loads off the screw. A long keyed slide is simple to print. Parallel rods can be smoother if aligned. | A short guide rocks, skew rods bind. Slide by hand with the screw disengaged. Check the start, middle and end. |
| Axial support | A captured bearing or thrust pair closes the force loop into the frame. | A free sleeve only centers the shaft. Axial float spoils retraction. A washer touching the outer ring can lock the shaft. |
| Coupler | Transfers rotation while allowing small alignment errors. A clamped hub is easier to inspect than a friction fit. | A loose bore slips. A flexible coupler under thrust behaves like a spring. Mark both shafts to detect slip. |
| Plunger fork | Captures the thumb flange on both sides for controlled retraction. | A flat pusher backs away while paste still flows. Too little clearance tilts the piston. |
| Home and empty limits | Bound motion independently of step counting. | Missed steps or changed syringes invalidate software endpoints. Verify each switch stops travel toward it before a hard stop. |
| Nozzle holder | Sets a repeatable tip datum and routes hose loads into strain relief. | A hanging loop pulls the tip sideways. A soft floating tip can bounce or drag. Measure repeatability after a swap. |

## Why the offset matters

**[UNVERIFIED — VERIFY BEFORE ORDERING]** Example only. If the screw sits 20 mm below the plunger, 20 N of push creates 20 × 0.020 = 0.40 N·m of tipping moment. A guide with contact zones 40 mm apart resists this with an opposing force pair of roughly 10 N per zone. Half that separation doubles the reaction. Reduce offset, lengthen the carriage or center the drive. Check frame flex and guide friction at full extension.

## Fitting the existing bolt

A [608 has an 8 mm bore](https://it.promo.skf.com/acton/attachment/21296/f-b73d9f91-9330-4270-ad50-c9830455ca9e/1/-/-/-/16434_EN_Booklet%20DGBB.pdf). M6 describes the thread. Measure the smooth shank at several angles and positions. A sleeve must center that actual shank in the bore. Confirm runout and print fit coupons before committing the frame. A matched support may simplify this if space allows.

Retain the outer ring in the frame and locate the inner ring axially in both directions. A jammed nut pair on one side alone leaves reverse travel uncontrolled. Confirm the chosen bearing's axial rating and spacer contact geometry. If unsuitable, use a separately rated thrust arrangement. Keep clearance between rotating parts and the fixed housing.

## Predict motion, then measure it

For lead L, measured commands per output revolution N and speed n in rpm, nominal advance per command is L/N and flow is bore area × L × n. With millimetres this gives mm³/min. Divide by 1000 for mL/min. Measure actual output turns under load. Gear play, seal friction, missed steps and trapped air can dominate this nominal resolution.

Idealized available force is 2πηT/L with screw efficiency η, shaft torque T in N·m and lead in metres. Neither running torque nor efficiency is established here. Compare measured force with and without paste at the intended speed. A blocked nozzle is a fault, never a force test. See the [bench protocol](ARCHITECTURE.md).
