# HTM — Original Research Brief (Nov 2026)

> Imported from the earlier Claude chat "Henna extrusion system with robotic arm".
> This is the project-context brief written before the switch from a Cartesian gantry to the SO-ARM101 arm.
> It is kept verbatim as the research record. Later decisions that supersede parts of it are in the other files in this folder
> (start with [purpose.md](purpose.md)).

---

# HTM — Project Context & Research Brief

**Project Name:** HTM (Henna Tattoo Machine)
**Project Type:** Robotics, mechatronics, automated viscous-material dispensing
**Project Stage:** Research, conceptual design, early prototyping, and system architecture transition
**Last Updated:** November 26, 2026
**Document Purpose:** Transfer existing project knowledge into a new workspace so that a new technical collaborator can continue development without unnecessarily repeating research or revisiting previously identified engineering problems.

### Documentation and Evidence Status

This brief consolidates the available HTM project conversation history, primarily from October and November 2026.

Information is classified into the following categories:

- **Established:** Explicitly stated requirements, available hardware, preferences, or decisions made by the project owner.
- **Investigated:** Concepts and mechanisms previously considered during project research.
- **Engineering Analysis:** Technical principles, calculations, and engineering implications relevant to the investigated designs.
- **Unresolved:** Specifications, decisions, or experimental results that have not been established or cannot be recovered from the available conversation history.

The complete verbatim history of every previous conversation, generated concept image, and numerical calculation was not accessible during compilation. Consequently, undocumented dimensions, payload limits, material selections, experimental results, and deadlines have not been fabricated.

The project owner has indicated that the system design is being pivoted. However, the exact final configuration of the new architecture is not established in the accessible records. The previous architecture should therefore be treated as accumulated research rather than a binding design specification.

---

# 1. Core Concept & Goal

## 1.1 Original Project Concept

HTM is an automated henna application machine intended to reproduce decorative henna patterns on a person's hand through controlled robotic movement and precise dispensing of henna paste.

The underlying concept combines elements of:

- 3D printers.
- Cartesian gantry machines.
- CNC plotting machines.
- Robotic manipulators.
- Syringe pumps.
- Automated viscous-fluid dispensing equipment.
- Computer vision and automated positioning systems.

Unlike conventional 3D printing, the machine does not primarily manufacture a three-dimensional object by depositing successive layers.

Instead, it must deposit controlled lines of a viscous material onto an irregular, potentially moving biological surface.

The original concept resembles a small, enclosed or semi-enclosed 3D printer with a designated area for the user to place their hand.

The machine would move a henna-dispensing nozzle along predetermined paths to reproduce a digital decorative design.

An alternative architecture uses an articulated robotic arm to move the dispensing nozzle instead of a Cartesian gantry.

## 1.2 Primary Project Objective

Develop a functional, affordable prototype capable of:

1. Receiving a digital henna pattern.
2. Translating the pattern into executable motion paths.
3. Positioning a dispensing nozzle accurately.
4. Extruding henna paste in a controlled manner.
5. Maintaining reasonably consistent line thickness.
6. Starting and stopping extrusion without excessive blobs, leakage, or stringing.
7. Compensating for variations in the height and geometry of a hand.
8. Completing decorative designs with minimal manual intervention.
9. Allowing the henna supply to be replaced or refilled conveniently.
10. Operating safely near a human hand.

The initial priority is proving that controlled automated henna deposition is mechanically feasible and repeatable.

Cosmetic appearance, advanced automation, and commercial polish are secondary to demonstrating the fundamental mechanism.

## 1.3 Long-Term Vision

The longer-term ambition is to develop HTM beyond a one-off experimental robot into a potentially reproducible and commercially viable machine.

The project owner has explicitly considered future mass production when comparing architectures.

Long-term considerations include:

- Affordable manufacturing.
- Modular assembly.
- Repeatable machine performance.
- Ease of maintenance.
- Replaceable dispensing components.
- Convenient henna replenishment.
- Reduced cleaning requirements.
- User-friendly operation.
- Consistent design quality.
- Compatibility with different hand sizes.
- Scalability beyond a single prototype.
- Reduced dependence on skilled manual henna application.

Potential future functionality, not yet established as a mandatory requirement, includes:

- A digital henna design library.
- Custom uploaded patterns.
- Automatic hand detection.
- Automatic pattern scaling.
- Hand-surface reconstruction.
- Real-time movement compensation.
- Automatic material calibration.
- Automated cartridge replacement.
- A polished consumer-facing interface.

## 1.4 Development Philosophy

The project owner has described their engineering experience as that of a slight beginner.

Architecture and component choices must therefore consider more than theoretical performance.

Previous evaluations explicitly considered:

- Overall price.
- Availability of components.
- Availability of online tutorials and documentation.
- Mechanical complexity.
- Electronics complexity.
- Software complexity.
- Suitability for a first prototype.
- Likelihood of mechanical or dispensing errors.
- Ease of troubleshooting.
- Future manufacturing potential.

An inexpensive, well-understood, testable system is preferable to a sophisticated mechanism that introduces multiple simultaneous unknowns.

The project owner already owns several potentially useful hardware components, including a robotic arm, microcontrollers, and small DC motors. Reusing these components could reduce prototyping costs.

## 1.5 Target Timeline

The recoverable project chronology is:

| Date | Research or Development Activity |
|---|---|
| October 21, 2026 | Early syringe and henna-dispensing component research. |
| October 24, 2026 | Selection of flexible tapered dispensing tips for initial testing. |
| October 24, 2026 | Investigation of refillable cartridges and remote henna reservoirs. |
| October 24, 2026 | Comparison of Cartesian gantry architecture against articulated robotic arms. |
| October 24, 2026 | Development of visual concepts for a 3D-printer-inspired HTM enclosure and swappable cartridge system. |
| October 25, 2026 | Investigation of Arduino Uno R3, ESP32 DevKit, and Raspberry Pi Zero electronics architecture. |
| October 25, 2026 | Investigation of FA-130-style miniature brushed DC motors for syringe pumping. |
| October 26, 2026 | Further comparison of the existing SO-ARM101 robotic arm against a dedicated gantry. |
| November 5, 2026 | Exploration of dedicated henna extrusion attachments for the SO-ARM101. |
| November 26, 2026 | Consolidation of research and transition toward a fresh workspace and revised system direction. |

A specific completion deadline, competition date, demonstration date, or commercial launch deadline is not recoverable from the available history.

Do not assume a fixed deadline until the project owner confirms it.

### Suggested Development Milestones

The following sequence is recommended as a continuation strategy, not a previously agreed calendar:

- Phase 1: Bench-test henna extrusion.
- Phase 2: Characterize nozzle and paste behavior.
- Phase 3: Develop a repeatable motorized dispensing mechanism.
- Phase 4: Integrate the dispenser with a motion platform.
- Phase 5: Demonstrate repeatable flat-surface patterns.
- Phase 6: Introduce surface-height compensation.
- Phase 7: Validate application on a rigid artificial hand.
- Phase 8: Introduce appropriate human-contact safety measures.
- Phase 9: Evaluate controlled application on a real hand.
- Phase 10: Optimize for reliability, cost, and manufacturability.

---

# 2. Hardware & Hard Constraints

## 2.1 Hardware Already Available

The following equipment has been explicitly identified by the project owner.

| Component | Model / Specification | Status |
|---|---|---|
| Robotic arm | SO-ARM101 / SOARM101 / SO-101 | Already owned |
| Microcontroller | Arduino Uno R3 | Already owned |
| Microcontroller | ESP32 DevKit | Already owned |
| Single-board computer | Raspberry Pi Zero | Already owned |
| Camera | Camera associated with the Raspberry Pi | Already owned |
| Small DC motors | FA-130-style miniature brushed DC motors | Already owned |
| DC motor voltage range | Approximately 1.5–6 V, as described by the owner | Established nominal description |
| Dispensing tips | Flexible tapered dispensing tips | Selected for initial testing |
| Syringes | Needleless disposable syringes investigated | Exact size and purchase status unconfirmed |
| Dedicated Cartesian gantry | 3D-printer-inspired motion system | Conceptual; ownership and build status unconfirmed |

The exact Raspberry Pi Zero variant, ESP32 DevKit variant, camera model, servo models, syringe capacity, and dispensing tip dimensions must be confirmed before detailed integration.

## 2.2 SO-ARM101 Robotic Arm

The project owner already possesses an SO-ARM101 robotic arm and has been investigating whether it can serve as the motion platform for HTM.

This is important because the existing robotic arm may eliminate the immediate need to purchase and assemble a complete Cartesian gantry.

### General Architecture

The SO-ARM101 is an articulated, servo-driven robotic manipulator associated with the open-source LeRobot ecosystem.

It is commonly constructed using 3D-printed structural components and serially controlled servomotors.

Its general configuration includes:

- Base rotation.
- Shoulder articulation.
- Elbow articulation.
- Wrist articulation.
- Wrist rotation.
- Gripper actuation.

The stock configuration is intended for manipulation tasks rather than precision viscous-fluid extrusion.

A dedicated dispensing end effector would therefore need to be developed.

### Potential Advantages for HTM

- Existing hardware reduces initial capital expenditure.
- No immediate requirement to construct an entire gantry.
- Provides multi-axis spatial movement.
- Can potentially adjust nozzle orientation.
- Can approach curved regions from different directions.
- May be useful for rapidly testing unconventional dispensing mechanisms.
- Open-source ecosystem provides a starting point for modification.
- Existing robot can be repurposed for other experiments.

### Mechanical Constraints

An articulated arm has several constraints relevant to precision henna application:

- End-effector payload.
- Wrist torque.
- Shoulder and elbow torque.
- Distance between the payload center of mass and each joint.
- Joint backlash.
- Servo positioning resolution.
- Joint compliance.
- Structural flex in printed components.
- Workspace limits.
- Singularities.
- Inverse-kinematics accuracy.
- Cable and tubing interference.
- Accuracy variation across different arm poses.
- Potential vibration during changes in direction.
- Repeatability under varying loads.

An arm may reach a particular point without being able to maintain the required nozzle orientation at that point.

### Payload Limitation

The exact verified payload limit of the owner's assembled SO-ARM101 is not available in the recovered history.

Do not assume that a generic advertised payload value applies to every arm configuration.

Payload depends on:

- Servo variant.
- Joint position.
- Arm extension.
- Structural material.
- Payload center of mass.
- Acceleration.
- Duty cycle.
- Applied dispensing forces.
- Continuous rather than momentary torque limits.

The complete dispensing assembly must be evaluated, not merely the empty syringe.

### Payload Mass Budget

Total tool mass includes:

m_total =
    m_syringe
  + m_henna
  + m_motor
  + m_gearbox
  + m_lead_screw
  + m_bearings
  + m_mount
  + m_nozzle
  + m_fasteners
  + m_wiring

For a remotely pumped system, the end-effector mass may instead consist primarily of:

m_tool =
    m_nozzle
  + m_nozzle_holder
  + m_tubing_supported
  + m_fittings
  + m_optional_valve
  + m_optional_sensor

Tubing can still exert substantial forces and moments even when its static mass is low.

### Payload Torque

The basic gravitational torque relationship is:

    Torque = Mass × Gravitational acceleration × Lever arm

Or:

    τ = m × g × r

Where:

- τ is torque in N·m.
- m is mass in kg.
- g is approximately 9.81 m/s².
- r is the perpendicular lever arm in meters.

Illustrative payload calculations:

| Payload | Lever Arm | Gravitational Torque |
|---|---:|---:|
| 100 g | 50 mm | 0.049 N·m |
| 200 g | 50 mm | 0.098 N·m |
| 300 g | 50 mm | 0.147 N·m |
| 200 g | 200 mm | 0.392 N·m |
| 300 g | 200 mm | 0.589 N·m |
| 500 g | 200 mm | 0.981 N·m |

These are illustrative static-load calculations, not experimentally established SO-ARM101 limits.

They exclude:

- The mass of the arm itself.
- Joint friction.
- Acceleration.
- Dynamic loads.
- Tubing drag.
- Structural compliance.
- Safety margins.

Keeping the dispensing assembly compact and its center of mass close to the wrist is particularly important.

## 2.3 End-Effector Mounting Requirements

A custom SO-ARM101 henna attachment should ideally:

- Attach securely to the wrist or existing tool interface.
- Maintain a predictable nozzle position relative to the wrist.
- Prevent unwanted syringe movement.
- Prevent nozzle rotation during extrusion.
- Support axial plunger forces.
- Keep mass close to the wrist.
- Minimize tool length.
- Allow easy removal for servicing.
- Provide cable strain relief.
- Provide tubing strain relief where applicable.
- Avoid obstructing joint movement.
- Avoid interfering with the arm's usable workspace.
- Support tool-center-point calibration.
- Prevent mechanical loosening during repeated movement.

Potential mounting methods include:

- Replacement gripper attachment.
- Bolt-on wrist adapter.
- Split-clamp syringe holder.
- Printed mounting plate.
- Quick-release tool interface.
- Lightweight nozzle-only holder.

The exact mounting-hole pattern, screw sizes, wrist geometry, available clearances, and maximum permissible attachment dimensions are not documented.

These must be measured directly from the physical robot or obtained from the matching CAD files.

## 2.4 Cartesian Gantry Architecture

The original dedicated HTM concept was inspired by a desktop 3D printer.

The envisioned machine includes:

- A rigid base.
- A hand-placement area.
- A moving dispensing head.
- X-axis motion.
- Y-axis motion.
- Z-axis motion or nozzle-height adjustment.
- Henna extrusion hardware.
- Electronics.
- Optional camera system.
- Optional housing or enclosure.

A Cartesian motion system could use:

- Aluminum extrusion framing.
- Linear rods.
- Linear rails.
- V-slot wheels.
- Timing belts.
- Pulleys.
- Lead screws.
- Stepper motors.
- Endstops.
- Motor drivers.
- Printed structural brackets.

No final gantry configuration, build volume, belt type, motor size, rail dimensions, or frame dimensions are established in the recovered history.

### Motion Platform Requirements

The motion platform must provide:

- Sufficient horizontal coverage for the intended henna design area.
- Adequate clearance for the hand.
- Controlled vertical nozzle positioning.
- Repeatable movement.
- Low unwanted vibration.
- Reasonably consistent nozzle velocity.
- Safe behavior during faults.
- An accessible hand-loading and removal area.

A Cartesian gantry is likely easier to calibrate for planar patterns because axis movement directly corresponds to Cartesian coordinates.

However, a standard three-axis gantry does not automatically control nozzle orientation relative to a curved surface.

## 2.5 Human Hand as a Printing Surface

The intended application surface introduces constraints absent from conventional desktop 3D printing.

A human hand:

- Is not perfectly flat.
- Has varying height.
- Has curved surfaces.
- Contains joints and protrusions.
- Can move involuntarily.
- Can change shape when fingers move.
- Is compressible.
- Is sensitive to contact forces.
- Must be removable from the machine quickly.

The nozzle must not behave as a rigid cutting or probing tool against the skin.

A design that works on paper or acrylic is not automatically suitable for human use.

### Safety Constraints

Before testing on a person, the system should incorporate appropriate measures for:

- Emergency stopping.
- Controlled motor power.
- Safe travel limits.
- Prevention of accidental nozzle collisions.
- Prevention of pinch injuries.
- Prevention of excessive dispensing pressure.
- Detection or accommodation of unexpected hand movement.
- Accessible hand removal.
- Non-sharp dispensing tips.
- Hygienic paste-contact components.
- Appropriate skin-safe henna formulations.

Early motion and extrusion experiments should use non-human surfaces.

## 2.6 Printing Materials and Fabrication

The project has considered custom 3D-printed attachments, holders, and mechanisms.

The project owner's final available printing material and printer capabilities are not established in the accessible records.

No specific material should be treated as mandatory without confirmation.

### Relevant Material Options

| Material | Potential Uses | Important Limitations |
|---|---|---|
| PLA | Rapid prototypes, mounting mockups, rigid brackets | Relatively brittle, heat-sensitive, can creep under sustained load |
| PETG | Functional brackets, syringe holders, structural mounts | Lower stiffness than some PLA formulations, possible creep |
| ABS | Structural and enclosure components | Printing difficulty, warping, ventilation requirements |
| ASA | Durable functional components | Printing difficulty, ventilation requirements |
| TPU | Flexible nozzle supports, compliant elements, strain relief | Insufficient rigidity for many load-bearing components |
| Nylon | Tough mechanical parts and wear-resistant components | Moisture sensitivity, printing difficulty |
| Fiber-reinforced polymers | Stiffer structural components where appropriate | Higher printing requirements and potentially abrasive filament |

These are engineering options, not confirmed project material selections.

### Fabrication Requirements

Mechanical designs should account for:

- Layer orientation.
- Anisotropic printed-part strength.
- Screw pullout resistance.
- Thread durability.
- Heat-set inserts where appropriate.
- Dimensional tolerances.
- Repeated assembly and disassembly.
- Creep under syringe-plunger load.
- Stress concentrations.
- Bearing alignment.
- Structural flex.
- Ease of printing replacement parts.

Henna-contact components should preferably be removable, cleanable, or disposable.

Ordinary FDM-printed internal fluid passages may be difficult to clean because of layer texture, inaccessible cavities, and possible leakage.

A printed structural holder is generally easier to manage hygienically than a printed paste-contact nozzle or internal fluid channel.

## 2.7 Cost as a Hard Decision Factor

Overall project price is explicitly important to the project owner.

Cost evaluation should distinguish between:

- Existing hardware already owned.
- Additional prototype purchases.
- Consumables.
- Replacement components.
- Manufacturing cost per unit.
- Assembly labor.
- Maintenance.
- Cleaning labor.
- Calibration effort.
- Future redesign costs.

The existing SO-ARM101 may be cheaper for immediate experimentation because it has already been purchased.

A purpose-built gantry could still be more attractive for a future product if it provides better repeatability, easier assembly, and lower production complexity.

No maximum numerical project budget is currently established.

---

# 3. Research & Technical Findings

## 3.1 The Core Engineering Problem: Henna Extrusion

The central technical challenge is not simply moving a nozzle.

The machine must reliably dispense a viscous, potentially particulate, non-Newtonian paste in synchronization with robotic movement.

A reliable extrusion system must control:

- Flow rate.
- Extrusion pressure.
- Start response.
- Stop response.
- Line thickness.
- Nozzle clearance.
- Paste consistency.
- Air content.
- Clogging.
- Material replenishment.
- Leakage.
- Cleaning.

A highly accurate motion platform cannot compensate for an unreliable dispensing system.

Extrusion should therefore be characterized independently before being integrated into either the robotic arm or the gantry.

## 3.2 Henna Paste Material Behavior

Henna paste is not equivalent to water or a standard low-viscosity liquid.

Its behavior depends on:

- Powder particle size.
- Mixing ratio.
- Water content.
- Sugar content.
- Oil content, where applicable.
- Temperature.
- Age.
- Storage conditions.
- Mixing procedure.
- Filtering.
- Moisture loss.
- Air entrapment.

Depending on formulation, henna paste may exhibit:

- Shear-thinning behavior.
- Yield stress.
- Time-dependent viscosity.
- Viscoelastic behavior.
- Particle-related clogging.
- Adhesion to the nozzle.
- Drying near the tip.

These characteristics are engineering considerations; no measured rheological parameters for the actual project paste are documented.

### Shear Thinning

A shear-thinning material decreases in apparent viscosity as its shear rate increases.

Consequently, extrusion resistance may not increase linearly with flow rate.

### Yield Stress

Some pastes require a minimum applied stress before they begin flowing.

This can produce:

- A delay before extrusion starts.
- Sudden initial discharge.
- Inconsistent restart behavior.
- Pressure buildup behind the nozzle.

### Particulate Effects

Henna contains solid material that can obstruct a narrow dispensing tip.

Even if the bulk paste flows adequately, individual particles or agglomerates can cause clogging.

Relevant controls include:

- Fine powder selection.
- Thorough mixing.
- Filtering or straining.
- Avoiding dried material near the tip.
- Selecting an appropriate nozzle diameter.

## 3.3 Dispensing Tip Research

Flexible tapered dispensing tips were investigated and selected for initial nozzle-system testing.

### Selected Product Reference

https://www.amazon.com/dp/B0CCKXM1BV

The project owner explicitly indicated that this product would be used for the initial testing stage.

The exact current product specifications, gauge sizes, material, and internal dimensions are not independently verified in this brief.

### Earlier Syringe Reference

A needleless disposable syringe product was also investigated:

https://www.amazon.com/dp/B0CSZ7WHKJ

The final syringe capacity and compatibility with the selected tips remain unconfirmed.

### Why Flexible Tapered Tips Are Relevant

Potential benefits include:

- Reduced risk compared with sharp metal needles.
- Lower contact stiffness.
- Ability to produce relatively narrow lines.
- Low replacement cost.
- Convenient attachment to compatible syringes.
- Availability of different opening sizes.
- Potential suitability for dispensing viscous materials.

Potential disadvantages include:

- Tip deformation.
- Variation in nozzle geometry.
- Changes in line placement if the nozzle bends.
- Drying and clogging.
- Reduced positional precision if the tip is excessively flexible.

A flexible tip reduces some collision risks but does not make the machine inherently safe for human contact.

### Illustrative Nozzle Diameter Reference

Common needle-gauge internal diameters are approximately:

| Gauge | Illustrative Internal Diameter |
|---|---:|
| 18G | 0.84 mm |
| 20G | 0.60 mm |
| 21G | 0.51 mm |
| 22G | 0.41 mm |
| 23G | 0.34 mm |
| 25G | 0.26 mm |
| 27G | 0.21 mm |

These values are generic reference approximations for conventional needle geometry.

Flexible tapered dispensing tips may have substantially different internal diameters, taper profiles, and gauge conventions.

The actual selected tips must be measured or verified against manufacturer specifications.

No final HTM nozzle diameter has been established.

## 3.4 Fluid-Dynamics Considerations

### Pressure Drop Through a Narrow Tube

For an ideal Newtonian fluid in steady laminar flow through a cylindrical tube, the Hagen–Poiseuille relationship is:

    Q = (π × ΔP × r^4) / (8 × μ × L)

Rearranged:

    ΔP = (8 × μ × L × Q) / (π × r^4)

Where:

- Q = volumetric flow rate.
- ΔP = pressure difference.
- r = internal tube radius.
- μ = dynamic viscosity.
- L = tube length.

Henna is not necessarily Newtonian, so this equation cannot be used as an accurate predictive model without experimentally validated assumptions.

However, it is useful for understanding the sensitivity of pressure loss to nozzle and tubing geometry.

### Diameter Sensitivity

For the idealized relationship, keeping viscosity, length, and flow rate constant:

    Pressure drop ∝ 1 / diameter^4

| Internal Diameter | Relative Pressure Requirement |
|---|---:|
| 1.00 mm | 1× |
| 0.80 mm | 2.44× |
| 0.60 mm | 7.72× |
| 0.50 mm | 16× |
| 0.40 mm | 39.1× |
| 0.30 mm | 123.5× |
| 0.25 mm | 256× |

The practical implication is that reducing nozzle diameter even modestly can substantially increase extrusion resistance.

Actual henna behavior may differ because of shear thinning, yield stress, particle size, taper geometry, and entrance losses.

### Nozzle Length

For the same internal diameter and idealized flow conditions:

    Pressure drop ∝ tube length

A long, narrow nozzle is therefore more restrictive than a short nozzle of equivalent internal diameter.

Tapered tips may be advantageous because only a relatively short section has the minimum internal diameter.

### Remote Tubing Trade-Off

Larger-diameter supply tubing can reduce flow resistance.

However, increasing tubing diameter also increases:

- Internal volume.
- Material required for priming.
- Paste waste during cleaning.
- Potential trapped air.
- The amount of material left inside the system.

Tubing selection requires balancing flow resistance against dead volume and compliance.

## 3.5 Extrusion and Motion Synchronization

To produce consistent henna lines, material flow must approximately match nozzle travel speed.

The basic relationship is:

    Q = A_line × v

Where:

- Q = volumetric extrusion rate.
- A_line = deposited line cross-sectional area.
- v = nozzle travel speed.

For a simplified circular deposited line:

    A_line = π × d_line^2 / 4

Illustrative flow requirements:

| Line Diameter | Travel Speed | Approximate Flow |
|---|---:|---:|
| 0.3 mm | 5 mm/s | 0.021 mL/min |
| 0.3 mm | 10 mm/s | 0.042 mL/min |
| 0.3 mm | 20 mm/s | 0.085 mL/min |
| 0.5 mm | 5 mm/s | 0.059 mL/min |
| 0.5 mm | 10 mm/s | 0.118 mL/min |
| 0.5 mm | 20 mm/s | 0.236 mL/min |
| 1.0 mm | 10 mm/s | 0.471 mL/min |

These are illustrative calculations, not measured HTM operating parameters.

Real deposited henna lines may flatten, spread, stretch, or vary in height.

A circular cross section should not be assumed to represent actual line geometry.

### Motion-Speed Effects

If the nozzle slows down without reducing extrusion:

- The line becomes thicker.
- Excess material accumulates.
- Corners may develop blobs.

If the nozzle accelerates without increasing extrusion:

- Lines become thinner.
- Gaps may occur.
- The deposited material may stretch or break.

A final control system should synchronize extrusion with instantaneous motion speed rather than merely switching a motor on whenever movement begins.

## 3.6 Syringe-Based Positive Displacement

A syringe-based extrusion mechanism was one of the primary dispensing architectures investigated.

A motorized mechanism advances a syringe plunger to displace henna paste through a nozzle.

### Advantages

- Mechanically understandable.
- Relatively inexpensive.
- Suitable for beginner prototyping.
- Low fluid-path complexity.
- Direct volumetric displacement.
- Readily available consumables.
- Potentially disposable paste-contact components.
- Straightforward bench testing.
- Minimal need for remote tubing.

### Limitations

- Limited syringe capacity.
- Requires plunger actuation.
- Potentially high extrusion force.
- Syringe-plunger friction.
- Stick-slip behavior.
- Pressure buildup.
- Residual extrusion after stopping.
- Air bubbles.
- Refilling and replacement interruptions.
- Potentially significant moving mass when mounted on a robot.

### Plunger Displacement Relationship

    V = A_syringe × x

    A_syringe = π × D_syringe^2 / 4

Where:

- V = displaced paste volume.
- A_syringe = internal barrel cross-sectional area.
- x = plunger displacement.
- D_syringe = internal barrel diameter.

### Illustrative Syringe Geometry

| Internal Barrel Diameter | Cross-Sectional Area | Volume per 1 mm Travel |
|---|---:|---:|
| 5 mm | 19.6 mm² | 0.0196 mL |
| 10 mm | 78.5 mm² | 0.0785 mL |
| 15 mm | 176.7 mm² | 0.1767 mL |
| 20 mm | 314.2 mm² | 0.3142 mL |

These are hypothetical internal diameters, not measurements of the selected syringe.

### Plunger Force and Pressure

    F = P × A_syringe

Where:

- F = plunger force.
- P = pressure applied to the paste.
- A_syringe = internal barrel area.

Illustrative force requirements:

| Barrel Diameter | Force at 100 kPa | Force at 300 kPa |
|---|---:|---:|
| 5 mm | 1.96 N | 5.89 N |
| 10 mm | 7.85 N | 23.56 N |
| 15 mm | 17.67 N | 53.01 N |
| 20 mm | 31.42 N | 94.25 N |

Actual required actuator force will also include syringe-plunger friction and mechanical losses.

The pressures above are illustrative engineering inputs, not established safe operating pressures.

Disposable syringes, tubing, and connectors must not be operated beyond their verified pressure limits.

### Important Syringe Sizing Trade-Off

A larger syringe provides:

- Greater material capacity.
- More time between replacements.
- Greater material displacement per millimeter of plunger travel.

However, a larger syringe also requires:

- More actuator force for the same fluid pressure.
- Finer plunger-position control for the same volume resolution.
- Potentially greater structural strength.
- More mounting space.
- Greater payload.

A smaller syringe can therefore be advantageous for fine extrusion despite requiring more frequent replacement.

## 3.7 Swappable Cartridge System

The project owner previously referred to this as the "swappable cartilage system."

The correct engineering term is a swappable cartridge system.

The architecture consists of a prefilled syringe or syringe-like cartridge that can be removed from the extrusion mechanism and replaced with another cartridge.

### Intended Advantages

- Simplified refilling.
- Minimal machine downtime.
- Easy preparation of multiple paste cartridges.
- Reduced need to clean a permanent reservoir.
- Replaceable paste-contact components.
- Potential for rapid maintenance.
- Suitable for modular product design.

### Proposed Functional Components

- Removable syringe.
- Syringe barrel holder.
- Plunger coupling.
- Motorized actuator.
- Lead screw or alternative linear drive.
- Nozzle connection.
- Retaining mechanism.
- Cartridge release mechanism.
- Optional priming station.

### Mechanical Design Requirements

The cartridge holder should:

- Prevent axial barrel movement.
- Prevent unintended cartridge rotation.
- Align the plunger with its actuator.
- Avoid applying lateral force to the syringe.
- Support the plunger reaction load.
- Permit removal without dismantling the complete mechanism.
- Provide repeatable nozzle positioning after replacement.
- Allow easy access for priming and cleaning.

A cartridge replacement should not require extensive tool-center-point recalibration.

### Primary Concern Raised by the Project Owner

The project owner explicitly identified air bubbles as a potential reliability problem in a swappable syringe system.

This concern was one of the motivations for investigating more sophisticated fluid-supply architectures.

Air bubbles can cause:

- Delayed extrusion.
- Inconsistent flow.
- Missing sections of a pattern.
- Sudden changes in flow.
- Pressure buildup.
- Residual extrusion.
- Poor repeatability between cartridges.

The cartridge concept was investigated extensively but is not documented as having been definitively rejected.

## 3.8 Air Bubbles and Fluid-System Compliance

Air is significantly more compressible than henna paste.

When a syringe plunger moves, part of its displacement may initially compress trapped air rather than extrude material.

The approximate ideal-gas relationship for slow isothermal compression is:

    P1 × V1 = P2 × V2

Example:

- Initial trapped air volume: 0.1 mL.
- Initial absolute pressure: approximately 101 kPa.
- Applied gauge pressure: 100 kPa.
- Final absolute pressure: approximately 201 kPa.

Then:

    V2 = (101 × 0.1) / 201

    V2 ≈ 0.050 mL

Approximately 0.050 mL of plunger displacement could be consumed in compressing this bubble.

At an illustrative flow rate of 0.1 mL/min, that displacement is equivalent to approximately 30 seconds of nominal material output.

This is an idealized example, not a measured startup delay for HTM.

Actual behavior depends on bubble location, pressure evolution, paste properties, leakage, and mechanical compliance.

### Consequences During Extrusion

When pressure builds:

- Air compresses.
- Tubing may expand.
- The syringe may deform.
- Structural components may flex.
- Material may begin flowing later than commanded.

When the motor stops:

- Stored elastic energy can continue pushing material outward.
- The nozzle may ooze.
- Retraction may be needed.

### Potential Mitigations

- Fill syringes carefully.
- Avoid whipping air into paste.
- Use a repeatable preparation procedure.
- Allow suitable settling time where practical.
- Fill from the bottom or rear when the geometry permits.
- Prime the nozzle before application.
- Keep fluid connections leak-free.
- Minimize unnecessary fluid volume.
- Use low-compliance tubing where appropriate.
- Characterize pressure response.
- Introduce controlled actuator retraction.
- Consider a dedicated shutoff mechanism.

Changing from a cartridge to a reservoir does not automatically eliminate air bubbles.

A remote system can introduce additional air during filling, tubing replacement, connection changes, or priming.

## 3.9 Remote Henna Reservoir

The project owner proposed a more sophisticated architecture inspired by:

- 3D-printer material feeding.
- Medical fluid delivery systems.
- Remote viscous-material dispensing equipment.

The proposed arrangement places the bulk henna supply away from the nozzle, potentially at the back of the machine.

A tube transports henna from the reservoir to the moving dispensing head.

### Intended Architecture

    Henna Reservoir
          |
          v
    Pump / Pressure Mechanism
          |
          v
    Supply Tubing
          |
          v
    Moving Nozzle
          |
          v
    Application Surface

### Potential Advantages

- Reduced moving mass.
- Larger stationary henna capacity.
- Easier reservoir access.
- Less frequent replenishment.
- Greater packaging flexibility.
- Better suitability for a lightweight robotic-arm attachment.
- Possibility of separating motion and extrusion hardware.
- Potentially easier mounting than a complete syringe pump on the wrist.

### Potential Disadvantages

- Pressure losses through tubing.
- Increased fluid-path complexity.
- More potential leakage points.
- Increased priming volume.
- Air entrapment.
- Greater cleaning burden.
- Residual paste in tubing.
- Delayed extrusion response.
- Tubing drag on the moving tool.
- Tubing compliance.
- Potential difficulty achieving precise starts and stops.
- Higher development complexity.

### Tubing Dead Volume

For a cylindrical tube:

    V_tube = π × D_tube^2 × L / 4

Illustrative internal volumes:

| Internal Diameter | Tube Length | Internal Volume |
|---|---:|---:|
| 1 mm | 300 mm | 0.236 mL |
| 2 mm | 300 mm | 0.942 mL |
| 3 mm | 300 mm | 2.121 mL |
| 1 mm | 500 mm | 0.393 mL |
| 2 mm | 500 mm | 1.571 mL |
| 3 mm | 500 mm | 3.534 mL |
| 4 mm | 500 mm | 6.283 mL |

These calculations illustrate a significant design trade-off.

A wider tube reduces idealized flow resistance but can hold several milliliters of paste that must be primed, cleaned, or discarded.

At a nominal flow rate of 0.1 mL/min, completely filling an empty 500 mm tube with 2 mm internal diameter would require approximately 15.7 minutes at that same flow rate.

A practical priming operation could use a higher flow rate if the hardware and pressure limits permit.

### Remote Extrusion Response

A completely filled, rigid, incompressible fluid system does not necessarily experience a dispensing-response delay equal to the time required for an individual parcel of paste to travel through the entire tube.

Pressure changes can propagate through the filled system much faster.

However, practical systems exhibit:

- Compressibility.
- Tube expansion.
- Trapped air.
- Yield-stress behavior.
- Mechanical compliance.
- Pump backlash.

These factors can introduce substantial start-and-stop delays.

The relevant parameter for printing is command-to-nozzle-flow response, not simply material transit time.

## 3.10 Pumping Mechanisms

The following mechanisms are relevant to the dispensing architectures under consideration.

Not all were explicitly selected or exhaustively researched in the recoverable conversation history. They are included to preserve a technically useful comparison framework.

| Mechanism | Relative Cost | Prototype Complexity | Key Advantage | Main Limitation |
|---|---|---|---|---|
| Direct motorized syringe | Low–Medium | Low–Medium | Straightforward positive displacement | Limited capacity and possible moving mass |
| Stationary syringe with remote tube | Low–Medium | Medium | Lightweight moving nozzle | Tubing response and cleaning |
| Stepper-driven lead-screw syringe | Low–Medium | Medium | Controlled plunger displacement | Mechanical assembly and possible missed steps |
| Geared DC motor syringe | Low | Medium | Can use existing motors | Requires speed or position feedback for repeatability |
| Rack-and-pinion plunger | Low–Medium | Medium | Simple linear movement | Backlash and force requirements |
| Pneumatic reservoir | Medium–High | Medium–High | Stationary pressure source | Pressure regulation and indirect flow control |
| Peristaltic pump | Medium | Medium | Paste isolated inside tubing | Pulsation and viscous-paste limitations |
| Auger dispenser | Medium–High | High | Potentially precise viscous-material metering | Manufacturing and cleaning complexity |
| Progressive cavity pump | High | High | Smooth viscous-material dispensing | Cost and mechanical complexity |
| Motorized henna-cone compression | Low–Medium | Medium | Uses conventional henna packaging | Irregular deformation and flow calibration |

### Direct Syringe Pump

A direct syringe pump remains a strong experimental reference because the fluid path is short and mechanically understandable.

It can be used as a benchmark even if the final HTM architecture employs a remote reservoir.

### Remote Syringe Pump

A stationary syringe actuator connected to a moving nozzle could bridge the gap between a simple cartridge system and a sophisticated bulk reservoir.

It would allow independent investigation of tubing behavior without immediately requiring a custom reservoir-pressure system.

### Pneumatic Pressure System

A regulated pressure source could force henna out of a reservoir.

Potential issues include:

- Pressure-to-flow relationship varies with paste consistency.
- Compressible gas stores energy.
- Flow may continue after pressure commands change.
- Pressure vessels and fittings must be appropriately rated.
- A nozzle-side valve may be required for precise cutoff.

An improvised unverified pressure vessel should not be used.

### Peristaltic Pump

A peristaltic pump compresses tubing sequentially to transport material.

Potential advantages:

- Paste remains isolated inside the tubing.
- Replaceable fluid path.
- No direct paste contact with rotating pump components.

Potential limitations:

- Pulsating flow.
- Tube wear.
- Reduced performance with very viscous paste.
- Pressure limitations.
- Flow variability caused by tubing deformation.
- Difficulty producing very small continuous flow rates.

### Auger or Screw Dispenser

A rotating auger can meter viscous material through a dispensing chamber.

Potential advantages:

- Potentially compact nozzle-side metering.
- Continuous material feed.
- Suitability for some high-viscosity materials.

Potential limitations:

- Custom machining or precise printing.
- Sealing requirements.
- Material buildup.
- Difficult cleaning.
- Wear.
- Potential dead zones.
- Uncertain compatibility with particulate henna paste.

## 3.11 FA-130-Style Brushed DC Motor Research

The project owner already owns miniature FA-130-style brushed DC motors described as operating approximately between 1.5 V and 6 V.

The feasibility of using these motors to actuate a syringe pump was explicitly investigated.

### Characteristics Relevant to HTM

Typical miniature brushed DC motors of this general class are:

- Small.
- Lightweight.
- Inexpensive.
- Relatively high-speed.
- Low-torque without reduction.
- Not inherently position-controlled.
- Subject to load-dependent speed variation.

The exact motor manufacturer, winding, model number, rated current, stall current, no-load speed, and torque are unconfirmed.

Do not assign a precise motor datasheet based only on the FA-130 form factor.

### Direct Drive Problem

A bare high-speed DC motor is generally poorly matched to a slow, forceful syringe plunger.

The syringe actuator requires:

- Low linear speed.
- Controlled displacement.
- Sufficient axial force.
- Repeatable startup.
- Repeatable stopping.
- Ability to maintain position.
- Resistance to changing extrusion loads.

A reduction mechanism would likely be required.

### Potential Mechanical Transmission

    FA-130 DC Motor
          |
          v
    Reduction Gearbox
          |
          v
    Coupler
          |
          v
    Lead Screw
          |
          v
    Traveling Nut / Plunger Carriage
          |
          v
    Syringe Plunger

### Gear Reduction

Idealized output relationships:

    Output speed = Motor speed / Gear ratio

    Output torque ≈ Motor torque × Gear ratio × Efficiency

Illustrative example:

- Motor speed: 10,000 RPM.
- Reduction ratio: 100:1.
- Ideal output speed: 100 RPM.
- Lead-screw lead: 1 mm/revolution.
- Resulting linear speed: 100 mm/min.

Even after a substantial reduction, the linear speed may still exceed the desired extrusion rate.

For a hypothetical syringe with a 10 mm internal barrel diameter and a target flow of 0.1 mL/min:

    Barrel area = 78.5 mm²

    Target flow = 100 mm³/min

    Plunger speed = 100 / 78.5

    Plunger speed ≈ 1.27 mm/min

With a 1 mm-lead screw:

    Required screw speed ≈ 1.27 RPM

The motor and reduction system must therefore be capable of very slow, stable output.

These values are illustrative and are not the measured specifications of the owner's motors.

### Electrical Control Requirements

A brushed DC motor would generally require:

- Appropriate external motor power supply.
- Motor driver.
- PWM speed control.
- Direction control if retraction is needed.
- Current handling appropriate to stall conditions.
- Electrical-noise suppression.
- Position or speed feedback for precise dispensing.
- Mechanical travel limits.

Potential feedback mechanisms include:

- Rotary encoder.
- Linear encoder.
- Hall-effect sensor.
- Optical encoder.
- Plunger-position sensor.

A microcontroller should not power the DC motor directly through its GPIO pins.

### Potential Benefits of Existing DC Motors

- Already owned.
- Low additional purchase cost.
- Compact.
- Useful for exploratory bench testing.
- Potentially suitable with an appropriate gearbox and feedback.

### Potential Limitations

- Additional gearbox development.
- Difficult low-speed control.
- Motor speed changes under varying load.
- Lack of inherent position feedback.
- Potential overheating or stalling.
- Difficult volumetric calibration in open-loop operation.

The motors are not categorically unsuitable, but a complete precision dispensing system is more complex than simply attaching one directly to a screw.

## 3.12 Lead-Screw Syringe Actuation

A lead screw converts rotational motion into linear displacement.

This is a common mechanical approach for motorized syringe pumps.

### Advantages

- Controlled axial motion.
- Mechanical advantage.
- Relatively straightforward geometry.
- Potentially compact packaging.
- Compatibility with stepper motors or geared DC motors.
- Predictable displacement per revolution.

### Important Terminology

- Pitch: distance between adjacent threads.
- Lead: linear advancement per full screw revolution.
- Multi-start screws can have a lead greater than their pitch.

For extrusion calculations, use screw lead rather than pitch unless they are known to be equal.

### Torque Relationship

A simplified lead-screw torque estimate is:

    T ≈ (F × l) / (2π × η)

Where:

- T = required screw torque.
- F = axial force.
- l = screw lead.
- η = mechanical efficiency.

Illustrative calculations:

Assume:

- Axial force: 50 N.
- Screw efficiency: 30%.

| Screw Lead | Approximate Torque |
|---|---:|
| 1 mm/revolution | 0.0265 N·m |
| 2 mm/revolution | 0.0531 N·m |
| 4 mm/revolution | 0.1061 N·m |
| 8 mm/revolution | 0.2122 N·m |

These are idealized operating estimates.

Additional torque may be required for:

- Startup friction.
- Bearings.
- Misalignment.
- Nut friction.
- Syringe stick-slip.
- Acceleration.
- Manufacturing tolerances.

A smaller lead increases mechanical advantage and displacement resolution but reduces linear travel speed for a given motor RPM.

### Mechanical Requirements

A practical mechanism may require:

- Lead screw.
- Traveling nut.
- Plunger carriage.
- Anti-rotation constraint.
- Linear guide.
- Motor mount.
- Shaft coupler.
- Axial thrust support.
- Syringe barrel retainer.
- Travel limit or homing sensor.
- Plunger release mechanism.

The motor shaft should not automatically be assumed capable of supporting all axial thrust from the syringe.

Appropriate thrust support may be needed.

### Backlash

Backlash between screw and nut can produce a delay when reversing direction.

This is relevant because a small reverse movement may be required to relieve nozzle pressure and stop extrusion.

If backlash is larger than the commanded retraction, the actuator can reverse without moving the syringe plunger.

## 3.13 Stepper Motor Alternative

A stepper motor can provide controlled incremental rotation without requiring continuous closed-loop position measurement in every implementation.

This makes it attractive for syringe-pump development.

### Benefits

- Predictable commanded displacement.
- Straightforward integration with common microcontrollers.
- Broad availability of motor drivers.
- Compatibility with lead-screw mechanisms.
- Useful for low-speed extrusion.
- Potentially simpler volumetric calibration than a bare DC motor.

### Limitations

- Potentially higher mass.
- Can consume significant power.
- Can heat during operation.
- May miss steps if overloaded.
- Requires appropriate driver.
- Microstepping does not guarantee equivalent absolute positioning accuracy.
- Motor torque decreases under some speed conditions.

### Illustrative Extrusion Resolution

Assume:

- 200 full steps per revolution.
- 16× microstepping.
- Lead screw with 1 mm lead.

Then:

    Commanded microsteps per revolution = 3,200

    Commanded linear increment = 1 / 3,200 mm

    Commanded linear increment = 0.0003125 mm

For a 10 mm internal syringe diameter:

    Barrel area ≈ 78.5 mm²

    Nominal volume per commanded microstep:

    V = 78.5 × 0.0003125

    V ≈ 0.0245 mm³

    V ≈ 0.0245 µL

This is theoretical command resolution.

Actual material extrusion accuracy will be substantially affected by:

- Motor microstep accuracy.
- Backlash.
- Structural compliance.
- Syringe friction.
- Paste compressibility.
- Trapped air.
- Nozzle flow behavior.

Extremely fine motor-command resolution does not guarantee extremely fine deposited-volume resolution.

## 3.14 Electronics Architecture Research

Three controller platforms were explicitly considered:

1. Arduino Uno R3.
2. ESP32 DevKit.
3. Raspberry Pi Zero with camera.

The project owner requested a recommended electronics architecture using the hardware already available.

### Arduino Uno R3

Typical board characteristics:

- ATmega328P microcontroller.
- 16 MHz clock.
- 5 V logic.
- 32 KB flash memory.
- 2 KB SRAM.
- 1 KB EEPROM.
- 14 digital I/O pins.
- 6 analog inputs.
- 6 commonly available PWM-capable digital outputs.

Potential uses:

- Basic syringe-pump control.
- Stepper motor control.
- DC motor PWM control.
- Endstop monitoring.
- Simple sensor reading.
- Bench-test automation.
- Serial communication.

Limitations:

- Limited memory.
- Limited processing power.
- Not suitable for substantial onboard computer vision.
- Restricted capacity for complex trajectory planning.
- No native Wi-Fi on the standard Uno R3.

The Uno R3 is not inherently unsuitable for HTM.

It could serve as a low-level motor controller or dedicated extrusion controller.

### ESP32 DevKit

The exact ESP32 module is not established.

For common original ESP32 DevKit configurations:

- 3.3 V GPIO logic.
- Processor frequency up to approximately 240 MHz, depending on variant.
- Wi-Fi.
- Bluetooth capabilities, depending on variant.
- Multiple PWM-capable outputs.
- Hardware timers.
- UART, SPI, and I²C interfaces.
- Greater computational resources than the Uno R3.

Potential uses:

- Low-level motor control.
- Extrusion synchronization.
- Encoder reading.
- Sensor integration.
- Limit-switch monitoring.
- Wireless communication.
- Machine-state management.
- Real-time control loops.

Limitations:

- Variant-dependent pin availability.
- 3.3 V logic compatibility requirements.
- Requires suitable motor drivers.
- Some GPIOs have startup or boot restrictions.
- Wireless tasks should not interfere with time-critical motion control.
- Not an ideal substitute for a larger computer when sophisticated vision processing is required.

The ESP32 is a plausible primary embedded controller.

### Raspberry Pi Zero

The project owner owns a Raspberry Pi Zero and a camera.

The exact Pi Zero variant is unknown.

Potential uses:

- Camera capture.
- Basic image processing.
- User interface.
- Pattern handling.
- SVG or image-path processing.
- High-level motion planning.
- Communication with embedded controllers.
- Data logging.
- Calibration support.

Limitations:

- Original Pi Zero models have modest processing resources.
- Linux is not inherently a deterministic hard-real-time motor controller.
- Advanced computer vision or neural-network processing may exceed practical performance.
- Camera compatibility depends on the hardware variant.
- Direct motor power is not supported.

### Recommended Functional Separation

A technically reasonable architecture is:

    High-Level Layer:
    Raspberry Pi Zero or external computer
        - Pattern processing
        - Camera processing
        - Calibration
        - Path planning
        - User interface

                  |
            Serial / USB
                  |

    Low-Level Layer:
    ESP32 or Arduino Uno R3
        - Extrusion control
        - Timing-sensitive motor commands
        - Endstops
        - Encoders
        - Sensor monitoring
        - Machine-state handling

                  |

    Motor Driver Layer
        - Stepper drivers
        - DC motor H-bridge drivers
        - Compatible servo communication interface

                  |

    Physical Hardware
        - Motion platform
        - Syringe pump
        - Nozzle
        - Safety sensors

This is a recommended architecture, not a confirmed completed wiring implementation.

The SO-ARM101 may already use its own servo communication interface and control software. Integration should preserve compatibility with that hardware rather than assuming the ESP32 or Uno can directly replace its servo-control interface.

### Electrical Wiring Principles

- Provide appropriately rated motor power supplies.
- Use external motor drivers.
- Account for motor startup and stall current.
- Use common signal grounds where required.
- Verify 3.3 V and 5 V logic compatibility.
- Avoid applying 5 V directly to ESP32 pins.
- Account for electrical noise from brushed DC motors.
- Use decoupling near motor drivers.
- Provide wire strain relief.
- Implement physical protection against short circuits.
- Provide a means to remove actuator power during emergencies.
- Avoid routing motor power through microcontroller GPIO pins.

### Potential Driver Options

Depending on the chosen actuator:

- DRV8833-type driver for suitable small brushed DC motors.
- TB6612FNG-type driver for suitable small brushed DC motors.
- A4988-type stepper driver.
- DRV8825-type stepper driver.
- TMC-series stepper driver.
- Compatible serial-bus servo interface for the SO-ARM101.

These are candidate component families rather than a finalized bill of materials.

Driver selection must be based on measured or verified motor current, supply voltage, and control requirements.

## 3.15 Computer Vision and Hand Tracking

The available Raspberry Pi camera creates an opportunity to introduce computer vision.

Potential functions include:

- Detecting whether a hand is present.
- Locating the hand within the machine.
- Detecting approximate hand orientation.
- Identifying hand landmarks.
- Aligning a pattern to the hand.
- Checking pattern coverage.
- Detecting unexpected movement.
- Supporting calibration between camera and robot coordinates.

### Important Limitation of a Single Camera

A conventional single RGB camera provides a two-dimensional image.

It does not directly provide a complete metric three-dimensional map of the hand surface.

A single camera may be sufficient for:

- Approximate X-Y placement.
- Planar calibration.
- Hand segmentation.
- Detecting movement.

It may not be sufficient by itself for reliable:

- Z-axis compensation.
- Millimeter-scale surface reconstruction.
- Nozzle-to-skin clearance monitoring.
- Collision avoidance.

Potential solutions include:

- Multiple camera views.
- Stereo vision.
- Structured light.
- Depth sensing.
- Laser or optical distance sensing where safely appropriate.
- Mechanical compliance.
- Known artificial-hand geometry.
- Surface probing on non-human test objects.
- A simplified initial application area.

No final depth-sensing or surface-tracking method has been selected.

## 3.16 Pattern Processing and Motion Planning

The machine will eventually require a means of converting digital henna artwork into robot motion.

A plausible processing pipeline is:

    Digital Pattern
          |
          v
    Vectorization / SVG Processing
          |
          v
    Path Extraction
          |
          v
    Pattern Scaling and Placement
          |
          v
    Surface Mapping
          |
          v
    Motion Trajectory Generation
          |
          v
    Extrusion Synchronization
          |
          v
    Machine Execution

### Path-Planning Considerations

- Continuous versus disconnected strokes.
- Travel movements without extrusion.
- Nozzle lifting between disconnected elements.
- Smooth acceleration.
- Corner behavior.
- Extrusion priming.
- End-of-line pressure relief.
- Avoiding contact with deposited henna.
- Pattern scaling.
- Surface distortion.
- Avoiding already printed regions.

For an articulated robot, the pipeline may also require:

- Inverse kinematics.
- Joint-limit checks.
- Collision checks.
- Tool orientation planning.
- Singularity avoidance.
- Joint-velocity limits.

For a Cartesian gantry, the relationship between digital X-Y coordinates and machine X-Y coordinates is generally more direct.

### Surface Mapping

A flat pattern can conceptually be represented by:

    z = constant

A pattern applied to a curved hand may instead require:

    z = f(x, y)

Where the nozzle follows a measured or estimated hand-surface height plus an appropriate clearance.

A more advanced system may also adjust nozzle orientation based on the local surface normal.

No specific pattern format, trajectory-planning software, or control protocol has been finalized.

## 3.17 Extrusion Start and Stop Control

Precise extrusion cutoff is one of the most important unresolved engineering issues.

Simply stopping a motor does not necessarily stop material flow immediately.

Stored pressure may remain in:

- Syringe.
- Paste.
- Tubing.
- Trapped air.
- Elastic structural components.

### Potential Control Methods

1. Motor reversal / plunger retraction.
2. Pressure reduction.
3. Nozzle-side mechanical valve.
4. Pinch valve on compatible tubing.
5. Shortening the compliant fluid path.
6. Priming and pressure-advance algorithms.
7. Adjusting motion timing around extrusion events.

### Retraction

A syringe pump can potentially reverse slightly at the end of a stroke.

This may reduce pressure and prevent oozing.

However, excessive retraction can:

- Draw air into the nozzle.
- Delay the next start.
- Produce discontinuities.
- Increase sensitivity to backlash.
- Cause inconsistent priming.

Retraction distance must be determined experimentally.

Standard 3D-printer retraction settings should not be directly copied into HTM without validation.

## 3.18 Recommended Initial Test Methodology

The project's early work focused on selecting components for "Testing 1" of the nozzle system.

A complete test procedure and experimental results are not recoverable.

The following provides a technically appropriate continuation.

### Phase A: Manual Extrusion Tests

Equipment:

- Selected flexible tapered dispensing tips.
- Compatible needleless syringes.
- Consistent henna paste.
- Flat test surface.
- Ruler or measurement grid.
- Camera.
- Stopwatch.
- Scale if available.
- Force-measurement device if available.
- Cleaning supplies.
- Suitable personal protective and hygiene supplies.

Test:

- Ease of filling.
- Presence of air.
- Manual plunger force.
- Minimum usable tip diameter.
- Clogging.
- Line continuity.
- Line thickness.
- Paste spreading.
- Startup behavior.
- Residual extrusion.

### Phase B: Motorized Syringe Tests

Use a stationary syringe pump before mounting it onto the motion system.

Measure:

- Commanded displacement.
- Actual material output.
- Plunger force or motor current.
- Repeatability.
- Stall events.
- Extrusion delay.
- Stop delay.
- Retraction effectiveness.
- Effect of paste age.

### Phase C: Remote Tube Tests

Compare direct dispensing against a remote tube configuration using the same:

- Paste formulation.
- Syringe.
- Nozzle.
- Nominal flow rate.
- Test environment.

Vary:

- Tube length.
- Tube internal diameter.
- Tubing material.
- Priming method.
- Retraction behavior.

### Phase D: Motion Integration

First print:

- Straight lines.
- Repeated parallel lines.
- Circles.
- Corners.
- Spirals.
- Disconnected dots.
- Start-stop sequences.
- Curves with varying speed.

Only after reliable flat-surface results should the system progress to curved surfaces.

### Suggested Performance Metrics

| Metric | Measurement |
|---|---|
| Average line width | mm |
| Line-width variability | mm or coefficient of variation |
| Position error | mm |
| Extrusion flow rate | mL/min or g/min |
| Extrusion start delay | ms or s |
| Extrusion stop delay | ms or s |
| Residual extrusion | Mass or volume after stop |
| Plunger force | N |
| Motor current | A |
| Clogging frequency | Events per test duration |
| Material waste | mL or g |
| Cartridge replacement time | s |
| Cleaning time | min |
| Tool mass | g |
| Test completion rate | Percentage |
| Pattern completion time | min |

When volume is difficult to measure, material can be weighed.

    Mass flow rate = Change in mass / Change in time

Conversion from mass to volume requires the density of the actual henna formulation.

### Calibration Principle

Calibrate using sufficiently long extrusion tests so that the measurement is large relative to the resolution of the available scale.

A short individual stroke may deposit too little material for accurate weighing.

No final acceptance thresholds have been established.

---

# 4. Previous System Direction & Why It's Changing

## 4.1 Original Dedicated HTM Architecture

The project initially leaned toward a purpose-built Cartesian machine resembling a desktop 3D printer.

The original physical arrangement was envisioned approximately as:

    ┌─────────────────────────────────────┐
    │         Rigid Gantry / Frame        │
    │                                     │
    │          Moving X-Y Head            │
    │                 |                   │
    │             Z Movement              │
    │                 |                   │
    │          Syringe / Nozzle           │
    │                 v                   │
    │                                     │
    │         Hand Placement Area         │
    │                                     │
    │       Electronics / Power Base      │
    └─────────────────────────────────────┘

The machine would include a designated hand-placement region and a moving dispensing head.

Several visual concepts were requested showing this type of machine.

The project owner specifically preferred:

- Isometric 3D concept drawings.
- Clearly labeled subsystems.
- A machine that visually resembles a 3D printer.
- A dedicated hand-placement area.
- Multiple distinct configurations rather than superficial styling variations.
- A swappable syringe or cartridge arrangement.

## 4.2 Design Inspiration References

The project owner referenced the following external designs.

### Ethan Gao

https://www.youtube.com/post/UgkxkYFUU2Y2U8xQlVw25yJriKIq6g5lx3hN

This was provided as a possible mechanical or gantry design inspiration.

### HennaBot

https://hennabot.weebly.com/

This was referenced as an existing project addressing a similar henna-application problem.

The exact technical features adopted from these examples are not documented.

These references should be revisited as inspiration rather than treated as validated HTM design specifications.

## 4.3 Why the Gantry Was Initially Preferred

The project owner explicitly leaned toward the dedicated HTM architecture because of:

- Perceived greater mechanical stability.
- More natural integration of a henna extrusion mechanism.
- Potentially greater suitability for future mass production.
- Less awkward packaging compared with a robotic-arm attachment.

Additional engineering reasons supporting this preference include:

- Straightforward Cartesian positioning.
- Easier mechanical characterization.
- Potentially better repeatability for planar patterns.
- More predictable nozzle motion.
- Easier integration of a hand-placement area.
- More straightforward enclosure design.
- Greater freedom to place extrusion hardware independently.
- Potentially simpler calibration.
- Potentially simpler assembly procedures.

These advantages are architecture-dependent and have not yet been established through comparative HTM testing.

## 4.4 Why the SO-ARM101 Became Increasingly Relevant

The project owner already owns an SO-ARM101 robotic arm.

This introduces a significant practical reason to reconsider the dedicated gantry.

Instead of building an entire machine before determining whether automated henna extrusion works, the existing arm could serve as a motion platform for early experiments.

The research direction increasingly considered:

- A dedicated henna extrusion attachment.
- Replacing or adapting the stock gripper.
- Wrist-mounted syringes.
- Compact motorized syringe actuators.
- Remote pumps.
- Lightweight nozzle holders.
- Alternative tool mounting configurations.

On October 26, the owner requested a further holistic comparison between the arm and the gantry, with overall price as an important factor.

On November 5, the owner requested additional designs and visual concepts for an SO-ARM101 henna extrusion attachment.

This demonstrates increasing investigation of the robotic-arm route.

It does not independently establish that the Cartesian architecture has been permanently abandoned.

## 4.5 Gantry Versus Robotic Arm Comparison

| Criterion | Dedicated Cartesian HTM | Existing SO-ARM101 |
|---|---|---|
| Immediate hardware cost | Requires gantry components unless already available | Existing arm reduces additional cost |
| Initial mechanical development | Requires building motion platform | Primarily requires end-effector development |
| Motion geometry | Direct Cartesian movement | Articulated joint movement |
| Planar path planning | Relatively straightforward | Requires kinematic transformation |
| Nozzle orientation | Usually fixed unless additional axes are added | Potentially adjustable |
| Mechanical stiffness | Can be designed for high stiffness | Depends on joint and structural compliance |
| Accuracy consistency | Potentially more uniform within workspace | Can vary significantly with pose |
| Moving payload | Can be designed around required dispenser | Limited by existing arm configuration |
| Tool mounting | Greater packaging flexibility | Wrist geometry is restrictive |
| Remote tubing integration | Relatively predictable routing | More difficult across articulating joints |
| Hand placement | Can be integrated into base | Requires separate placement and calibration |
| Enclosure | Relatively straightforward | More complex moving envelope |
| Curved-surface access | Requires Z mapping and possibly extra axes | Greater theoretical orientation flexibility |
| Collision planning | Simpler geometry in many configurations | More complex |
| Software integration | Can use established Cartesian motion concepts | Must accommodate robot control and kinematics |
| Immediate prototyping | Requires construction unless an existing gantry is reused | Potentially faster using owned hardware |
| Future mass production | Potentially favorable if optimized for one task | May include unnecessary degrees of freedom |
| General-purpose usefulness | Specialized machine | More reusable robotic platform |
| Final system cost | Dependent on custom design and production volume | Dependent on arm cost and custom attachment |

No experimentally validated winner has been established.

## 4.6 Previous Direct-Cartridge Direction

The swappable cartridge architecture was initially attractive because it simplifies refilling and isolates paste-contact components.

A direct dispensing system would ideally have:

- A syringe containing henna.
- A mechanical syringe retainer.
- A motorized plunger actuator.
- A removable nozzle.
- A replaceable cartridge interface.
- A motion-system attachment.

The major concern raised was air entrainment during filling or cartridge replacement.

Other identified engineering bottlenecks include:

- Syringe capacity.
- Motor and transmission mass.
- Required plunger force.
- Nozzle flow response.
- Structural rigidity.
- Cartridge alignment.
- Residual pressure.
- Mechanical packaging.

These are unresolved issues rather than documented prototype failures.

There is no recoverable evidence that a complete swappable cartridge mechanism was built and experimentally validated.

## 4.7 Remote Reservoir Direction

The owner proposed moving bulk henna storage to the back of the machine and transporting henna through a tube to the nozzle.

This direction attempted to improve:

- Material capacity.
- Refill convenience.
- Moving-head mass.
- Mechanical packaging.

The remote reservoir is particularly relevant to the SO-ARM101 because a nozzle-only end effector could substantially reduce wrist loading.

However, this approach shifts the engineering problem toward:

- Tubing pressure drop.
- Tubing compliance.
- Priming.
- Air management.
- Flow response.
- Cleaning.
- Paste waste.
- Nozzle-side shutoff.
- Hose routing.

It is therefore not automatically a simpler or more reliable alternative.

The problem is a trade-off between mechanical packaging and fluid-system complexity.

## 4.8 Attachment Concepts for the SO-ARM101

The following attachment categories capture the design space relevant to the previous investigations.

### Concept A: Direct Vertical Syringe

    Robot Wrist
         |
    Syringe Mount
         |
    Motorized Plunger
         |
    Syringe Barrel
         |
    Nozzle

Advantages:

- Short fluid path.
- Straightforward extrusion mechanism.
- Easy to visualize.
- Minimal tubing.

Disadvantages:

- Tall tool assembly.
- Potentially high wrist loading.
- Increased tool-center-point offset.
- Difficult packaging of actuator and plunger.

### Concept B: Compact Parallel-Motor Syringe

The motor and syringe are positioned alongside each other.

A belt, gears, or another transmission transfers motor rotation to the plunger drive.

Advantages:

- Reduced overall tool length.
- Potentially better packaging.
- More control over center-of-mass placement.

Disadvantages:

- Additional mechanical transmission.
- More components.
- Possible backlash.
- More difficult assembly.

### Concept C: Stationary Syringe Pump and Nozzle-Only Wrist

    Stationary Pump
          |
      Flexible Tube
          |
      Robot Wrist
          |
      Nozzle Holder
          |
        Nozzle

Advantages:

- Low end-effector mass.
- More freedom in syringe and motor sizing.
- Easier access to refill mechanism.
- Reduced wrist loading.

Disadvantages:

- Remote tubing issues.
- Potential extrusion delays.
- Cable and tubing drag.
- Cleaning requirements.

### Concept D: Remote Reservoir with Local Shutoff

A stationary pump supplies henna through tubing.

A small valve or shutoff mechanism near the nozzle controls local start-stop behavior.

Advantages:

- Potentially improved cutoff.
- Bulk material stored off the arm.
- Reduced dependence on long-distance retraction.

Disadvantages:

- Added valve mass.
- Potential clogging.
- More complex electrical control.
- Additional wetted components.
- Valve compatibility with viscous particulate paste must be established.

### Concept E: Remote Motor with Mechanical Transmission

A stationary or proximal motor mechanically actuates a syringe mounted near the wrist using a flexible shaft, cable, or related transmission.

Advantages:

- Potentially short paste path.
- Reduced motor mass at the wrist.

Disadvantages:

- Mechanical backlash.
- Flexible transmission compliance.
- Routing difficulty.
- Additional custom engineering.

These categories are a reconstruction of plausible design directions, not a claim that every category was previously selected or built.

## 4.9 Interpretation of the Current Pivot

The owner has now indicated that the system design is being pivoted and that the project is moving into a fresh workspace.

The exact new architecture has not been established in the available records.

The evidence supports the following interpretation:

- The original emphasis was on a dedicated 3D-printer-like HTM gantry.
- A swappable syringe cartridge was a major early extrusion concept.
- Air bubbles motivated investigation of alternative supply mechanisms.
- A remote henna reservoir was proposed.
- The existing SO-ARM101 became increasingly attractive because of hardware availability and cost.
- Custom robotic-arm extrusion attachments were explored.
- The project is now undergoing a broader architectural reassessment.

It would be incorrect to state definitively that:

- The gantry has been permanently rejected.
- The SO-ARM101 has been selected as the final production platform.
- The swappable cartridge has been abandoned.
- A remote reservoir has been finalized.
- A particular pump architecture has been experimentally proven.
- A particular numerical payload or nozzle specification has already been accepted.

Those decisions require confirmation in the new workspace.

---

# 5. Ruled-Out Ideas

## 5.1 Status of Previously Rejected Concepts

The recoverable history does not contain a definitive list of concepts formally rejected by the project owner.

Several approaches were investigated and found to have significant disadvantages, but that is not equivalent to a documented rejection.

To prevent the new collaborator from inheriting false assumptions, the following distinguishes engineering approaches that should be excluded under current requirements from approaches that remain viable but lower priority.

## 5.2 Bare FA-130 Motor as a Precision Direct-Drive Actuator

### Status

Unsuitable as a baseline precision-extrusion mechanism without additional transmission or control.

### Reason

The available FA-130-style brushed motors are generally high-speed miniature motors.

A precision syringe pump requires slow, forceful, controlled linear movement.

Direct use introduces:

- Inadequate mechanical reduction.
- Poor low-speed stability.
- Load-dependent speed.
- Lack of position feedback.
- Potentially inadequate torque.
- Poor volumetric repeatability.

### Do Not Revisit Unless

- Appropriate reduction is added.
- The actuator's output force is measured.
- Speed or position feedback is implemented where required.
- Extrusion repeatability is demonstrated.

The motor itself is not rejected.

The unsupported direct-drive configuration is the problem.

## 5.3 Directly Powering Motors from Microcontroller GPIO

### Status

Exclude.

### Reason

Arduino and ESP32 GPIO pins are not intended to supply actuator power.

Motor startup and stall current can exceed GPIO capability.

Inductive loads may also produce damaging electrical transients.

### Required Alternative

Use:

- Appropriate motor driver.
- Suitable external power supply.
- Correct voltage compatibility.
- Electrical protection.
- Proper grounding.

## 5.4 Treating Henna Like a Standard Low-Viscosity Liquid

### Status

Exclude as a design assumption.

### Reason

Henna is a viscous, particulate paste that may exhibit non-Newtonian behavior.

Designing around water-like flow could underestimate:

- Required pressure.
- Nozzle clogging.
- Startup delay.
- Pump torque.
- Residual extrusion.
- Flow variability.

### Required Alternative

Characterize the actual henna formulation experimentally.

## 5.5 Assuming a Reservoir Automatically Eliminates Air Bubbles

### Status

Exclude as an unsupported assumption.

### Reason

A remote reservoir can still trap air during:

- Filling.
- Priming.
- Tubing connection.
- Reservoir replacement.
- Pump operation.
- Leakage.

It can also introduce additional compliant fluid volume.

### Required Alternative

Develop a reliable filling and priming procedure regardless of the selected supply architecture.

## 5.6 Assuming Motor Stop Equals Immediate Extrusion Stop

### Status

Exclude as a control assumption.

### Reason

Stored pressure and mechanical compliance can continue driving henna out of the nozzle after the motor stops.

This can create:

- Blobs.
- Stringing.
- Unwanted lines.
- Excess deposition at endpoints.

### Required Alternative

Characterize start-stop dynamics and implement appropriate pressure relief, retraction, or local shutoff.

## 5.7 Sharp Medical Needles for Human Application

### Status

Exclude from the intended human-contact application.

### Reason

A rigid sharp needle introduces unnecessary puncture and collision risk.

The owner previously selected flexible tapered dispensing tips for initial testing.

### Required Alternative

Use suitable non-sharp dispensing tips with appropriate collision prevention and human-contact safety measures.

## 5.8 Complex Remote Bulk System Before Basic Extrusion Validation

### Status

Recommended to deprioritize for initial testing; not formally rejected.

### Reason

A complex reservoir, pump, tubing, and valve system introduces several simultaneous variables before basic paste behavior has been established.

This makes troubleshooting difficult because poor extrusion could originate from:

- Paste preparation.
- Nozzle selection.
- Pump operation.
- Tubing.
- Air.
- Pressure regulation.
- Valve behavior.
- Mechanical compliance.

### Required Alternative

Establish a simple direct-syringe baseline before evaluating more complex fluid architectures.

## 5.9 Heavy Wrist-Mounted Assembly Without Load Verification

### Status

Exclude until validated.

### Reason

Mounting a complete syringe pump on the SO-ARM101 without evaluating its mass and center of gravity can cause:

- Excessive servo loading.
- Reduced accuracy.
- Increased backlash effects.
- Structural flex.
- Overheating.
- Restricted workspace.
- Potential hardware damage.

### Required Alternative

Perform a payload and torque budget, obtain the correct servo specifications, and test the arm under realistic operating conditions.

## 5.10 Immediate Testing on a Human Hand

### Status

Defer until appropriate validation and safety controls exist.

### Reason

Early prototypes may exhibit:

- Unpredictable motion.
- Excessive contact force.
- Unexpected extrusion.
- Electrical faults.
- Calibration errors.
- Pinch hazards.
- Nozzle collisions.

### Required Alternative

Use flat surfaces and rigid artificial-hand models first.

## 5.11 Concepts That Have NOT Been Definitively Ruled Out

The following remain open:

- Dedicated Cartesian gantry.
- SO-ARM101 robotic arm.
- Direct swappable syringe cartridge.
- Stationary syringe pump.
- Remote reservoir.
- Flexible supply tubing.
- Stepper-driven syringe actuator.
- Geared FA-130 motor actuator.
- Pneumatic dispensing using properly rated equipment.
- Peristaltic pumping.
- Auger dispensing.
- Nozzle-side shutoff.
- Compliant nozzle support.
- Raspberry Pi-based camera processing.
- Arduino-based low-level control.
- ESP32-based low-level control.
- Hybrid controller architecture.

Do not reject these solely because they were previously compared or because disadvantages were identified.

The correct approach is to evaluate them against the revised architecture and actual experimental requirements.

---

# 6. Unresolved Problems & Open Questions

## 6.1 Final Architecture

The primary outstanding decision is the direction of the current system pivot.

Questions requiring confirmation:

- Is the SO-ARM101 now the primary motion platform?
- Is the robotic arm only intended for rapid prototyping?
- Is a Cartesian gantry still the intended final product?
- Is a hybrid architecture under consideration?
- Is the immediate goal a working extrusion attachment rather than a complete HTM machine?
- Is the pivot primarily mechanical, electrical, software-related, or product-oriented?
- What is the revised prototype scope?

Do not commit to detailed CAD or a full component purchase list until the revised architectural direction is established.

## 6.2 Numerical Requirements

No finalized numerical engineering specification has been recovered.

The following requirements must be defined.

| Parameter | Current Status |
|---|---|
| Maximum prototype budget | Unconfirmed |
| Target completion date | Unconfirmed |
| Maximum finished-machine dimensions | Unconfirmed |
| Minimum application area | Unconfirmed |
| Desired line-width range | Unconfirmed |
| Maximum acceptable line-width error | Unconfirmed |
| Maximum acceptable positioning error | Unconfirmed |
| Desired travel speed | Unconfirmed |
| Desired material flow rate | Unconfirmed |
| Acceptable extrusion start delay | Unconfirmed |
| Acceptable extrusion stop delay | Unconfirmed |
| Maximum cartridge capacity | Unconfirmed |
| Maximum allowable end-effector mass | Unconfirmed |
| Maximum allowable wrist moment | Unconfirmed |
| Maximum acceptable nozzle contact force | Unconfirmed |
| Desired machine duty cycle | Unconfirmed |
| Desired pattern completion time | Unconfirmed |
| Maximum acceptable cleaning time | Unconfirmed |
| Maximum acceptable material waste | Unconfirmed |

Illustrative values used elsewhere in this document must not be mistaken for finalized requirements.

## 6.3 SO-ARM101 Hardware Verification

Obtain or measure:

- Exact assembled arm configuration.
- Servo manufacturer and model.
- Servo voltage.
- Rated continuous torque where available.
- Stall torque.
- Servo current requirements.
- Joint limits.
- Maximum practical payload.
- Wrist mounting geometry.
- Wrist hole spacing.
- Tool attachment screw specifications.
- Available wrist clearances.
- Reach.
- Arm structural material.
- Structural rigidity.
- Existing control interface.
- Existing robot calibration status.
- Joint backlash.
- Real-world positional repeatability.

### Required Experiment

Mount a representative dummy tool mass at the expected center-of-mass location.

Evaluate:

- Static holding behavior.
- Servo current.
- Servo temperature.
- Structural flex.
- Position drift.
- Accuracy across poses.
- Response to controlled acceleration.

Do not begin by mounting the heaviest possible full dispensing assembly.

## 6.4 Extrusion Force

The actual force needed to push the selected henna through the selected nozzle remains unknown.

This is a critical missing parameter.

Without it, the following cannot be selected confidently:

- Motor.
- Gear ratio.
- Screw lead.
- Syringe diameter.
- Structural bracket strength.
- Pump pressure rating.
- Power supply.
- Motor driver.
- Reservoir design.

### Required Experiment

Measure plunger force for multiple:

- Syringe diameters.
- Nozzle diameters.
- Paste formulations.
- Plunger speeds.
- Paste ages.
- Tube lengths, if applicable.

Record:

- Initial breakaway force.
- Steady extrusion force.
- Peak force.
- Force during clogging.
- Repeatability between trials.

Separate syringe-plunger friction from material-extrusion resistance where possible.

## 6.5 Actual Paste Properties

The intended henna formulation has not been fully specified.

Questions:

- Will the prototype use homemade or commercially prepared henna?
- What powder particle size is expected?
- Will the paste be filtered?
- What is the water-to-powder ratio?
- What other ingredients are present?
- How consistent is viscosity between batches?
- How does the paste change over time?
- How long can it remain inside tubing?
- How quickly does it dry at the nozzle?
- What storage conditions are required?
- What cleaning procedure is appropriate?

A standardized formulation is necessary for meaningful comparison between extrusion mechanisms.

For human use, the formulation must also be appropriate for skin application.

## 6.6 Syringe and Nozzle Selection

Confirm:

- Syringe capacity.
- Internal barrel diameter.
- Available plunger stroke.
- Syringe outlet type.
- Tip compatibility.
- Tip material.
- Tip internal diameter.
- Tip external diameter.
- Taper geometry.
- Tip flexibility.
- Verified pressure limitations.
- Replacement cost.
- Cleaning or disposal procedure.

The selected Amazon dispensing tip should be physically tested rather than evaluated solely by its product listing.

## 6.7 Air Management and Priming

Open questions:

- How will syringes be filled without entraining significant air?
- How much trapped air can the system tolerate?
- Will cartridges be prepared in advance?
- How will cartridges be primed?
- Can priming be automated?
- Can an operator visually detect bubbles?
- Does the reservoir configuration trap more or less air?
- How will bubbles be cleared without wasting excessive material?
- How much extrusion consistency is lost after cartridge replacement?

### Recommended Comparison

Compare:

1. Carefully filled direct syringe.
2. Direct syringe containing a known controlled air volume.
3. Fully primed remote tube.
4. Remote tube containing a small trapped air bubble.

Measure differences in:

- Startup delay.
- Extruded mass.
- Stop delay.
- Line consistency.
- Retraction response.

## 6.8 Motor and Transmission Selection

The choice between existing DC motors and purchasing stepper motors remains unresolved.

Questions:

- What are the actual FA-130 motor specifications?
- Is a suitable gearbox already available?
- What gear ratio is required?
- Can the motor produce stable output at the required speed?
- Is encoder feedback available?
- How much backlash is acceptable?
- What screw lead is appropriate?
- What is the required plunger force?
- How much mass can the mechanism contribute?
- Can the actuator maintain position without continuous excessive power?

Motor selection should follow measured extrusion-force and flow-rate requirements.

It should not precede those measurements.

## 6.9 Mechanical End-Effector Design

For the SO-ARM101 route, unresolved tasks include:

- Measuring the mounting interface.
- Selecting the syringe orientation.
- Choosing direct or remote extrusion.
- Determining the center of mass.
- Minimizing tool length.
- Designing the nozzle holder.
- Designing a cartridge release mechanism.
- Supporting plunger forces.
- Providing strain relief.
- Providing tube routing.
- Providing cable routing.
- Defining the tool center point.
- Evaluating nozzle compliance.
- Ensuring serviceability.

### Required CAD Inputs

- Arm wrist CAD model.
- Exact syringe dimensions.
- Exact nozzle dimensions.
- Motor CAD dimensions.
- Gearbox dimensions.
- Screw dimensions.
- Nut dimensions.
- Bearing dimensions.
- Fastener dimensions.
- Available printer build volume.
- Available printing materials.
- Target mass.

A dimensionally accurate attachment cannot be finalized without these inputs.

## 6.10 Remote Tubing Design

If the remote-reservoir architecture is pursued, establish:

- Tubing material.
- Internal diameter.
- Outer diameter.
- Total length.
- Minimum bend radius.
- Pressure rating.
- Chemical compatibility.
- Cleaning procedure.
- Connector type.
- Flexibility.
- Elastic expansion under pressure.
- Routing through the machine.
- Amount of unsupported tubing near the nozzle.
- Dead volume.
- Priming method.

The main unresolved question is whether the reduction in moving mass justifies the added fluid-system complexity.

This must be tested rather than assumed.

## 6.11 Extrusion Cutoff

Determine whether reliable stopping can be achieved using:

- Motor stop only.
- Plunger retraction.
- Pressure reduction.
- Pinch valve.
- Mechanical shutoff valve.
- Another nozzle-local mechanism.

Measurements should include:

- Time from stop command to cessation of flow.
- Volume deposited after stop.
- Restart delay.
- Effect of repeated start-stop cycles.
- Effect of different tube lengths.
- Effect of different paste viscosities.

The ability to produce disconnected dots and clean line endpoints may be more revealing than the ability to extrude long continuous lines.

## 6.12 Hand Surface Geometry

The machine must eventually address height variations across a hand.

Open questions:

- Will the hand be held in a predetermined pose?
- Will fingers be spread or grouped?
- Will a dedicated hand rest be used?
- Will the pattern cover only the back of the hand?
- Will fingers be included?
- Will the palm be included?
- How much vertical variation is expected?
- Will the nozzle maintain a fixed orientation?
- Will it track local surface orientation?
- How will unexpected hand movement be detected?
- How will previously deposited henna be avoided?

Potential first-stage simplification:

Use a restricted, relatively flat application region and validate the system there before attempting complete hand coverage.

## 6.13 Computer Vision Architecture

The available Raspberry Pi Zero and camera have not been integrated into a final system.

Unresolved questions:

- Exact Raspberry Pi Zero model.
- Exact camera model.
- Camera mounting position.
- Camera field of view.
- Camera resolution.
- Available processing speed.
- Whether an external computer will perform vision processing.
- Whether hand landmarks are sufficient.
- Whether depth sensing is required.
- How camera coordinates will map to robot coordinates.
- How calibration will be maintained after moving hardware.
- Whether real-time tracking is required.

The camera's existence should not be mistaken for a completed hand-tracking solution.

## 6.14 Motion-Control Software

No final software stack has been established.

Potential areas to investigate include:

- SO-ARM101-compatible LeRobot control software.
- Direct servo command interfaces.
- Inverse-kinematics libraries.
- Cartesian trajectory generation.
- SVG path processing.
- G-code-inspired command representations.
- Microcontroller-based extrusion control.
- Serial communication.
- Closed-loop feedback.
- Calibration tools.
- Data logging.

Important architecture questions:

- Which device owns the machine state?
- Which device generates motion trajectories?
- Which device synchronizes extrusion?
- How are emergency stops communicated?
- What happens if communication is lost?
- What happens if extrusion stalls while motion continues?
- What happens if motion stops while extrusion continues?

The system should fail into a safe state when control communication is interrupted.

## 6.15 Calibration

Calibration will likely be required for:

### Mechanical

- Robot home position.
- Gantry axis positioning.
- Nozzle location.
- Tool-center-point offset.
- Syringe actuator position.
- Plunger travel.

### Extrusion

- Volume per actuator displacement.
- Flow rate versus command.
- Startup delay.
- Retraction distance.
- Stop delay.
- Pressure response.
- Paste consistency.

### Vision

- Camera intrinsic parameters.
- Lens distortion.
- Camera-to-machine coordinate transformation.
- Pattern scaling.
- Hand-surface mapping.

Calibration procedures should be designed so that replacing a cartridge or nozzle does not require unnecessary full-system recalibration.

## 6.16 Safety Architecture

Before human-contact testing, establish:

- Physical emergency stop.
- Actuator power isolation.
- Safe machine travel envelope.
- Safe speed limits.
- Nozzle collision detection or mitigation.
- Appropriate force limitations.
- Hand-removal procedure.
- Startup and shutdown procedure.
- Pressure limitations.
- Response to nozzle blockage.
- Response to motor stall.
- Response to communication failure.
- Response to hand movement.
- Safe cleaning procedure.
- Suitable skin-contact materials.

The emergency stop should not depend exclusively on a computer vision algorithm or a normal software command.

A formal risk assessment is required before treating the prototype as safe for unattended or consumer use.

## 6.17 Prototype Cost and Bill of Materials

A verified bill of materials has not been finalized.

A future comparison should account for:

| Subsystem | Existing or Required |
|---|---|
| SO-ARM101 | Existing |
| Arduino Uno R3 | Existing |
| ESP32 DevKit | Existing |
| Raspberry Pi Zero | Existing |
| Camera | Existing |
| FA-130-style motors | Existing |
| Dispensing tips | Selected; acquisition status to confirm |
| Syringes | Investigated; specifications to confirm |
| Henna paste | Required |
| Motor driver | Required unless already available |
| Gearbox | Potentially required |
| Lead screw | Potentially required |
| Traveling nut | Potentially required |
| Stepper motor | Alternative purchase |
| Stepper driver | Alternative purchase |
| Encoder | Potentially required |
| Printed syringe holder | Required for cartridge route |
| Printed wrist adapter | Required for robotic-arm route |
| Tubing | Required for remote supply route |
| Fluid connectors | Required for remote supply route |
| Nozzle shutoff valve | Optional experimental component |
| Linear rails or rods | Required for dedicated gantry |
| Gantry frame | Required for dedicated gantry |
| Belts and pulleys | Possible gantry components |
| Gantry motors | Required for dedicated gantry |
| Hand rest | Required or recommended |
| Power supply | Must be verified |
| Emergency stop | Required before human-contact operation |
| Measurement instruments | Required for characterization |

The cost of already-owned hardware should be treated differently when evaluating immediate prototype expenditure versus future production cost.

## 6.18 Mass Production Considerations

The owner has explicitly indicated that future mass production is relevant to architecture selection.

Before committing to a production-oriented design, investigate:

- Number of parts.
- Assembly complexity.
- Part tolerances.
- Calibration time.
- Number of actuators.
- Supplier availability.
- Consumable standardization.
- Cartridge replacement cost.
- Cleaning labor.
- Maintenance.
- Repairability.
- Reliability across different machines.
- Enclosure requirements.
- User safety.
- Production tooling.
- Applicable regulatory requirements for the eventual product.

A 3D-printed prototype may be suitable for validating geometry and mechanisms but is not necessarily the final manufacturing method.

Possible later manufacturing methods include:

- Injection molding.
- Sheet-metal fabrication.
- Extruded aluminum structures.
- Machined components.
- Standardized purchased assemblies.

These are future considerations, not immediate prototype requirements.

## 6.19 Recommended Immediate Priorities for the New Workspace

### Priority 1 — Confirm the System Pivot

Establish which aspects of the previous architecture are being retained and which are changing.

Specifically determine:

- Motion platform.
- Extrusion architecture.
- Prototype objective.
- Budget.
- Timeline.

### Priority 2 — Establish Actual Extrusion Requirements

Before further detailed mechanical design:

- Test the selected nozzles.
- Measure actual syringe dimensions.
- Standardize henna preparation.
- Measure approximate plunger force.
- Measure flow rate.
- Characterize air-bubble effects.
- Characterize start-stop behavior.

### Priority 3 — Build a Minimal Repeatable Dispenser

Develop a stationary syringe pump that can:

- Advance a plunger predictably.
- Dispense continuously.
- Stop reliably.
- Retract where necessary.
- Repeat the same command with similar material output.

Use this as an experimental reference system.

### Priority 4 — Evaluate Direct Versus Remote Extrusion

Compare the same syringe and nozzle:

- Directly connected.
- Connected through a remote supply tube.

Determine whether the remote system's lower moving mass outweighs its additional fluid-management challenges.

### Priority 5 — Develop the Selected Motion Attachment

If the SO-ARM101 is retained:

- Measure the wrist.
- Establish a payload budget.
- Develop a lightweight mounting concept.
- Test nozzle positioning.
- Calibrate the tool center point.

If the gantry is retained:

- Establish working dimensions.
- Select axis mechanisms.
- Establish frame geometry.
- Determine extrusion-head mounting.
- Design the hand-placement area.

### Priority 6 — Integrate Motion and Extrusion

Demonstrate:

- Straight lines.
- Continuous curves.
- Clean corners.
- Disconnected dots.
- Repeatable starts.
- Repeatable stops.
- Consistent line thickness.

### Priority 7 — Address Curved Surfaces

Move from flat substrates to a rigid artificial-hand model.

Only then introduce more complex surface tracking and human-contact safety validation.

## 6.20 Key Engineering Principles to Preserve

The new collaborator should retain the following lessons from the previous project direction:

1. Henna extrusion is the fundamental engineering challenge.
2. Motion accuracy alone cannot compensate for inconsistent material flow.
3. Smaller nozzles can dramatically increase extrusion resistance.
4. Syringe diameter affects both actuator force and volumetric resolution.
5. Air bubbles can consume actuator displacement and delay extrusion.
6. Remote tubing reduces moving mass but increases fluid-system complexity.
7. A reservoir does not automatically solve air management.
8. Motor stop does not automatically produce immediate nozzle cutoff.
9. Motor selection should be based on measured force and flow requirements.
10. A small DC motor may be usable with appropriate gearing and feedback.
11. A stepper motor's theoretical command resolution is not equivalent to actual dispensing accuracy.
12. An articulated robot's payload must be evaluated together with leverage and joint position.
13. Existing hardware can make an architecture attractive for prototyping without making it optimal for mass production.
14. A single RGB camera does not automatically solve three-dimensional hand-surface tracking.
15. Early prototypes should isolate subsystems to make troubleshooting easier.
16. Human-contact operation requires explicit safety validation.
17. Aesthetic machine concepts should not be mistaken for completed engineering designs.
18. Commercial manufacturability should remain a consideration without unnecessarily complicating the first prototype.
19. The previous system direction contains useful research even if its architecture is no longer retained.
20. All major numerical assumptions should ultimately be replaced with measurements from the actual hardware and henna formulation.

## 6.21 Project Handover Summary

HTM is an automated henna-application robotics project originally conceived as a purpose-built, 3D-printer-inspired Cartesian machine with a designated hand-placement area.

The original direction emphasized a modular, swappable syringe cartridge. Concerns about air bubbles, refill convenience, and extrusion reliability led to investigation of remote reservoirs and tubing-based supply systems.

The project owner already possesses an SO-ARM101 robotic arm, an Arduino Uno R3, an ESP32 DevKit, a Raspberry Pi Zero with a camera, and miniature FA-130-style brushed DC motors. These components create opportunities to reduce initial prototyping expenditure.

The SO-ARM101 became an increasingly relevant alternative to the gantry, leading to research into lightweight henna extrusion attachments.

The principal unresolved engineering problems are controlled extrusion of viscous henna paste, reliable start-stop behavior, air management, actuator selection, payload limitations, nozzle positioning, surface-height compensation, and human-contact safety.

The final revised architecture has not yet been established in the accessible project history.

The next collaborator should begin by confirming the current pivot, establishing measurable dispensing requirements, and validating extrusion independently before committing to a complete machine architecture.

The most important immediate deliverable is a repeatable, measurable, and controllable henna extrusion subsystem that can subsequently be integrated into whichever motion platform is selected.

---

END OF PROJECT CONTEXT & RESEARCH BRIEF
