# Wrist reference geometry

[Official follower STEP at 141aea7](https://github.com/TheRobotStudio/SO-ARM100/blob/141aea7bcac2744d92998e30268c413202a56f96/STEP/SO101/Follower_Specific/Wrist_Roll_Follower_SO101.step) · [Onshape workbook](../docs/ONSHAPE_WORKBOOK.md)

Open Cascade inspection of the follower part found four paired partial cylindrical surfaces around the central axis. In this STEP frame the center is X = 0, Y = −0.218214 mm. The four axes have offsets of ±4.949747 mm in X and ±4.949747 mm in Y relative to that center. This gives a square of side 9.8995 mm and diagonal 14 mm. The smaller arcs have radius 1.6 mm and the larger arcs radius 3 mm. Each covers about 269°, so do not treat these as four complete bores.

**This is a registration check only.** The horn interface may already be occupied. Physical mounting availability, thread, usable depth and fastener selection are [UNVERIFIED — VERIFY BEFORE ORDERING].

## Check the match in Onshape

1. Import the pinned follower part and assembly separately. Identify the gripper components you intend to retain. Hide surrounding parts temporarily to expose the horn.
2. In the end view, project the four small arcs as construction geometry. Measure adjacent centers and a diagonal. If these differ from the figures above, check units, part revision and selected face.
3. Section through a diagonal and the roll axis. Identify the seating surface, occupied screws, opposite-side clearance and tool approach. Restore the surrounding parts and sweep the wrist.
4. Compare the physical horn and fittings before deriving a mounting sketch. Keep the overall assembly frame separate from this isolated part frame. Never transfer the file-origin offset directly into the robot TCP.
