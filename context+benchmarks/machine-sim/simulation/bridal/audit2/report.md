# A2 geometry audit

**Do not rely on straight withdrawal across the whole joint range.** All six planned patterns cleared. A separate legal pose trapped the large palm-up thumb even with the nozzle fully raised.

## Calculated failures, highest severity first

Poses list roll°, beam mm, head mm, lift mm, lean°. Park is (0,185,100,70,0). Fixes are proposals.

|Severity and case|Measured failure|Smallest fix to test|
|---|---|---|
|Critical · large up (50,40,−23,89.9,0)|Initially clear. Pulling 7.18–15.34 mm grazes the screw by just 0.002 mm. At maximum lift 90 the nozzle still catches at 29.51–42.55 mm.|Block this roll/head combination. At 45° and lift 89.9 the same pull clears.|
|High · large down (12,154.94,−12.50,−7.71,−50)|Camera hits hand on index side at 17° error. Medium down also fails on little finger.|Reduce side roll to 4°.|
|High · medium up (12,83.32,−85.64,17.14,−50)|Tip hits thumb at 18.8° error on hand edge. All up sizes affected.|Start farther along edge, at 70% instead of 57% of facet.|
|High · all (0,−30,0,82,0)|Camera crosses entire 6 mm front header. Large up beam −16.26 also blocks lift-off.|Keep raised beam above −16 mm in Y.|
|High · small/medium at park|Shaft starts 3 mm beyond cradle stop. Rollers mask missing drive connection.|Extend shaft into stop and key it.|
|High · large at park|Outer ridge floats 1.44 mm beyond plate.|Extend plate locally past ridge.|
|Medium · all at park|Pivot and servo each have 1 mm mounting gaps, side panel 0.2 mm.|Specify pin, mounts and fasteners.|
|Medium · all poses|Taper blocks exact lens-to-tip ray 1.081–0.158 mm from target. Skin also blocks 8 draws, including large up pose 1894.|Track visible taper with calibrated offset and skip occluded points.|

## Calculated skin reach

Percent of exposed anatomical half including wrist. Back uses upward normals before flipping, front downward. Vertical faces split equally. A clear static pose counts regardless of visibility or escape.

|Size|Back 20° / 30°|Front 20° / 30°|30° excluding flat ends, back / front|
|---|---:|---:|---:|
|Small|80.4 / 88.4|81.6 / 88.7|92.0 / 92.3|
|Medium|81.5 / 89.0|82.6 / 89.4|92.9 / 93.4|
|Large|77.9 / 86.6|80.1 / 86.8|90.1 / 90.3|

Flat slab ends and tiny flat caps alone account for 3.9–4.3% of area. All fail angle. Rounded tips also face along Y, where lean cannot point. Beam travel ends at tip Y 124. Finger sides lose clearance to neighbors and camera, roots to the slab, edges to thumb, thumb to slab and lift, wrist to slab and arm. Regional percentages and first blockers are in results.json.

## Checks and limits

**Sourced inputs** come from A2, core, mach and the reach2 flip convention. The flip uses wrist height to raise the inverted hand and leaves the arm unchanged. Verify seating before treating the high-roll result as anatomical.

Independent convex sweeps cover translations and bound rotations between samples. Skin has no external exemptions. Rigid solids omit flex, tissue movement and optical focus.

|Evidence|Check|Result|
|---|---|---|
|Assumed inputs|Standoff from params, connection allowance, roll grid plus ideal|1 mm, 2.1 mm, 1°|
|Calculated|Palm-up slab clearance|13.8–18.8 mm|
|Calculated|24 strokes/session, flips at lift 82, park both ends|17,014 poses including midpoints, worst angle 27.83°|
|Calculated|Collisions, limit violations, loose parts at allowance|0 each. At exact contact small/medium cradles lose support for 12 poses/session.|
|Calculated|360 mm withdrawal every tenth pose plus park|1,709 clear even with camera fixed. Minimum finger/ridge gap 3.85 mm.|
|Calculated|15,713 additional clear drawing poses|43 catches with only nozzle removed. Raising the slide to at least 82 left 10 blocked pulls and 2 header strikes, all large up. Six failures persisted at 89.9.|
|Calculated|Hardware bounds|436.2 × 466 × 405 mm. Side, stop, phone assembly and forearm exceed nominal box.|
|Calculated|32,768 to 65,536 samples and alternate seed|≤0.21% relative change in total reach|

Eight tests passed including zero and isolated faults. Initial contact-boundary nonconvergence prevented JSON creation and caused two test errors. Linear programming resolved both.
