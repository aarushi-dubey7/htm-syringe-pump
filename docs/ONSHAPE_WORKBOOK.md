# Onshape co-design workbook

The builder owns the native model and revision freezes. Start with the [three side elevations](../cad/layouts/comparison.svg). Orange moves the plunger, teal carries paste and dark blue carries reaction loads. A and C travel with the arm. In B only the nozzle, clamp and moving hose segment travel. The two mechanisms in B are shown side by side for clarity.

## Establish the reference first

1. From the [pinned follower directory](https://github.com/TheRobotStudio/SO-ARM100/tree/141aea7bcac2744d92998e30268c413202a56f96/STEP/SO101/Follower_Specific) get Wrist_Roll_Follower_SO101.step. Use [SO101 Assembly.step and Wrist_Roll_Pitch_SO101.step](https://github.com/TheRobotStudio/SO-ARM100/tree/141aea7bcac2744d92998e30268c413202a56f96/STEP/SO101) to check adjacent links. Match the physical revision and determine which gripper parts stay.
2. In Onshape create a private document, import STEP and preserve an untouched reference tab. Derive the interface into a Part Studio. Set W at the mounting face center, Z normal outward, X toward an identified screw and Y by the right-hand rule. Save a marked picture. Confirm hole spacing, thread, depth, cable exit and driver access on the real wrist before using projected edges.
3. Import [A](../cad/layouts/A.dxf), [B](../cad/layouts/B.dxf) and [C](../cad/layouts/C.dxf) as separate tabs. In three separate empty Front sketches, use [Insert DXF or DWG](https://cad.onshape.com/help/Content/Sketch/insert_dwg_or_dxf.htm) in mm with file origin enabled. Check the illustrated barrel spans 64 mm. Hide each reference after tracing only the axes and travel envelope into a fully constrained master sketch. These outlines overlap in projection and are unsuitable for direct extrusion.
4. Create a Variable Studio. Configure barrel sizes independently using measured rows for 3, 5 and 10 mL. Start with 5 mL. Keep the common cradle and guide in one Part Studio, the drive modules and wrist adapter in separate tabs. Make separate A, B and C assemblies so the remote pump never enters wrist mass by mistake.

## Master dimensions

All numeric sketch examples below and in the illustrations are [UNVERIFIED — VERIFY BEFORE ORDERING]. They demonstrate geometry only. Enter lengths in mm. Do not infer dimensions from syringe capacity.

| Variable | Definition and measurement |
|---|---|
| #syringe_od, #syringe_id | Maximum barrel outside diameter at both saddles and measured bore or volume per stroke |
| #syringe_flange_w, #flange_t | Largest ear span and ear thickness across several samples |
| #plunger_stroke, #pad_d | Usable full-to-empty travel before bottoming and thumb pad width |
| #leadscrew_d, #lead | Measured major diameter and travel over ten turns divided by ten |
| #axis_gap, #guide_span | Screw to barrel center distance and spacing between guide reaction points |
| #clearance_fit, #wall_t | One-sided running gap from a printed coupon and structural wall from a load test |
| #nozzle_offset_z, #tcp_x, #tcp_y | Signed W-to-tip components in the assembled pose |
| #hose_od, #bend_r | Actual outside diameter and minimum tested radius without kinking |
| #pinion_r | Pitch radius matched to rack tooth geometry |

## Orthographic layout and feature order

Use local X along feed, Y across the carriage, Z toward the barrel from the screw. Front is XZ, right is YZ, top is XY. Plane A–A runs through the two axes. The DXF vertical coordinate represents Z. X0 is a drawing datum independent of W.

| Part | Front | Right | Top | A–A section |
|---|---|---|---|---|
| Cradle | Barrel from X98 to X162, example only | Seat diameter = OD + 2 × gap | Ear pocket width = flange width + 2 × gap | Positive flange stop, slot thickness = ear thickness + 2 × gap |
| Carriage | Face X50 to X100, sweep the whole stroke | Axis gap 20 example | Center guide pair on Y0 | Clear pad by gap on both sides, capture rear and front lips |
| Drive | Screw Z−20, barrel Z0 | Project motor pilot and actual hole centers | Reserve shaft and coupling access | Show shoulder, axial restraint both ways and relief from gearbox |
| Adapter | W to tip by measured offsets | Project bolt circle from STEP | Show cable bend and screw tool cylinders | Check engagement, no bottoming, mark full and empty balance |
| Remote tip | Dimension from W, independent of bench position | Split clamp bore = OD + 2 × fit allowance | Route radius at least tested bend radius | Clamp fitting body, leave flow bore open |

1. **Cradle** — Sketch the datum spine, extrude symmetrically, subtract saddle cylinders, cut the ear pocket, split the removable cap and add fastener holes. Fillet loaded roots last. Print on the broad base with thrust along continuous roads. A friction-only clamp can slide under pressure.
2. **Carriage** — Sketch a guided crosshead, extrude, cut nut flats and guide relief, add a removable pad keeper and a slider mate with measured limits. Print the keeper flat. A push-only face cannot retract the piston. Sweep the guide past the saddles before adding detail.
3. **Drive** — Derive the motor face, extrude a plate, cut pilot and holes, add the bearing seat and retaining cap. Keep the axis concentric with the nut. Print the plate flat and gauge the pilot. For C replace screw and nut with a guided rack and pinion. Check rack reserve at both ends. At 8 mm pitch radius, 50 mm travel requires 50/8 rad or about 358 degrees before margins. A restricted servo sweep could rule this out.
4. **Adapter** — Derive W, sketch the footprint, extrude ribs, add projected holes and tool relief, then add W and TCP mate connectors. Orient ribs to resist peeling across layers. For B add strain relief and a removable nozzle insert. For A and C pull the loaded center of mass toward W and check elbow load too.

## Review before freezing

Send front, right, top, isometric, shaded with hidden edges and A–A views at both travel limits. Include scale, revision, shortest clearance, screw access, assembly removal path, mass properties and center of mass. Sweep wrist flex and roll together at all board corners, including hose and connector envelopes. Reject collisions, trapped fasteners, rubbing, loss of rack engagement or an unmeasured load margin. A static drawing cannot validate motion. See the [export checklist](../cad/README.md).
