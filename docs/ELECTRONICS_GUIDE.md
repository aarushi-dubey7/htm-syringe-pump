# Electronics guide · design review

**Owner** Claude. **Status** Proposed interfaces for review. Pin assignments, current limits and component selections remain **[UNVERIFIED — VERIFY BEFORE ORDERING]**. The diagram explains power and command ownership. It is insufficient for wiring.

## Start with the labels

The builder's inventory reports a Standard kit with a 5 V supply. [TheRobotStudio's follower notes](https://github.com/TheRobotStudio/SO-ARM100) distinguish the lower-voltage servo family from the 12 V variant. A supply label and a motor family name describe different things. Verify the physical follower servos, adapter revision, input polarity and supply output together before power-up. Do not connect a 12 V supply on the basis of a similar-looking connector.

The inventory also lists an Arduino Uno, 28BYJ-48, ULN2003 board and Power MB V2. Ownership gives us candidates for comparison. [PR #1](https://github.com/aarushi-dubey7/htm-syringe-pump/pull/1) reports a motor that did not move. The test record lacks a confirmed cause. A blinking input LED alone cannot confirm coil current or shaft motion.

## Proposed separation for A and B

```text
Host ── USB ── arm adapter ── servo bus ── follower
  └──── USB ── pump controller ── logic ── driver ── motor
                    ↑
             home and empty inputs

Verified arm supply  ── protected arm branch  ── arm adapter
Verified pump supply ── protected pump branch ── driver
```

The host sends plans. The pump controller owns local timing and stops. A separate pump branch lets us measure a pump fault without deliberately loading the arm supply. Separate branches alone do not provide galvanic isolation. Draw every return path, including USB shields and grounds. Use a common signal reference where a non-isolated interface requires one. Preserve the barrier where isolation is designed. Never parallel supply outputs by assumption.

| Element | Job and alternative | Evidence before selection |
| --- | --- | --- |
| Uno or alternate controller | Schedules pump movement independently of computer jitter. A host-only loop can miss a stop during a pause. | Check the [Uno pinout and schematic](https://docs.arduino.cc/hardware/uno-rev3/), board identity, timer use, queue memory, watchdog and boot output states. |
| Stepper and driver, A or B | A driver switches coil current so logic pins do not carry the motor load. A wrist drive adds mass. A bench drive trades that mass for hose lag. | Identify windings, rated voltage, current, gearing, load and driver thermal limits. The [TI ULN2003A data sheet](https://www.ti.com/product/ULN2003A) describes the chip. Confirm the actual module and its protection circuit separately. |
| Extra bus servo, C | Shares transport with the arm. It adds simultaneous current demand and a possible address conflict. | Confirm voltage match, travel mode, feedback, unique ID, bus timing and loss-of-command behavior against the exact servo documentation and [LeRobot setup](https://huggingface.co/docs/lerobot/so101). |
| Home and empty sensing | Home establishes a repeatable origin. Empty stops the drive before the plunger bottoms out. Step counts can drift after a jam. | Show switch actuation before a hard stop and define responses to an open wire, contradictory inputs or homing timeout. A limit switch cannot detect a blocked nozzle halfway through a stroke. |
| Independent stop | Stops hazardous motion even when software hangs. Loss of holding torque can let the arm fall, and stored pressure can keep paste flowing. | Review gravity support, squish zones, residual pressure and both actuator paths. Include a deliberate reset and separate restart as described in [Pilz's emergency-stop guidance](https://www.pilz.com/en-GB/support/faq/standards/articles/180045). |

## Power review worksheet

Complete one row per rail and attach the source for each value. For a given rail sum the simultaneous input currents of connected loads. Treat startup and sustained operation separately. Estimate cable drop as current times round-trip resistance. Check voltage at the load against the exact permitted range. A USB reset during a pump start invalidates synchronization.

| Rail | Source, protection and polarity | Sustained / peak input current | Lowest measured load voltage | Evidence |
| --- | --- | --- | --- | --- |
| Arm | Standard kit reported, identify label | Open | Open | Supply, adapter and servo records |
| Pump | Open | Open | Open | Driver and motor records plus bench trace |
| Logic | Check USB and external power paths | Open | Open | Board schematic and reset log |

Keep motor-current loops short and separate from sensor wiring. Review local bypass and bulk capacitance against the driver reference design. Check transient suppression, connectors, strain relief, reverse-feed paths and the weakest wire's current rating before a hardware review.

## Evidence required from Claude

1. Compare the owned combination against a purpose-sized alternative using measured plunger force, speed, temperature, cost and mass. Explain what happens when torque runs out.
2. Add a sourced, revision-specific pin table including signal direction, voltage, default state, fault state and connector orientation. Identify the cutoff circuit and independent review owner.
3. In simulation, inject stale commands, missed acknowledgments, switch faults, lost power and reboot. Require no repeated dose, no automatic restart and a logged reason for each fault.
4. After builder approval, record separate unloaded and loaded bench results. Capture shaft movement, rail voltage, resets, switch positions, stop distance and residual ooze. Leave a failed test open until a repeat run documents the fix.
