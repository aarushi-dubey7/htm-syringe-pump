# CAD register

Native Onshape document and immutable version link pending builder selection. The [workbook](../docs/ONSHAPE_WORKBOOK.md#master-dimensions) holds the shared Variable Studio table and measurement procedure.

![Three illustrative layouts](layouts/comparison.svg)

[Direct A](layouts/A.dxf) · [Remote B](layouts/B.dxf) · [Bus servo C](layouts/C.dxf)

[UNVERIFIED — VERIFY BEFORE ORDERING] These are millimeter reference sketches. Each contains SUPPORT, DRIVE, PASTE and DATUM layers. Slots, bearings, rack teeth and fasteners are deliberately simplified or omitted. The remote hose is schematic. No file is a native assembly or fabrication release.

## Revision package

Name parts HTM-{A,B,C,COMMON}-{part}-rNN. Keep a separate folder per frozen version.

- [ ] Link the immutable Onshape version and list the measured variable row, retained stock parts and material densities.
- [ ] Archive assembly STEP and checked print STL or 3MF in mm. Verify scale by reopening and measuring a known dimension.
- [ ] Supply lightweight visual and collision meshes with documented axes, origin and scale. Check a known pose against the reference arm.
- [ ] Record W parent link and nozzle TCP [x,y,z,roll,pitch,yaw] in m and rad, fixed-axis XYZ rotations. Include the transform between W and the simulator link.
- [ ] Record full and empty mass in kg, center in W in m, inertia tensor about the center in W axes in kg m². Include fittings and paste. Report hose forces separately. Subtract removed tooling once.
- [ ] Attach the interference sweep and approval record. Keep unreviewed exports out of the release.

[Wrist reference measurements](WRIST_REFERENCE.md) · [Interactive travel study](layouts/stroke.html) (open locally)
