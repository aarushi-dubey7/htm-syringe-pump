
// 5 ml henna pump. Sizes are in mm. z = 0 is the opening of the tip, the syringe stands on x = y = 0, and -y is the front.
// Add "1 Pump sizes" first, then the other features in order. Change a size there and every part follows.
// This file is written by feature.py from pump.py in the project's GitHub folder.

const SIZES = {
        "sod" : 13.6,
        "fth" : 2.5,
        "fw" : 26,
        "stem" : 10.2,
        "pdd" : 17,
        "pdt" : 2,
        "shaft" : 5,
        "rodc" : 0.15,
        "lift" : 40
    };

annotation { "Feature Type Name" : "1 Pump sizes" }
export const pumpSizes = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Syringe outside diameter" }
        isLength(definition.sod, { (millimeter) : [8, 13.6, 18] } as LengthBoundSpec);
        annotation { "Name" : "Syringe flange thickness" }
        isLength(definition.fth, { (millimeter) : [1, 2.5, 4] } as LengthBoundSpec);
        annotation { "Name" : "Syringe flange width, across the wings" }
        isLength(definition.fw, { (millimeter) : [18, 26, 30] } as LengthBoundSpec);
        annotation { "Name" : "Plunger stem width" }
        isLength(definition.stem, { (millimeter) : [5, 10.2, 14] } as LengthBoundSpec);
        annotation { "Name" : "Plunger end disc diameter" }
        isLength(definition.pdd, { (millimeter) : [8, 17, 20] } as LengthBoundSpec);
        annotation { "Name" : "Plunger end disc thickness" }
        isLength(definition.pdt, { (millimeter) : [0.8, 2, 4] } as LengthBoundSpec);
        annotation { "Name" : "Motor shaft diameter" }
        isLength(definition.shaft, { (millimeter) : [3, 5, 8] } as LengthBoundSpec);
        annotation { "Name" : "Sliding clearance, whole diameter" }
        isLength(definition.rodc, { (millimeter) : [0, 0.15, 0.6] } as LengthBoundSpec);
        annotation { "Name" : "Pusher height above empty (0 to 44)" }
        isLength(definition.lift, { (millimeter) : [0, 40, 44] } as LengthBoundSpec);
    }
    {
        for (var s in SIZES)
            setVariable(context, "pump_" ~ s.key, definition[s.key] / millimeter);
    });

function sizes(context is Context) returns map
{
    var p = {};
    for (var s in SIZES)
        p[s.key] = getVariable(context, "pump_" ~ s.key, s.value);
    return p;
}

// ---- shapes: each returns a description, and build() below makes it ----
function box(x0, x1, y0, y1, z0, z1, r) { return { "at" : vector(0, 0, z0), "n" : vector(0, 0, 1), "x" : vector(1, 0, 0), "h" : z1 - z0, "rect" : [x0, x1, y0, y1, r] }; }
function boxy(x0, x1, z0, z1, y0, y1, r) { return { "at" : vector(0, y1, 0), "n" : vector(0, -1, 0), "x" : vector(1, 0, 0), "h" : y1 - y0, "rect" : [x0, x1, z0, z1, r] }; }
function cylz(x, y, d, z0, z1) { return { "at" : vector(0, 0, z0), "n" : vector(0, 0, 1), "x" : vector(1, 0, 0), "h" : z1 - z0, "circle" : [x, y, d / 2] }; }
function cyly(x, z, d, y0, y1) { return { "at" : vector(0, y1, 0), "n" : vector(0, -1, 0), "x" : vector(1, 0, 0), "h" : y1 - y0, "circle" : [x, z, d / 2] }; }
function cylx(y, z, d, x0, x1) { return { "at" : vector(x0, 0, 0), "n" : vector(1, 0, 0), "x" : vector(0, 1, 0), "h" : x1 - x0, "circle" : [y, z, d / 2] }; }
function prismx(points, x0, x1) { return { "at" : vector(x0, 0, 0), "n" : vector(1, 0, 0), "x" : vector(0, 1, 0), "h" : x1 - x0, "points" : points }; }
function prismy(points, y0, y1) { return { "at" : vector(0, y1, 0), "n" : vector(0, -1, 0), "x" : vector(1, 0, 0), "h" : y1 - y0, "points" : points }; }
function rev(x, y, points) { return { "at" : vector(x, y, 0), "n" : vector(0, -1, 0), "x" : vector(1, 0, 0), "h" : 0, "points" : points }; }
function hexz(x, y, acrossFlats, z0, z1)
{
    var points = [];
    const r = acrossFlats / 2 / cos(30 * degree);
    for (var i = 0; i < 6; i += 1)
        points = append(points, [x + r * cos(i * 60 * degree), y + r * sin(i * 60 * degree)]);
    return { "at" : vector(0, 0, z0), "n" : vector(0, 0, 1), "x" : vector(1, 0, 0), "h" : z1 - z0, "points" : points };
}
function threadPoints(from, start, turns, to)
{
    var points = [[0, from], [2.45, from]];
    for (var i = 0; i < turns; i += 1)
        points = concatenateArrays([points, [[2.95, start + i + 0.42], [2.95, start + i + 0.58], [2.45, start + i + 1]]]);
    return concatenateArrays([points, [[2.45, to], [0, to]]]);
}

function mm2(a, b) { return vector(a, b) * millimeter; }

function shape(context is Context, id is Id, s is map)
{
    const flat = plane(s.at * millimeter, s.n, s.x);
    const sk = newSketchOnPlane(context, id + "sketch", { "sketchPlane" : flat });
    if (s.circle != undefined)
        skCircle(sk, "c", { "center" : mm2(s.circle[0], s.circle[1]), "radius" : s.circle[2] * millimeter });
    else if (s.rect != undefined)
    {
        const a = s.rect[0]; const b = s.rect[1]; const c = s.rect[2]; const d = s.rect[3]; const r = s.rect[4];
        if (r == 0)
            skRectangle(sk, "r", { "firstCorner" : mm2(a, c), "secondCorner" : mm2(b, d) });
        else
        {
            const k = r * (1 - sqrt(0.5));
            skLineSegment(sk, "l1", { "start" : mm2(a + r, c), "end" : mm2(b - r, c) });
            skArc(sk, "a1", { "start" : mm2(b - r, c), "mid" : mm2(b - k, c + k), "end" : mm2(b, c + r) });
            skLineSegment(sk, "l2", { "start" : mm2(b, c + r), "end" : mm2(b, d - r) });
            skArc(sk, "a2", { "start" : mm2(b, d - r), "mid" : mm2(b - k, d - k), "end" : mm2(b - r, d) });
            skLineSegment(sk, "l3", { "start" : mm2(b - r, d), "end" : mm2(a + r, d) });
            skArc(sk, "a3", { "start" : mm2(a + r, d), "mid" : mm2(a + k, d - k), "end" : mm2(a, d - r) });
            skLineSegment(sk, "l4", { "start" : mm2(a, d - r), "end" : mm2(a, c + r) });
            skArc(sk, "a4", { "start" : mm2(a, c + r), "mid" : mm2(a + k, c + k), "end" : mm2(a + r, c) });
        }
    }
    else
    {
        const n = size(s.points);
        for (var i = 0; i < n; i += 1)
        {
            const q = s.points[i];
            const t = s.points[(i + 1) % n];
            skLineSegment(sk, "p" ~ i, { "start" : mm2(q[0], q[1]), "end" : mm2(t[0], t[1]) });
        }
    }
    skSolve(sk);
    const region = qSketchRegion(id + "sketch");
    if (s.h == 0)
        opRevolve(context, id + "solid", { "entities" : region, "axis" : line(s.at * millimeter, vector(0, 0, 1)), "angleForward" : 360 * degree });
    else
        opExtrude(context, id + "solid", { "entities" : region, "direction" : s.n, "endBound" : BoundingType.BLIND, "endDepth" : s.h * millimeter });
    opDeleteBodies(context, id + "clean", { "entities" : qCreatedBy(id + "sketch", EntityType.BODY) });
}

// Makes one part: "+" steps are joined on, "-" steps are cut away, in the order written.
// look is [name, material name, density in kg/m3, [red, green, blue], opacity, description]
function build(context is Context, id is Id, look is array, lift, steps is array, tint is map) returns Query
{
    const all = qBodyType(qCreatedBy(id, EntityType.BODY), BodyType.SOLID);
    var i = 0;
    var group = 0;
    while (i < size(steps))
    {
        const sign = steps[i][0];
        const before = evaluateQuery(context, all);
        var made = [];
        while (i < size(steps) && steps[i][0] == sign)
        {
            shape(context, id + ("s" ~ i), steps[i][2]);
            made = append(made, qCreatedBy(id + ("s" ~ i) + "solid", EntityType.BODY));
            i += 1;
        }
        if (sign == "+" && size(before) + size(made) > 1)
            opBoolean(context, id + ("join" ~ group), { "tools" : qUnion(concatenateArrays([before, made])), "operationType" : BooleanOperationType.UNION });
        if (sign == "-")
            opBoolean(context, id + ("cut" ~ group), { "tools" : qUnion(made), "targets" : qUnion(before), "operationType" : BooleanOperationType.SUBTRACTION });
        group += 1;
    }
    if (lift != 0)
        opTransform(context, id + "lift", { "bodies" : all, "transform" : transform(vector(0, 0, lift) * millimeter) });
    dress(context, all, look);
    for (var t in tint)
        setProperty(context, { "entities" : qCreatedBy(id + ("s" ~ t.key) + "solid", EntityType.FACE), "propertyType" : PropertyType.APPEARANCE, "value" : color(t.value[0], t.value[1], t.value[2]) });
    return all;
}

function dress(context is Context, bodies is Query, look is array)
{
    setProperty(context, { "entities" : bodies, "propertyType" : PropertyType.NAME, "value" : look[0] });
    setProperty(context, { "entities" : bodies, "propertyType" : PropertyType.MATERIAL, "value" : material(look[1], look[2] * kilogram / meter ^ 3) });
    setProperty(context, { "entities" : bodies, "propertyType" : PropertyType.APPEARANCE, "value" : color(look[3][0], look[3][1], look[3][2], look[4]) });
    setProperty(context, { "entities" : bodies, "propertyType" : PropertyType.DESCRIPTION, "value" : look[5] });
}

// Copies a screw, nut or washer to each place: [name, [x, y, z] under its head, the way its head points]
function place(context is Context, id is Id, source is Query, look is array, places is array)
{
    var i = 0;
    for (var q in places)
    {
        const up = vector(q[2]);
        const side = abs(up[0]) > 0.5 || abs(up[1]) > 0.5 ? vector(0, 0, 1) : vector(1, 0, 0);
        const spot = id + ("copy" ~ i);
        opPattern(context, spot, { "entities" : source, "transforms" : [toWorld(coordSystem(vector(q[1]) * millimeter, side, up))], "instanceNames" : ["1"] });
        var named = look;
        named[0] = q[0];
        dress(context, qCreatedBy(spot, EntityType.BODY), named);
        i += 1;
    }
    opDeleteBodies(context, id + "source", { "entities" : source });
}

annotation { "Feature Type Name" : "2 Printed holder" }
export const make_holder = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
    }
    {
        const p = sizes(context);
        build(context, id + "part", ["Printed holder", "PETG", 970, [0.9137, 0.8941, 0.8471], 1, "Print in PETG, 5 walls, 40% infill"], 0, [
            ["+", "back", boxy(-24, 56, 56, 192, 26.5, 31.5, 4)],
            ["-", "window_left", boxy(-12, 10, 110, 168, 26.4, 31.6, 4)],
            ["-", "window_right", boxy(19, 47, 116, 170, 26.4, 31.6, 4)],
            // The motor hangs under this shelf.
            ["+", "motor_shelf", box(11, 55, -22, 29.5, 71, 78, 3)],
            // The syringe's flange rests here. The slot is open at the front so the syringe slides out.
            ["+", "syringe_shelf", box(-24, 14, -13, 29.5, 91, 97, 3)],
            ["+", "lip_post", box(((p.fw / 2) + 0.4), 16.6, -7, 7, 91, ((97 + p.fth) + 3.5), 0)],
            ["+", "lip", box(9, 16.6, -7, 7, ((97 + p.fth) + 0.25), ((97 + p.fth) + 3.5), 0)],
            // The bearing in this shelf takes the push of the screw, so the motor does not have to.
            ["+", "top_shelf", box(8, 58, -13, 29.5, 180, 189.6, 2)],
            ["+", "spring_floor_1", box(8, 20.4, -13, 29.5, 174.5, 180.5, 0)],
            ["+", "spring_floor_2", box(45.6, 58, -13, 29.5, 174.5, 180.5, 0)],
            ["+", "switch_pad", box(22, 44, -17, -9, 177, 189.6, 0)],
            ["+", "switch_pad_slope", prismx([[-4.5, 180.5], [-9.1, 180.5], [-9.1, 177]], 22, 44)],
            // Ribs stiffen the shelves where printed layers could split.
            ["+", "rib1", prismx([[27, 175], [15, 175], [27, 164]], 8, 11)],
            ["+", "rib2", prismx([[27, 175], [15, 175], [27, 164]], 53, 56)],
            ["+", "rib3", prismx([[27, 78], [15, 78], [27, 90]], 11, 13.7)],
            ["+", "rib4", prismx([[27, 78], [15, 78], [27, 90]], 52.3, 55)],
            ["+", "rib5", prismx([[27, 91], [15, 91], [27, 79]], -24, -20.5)],
            ["+", "rib6", prismx([[27, 91], [15, 91], [27, 79]], 9.5, 13)],
            ["-", "motor_hole", cylz(33, 0, 23, 70.9, 78.1)],
            ["-", "motor_m3_1", cylz(17.5, -15.5, 3.4, 70.9, 78.1)],
            ["-", "motor_m3_2", cylz(17.5, 15.5, 3.4, 70.9, 78.1)],
            ["-", "motor_m3_3", cylz(48.5, -15.5, 3.4, 70.9, 78.1)],
            ["-", "motor_m3_4", cylz(48.5, 15.5, 3.4, 70.9, 78.1)],
            ["-", "barrel_hole", cylz(0, 0, (p.sod + 0.8), 90.9, 97.1)],
            ["-", "barrel_slot", box(((-(p.sod + 0.8)) / 2), ((p.sod + 0.8) / 2), -14, 0, 90.9, 97.1, 0)],
            ["-", "clamp_m3", cylz(-18.5, 0, 3.4, 90.9, 97.1)],
            ["-", "clamp_m3_nut", hexz(-18.5, 0, 5.8, 90.9, 93.6)],
            // The bearing drops in from above and sits on a 3 mm ledge.
            ["-", "bearing_seat", cylz(33, 0, 22.1, 183, 189.7)],
            ["-", "nut_hole", cylz(33, 0, 18, 176.9, 183.1)],
            ["-", "spring_way_1", box(7.9, 20.4, -17.1, 13, 180.4, 189.7, 0)],
            ["-", "spring_way_2", box(45.6, 58.1, -17.1, 13, 180.4, 189.7, 0)],
            ["-", "limit_m3_1", cylz(12.8, 0, 3.4, 174.4, 180.5)],
            ["-", "limit_m3_nut_1", hexz(12.8, 0, 5.8, 174.4, 178)],
            ["-", "limit_m3_2", cylz(53.2, 0, 3.4, 174.4, 180.5)],
            ["-", "limit_m3_nut_2", hexz(53.2, 0, 5.8, 174.4, 178)],
            ["-", "switch_m2_1", cyly(28.25, 181.4, 1.7, -17.1, -11)],
            ["-", "switch_m2_2", cyly(37.75, 181.4, 1.7, -17.1, -11)],
            ["-", "rod_low_1", cylz(24, 18, (6 + p.rodc), 73, 78.1)],
            ["-", "rod_top_1", cylz(24, 18, (6 + p.rodc), 179.9, 189.7)],
            ["-", "rod_low_2", cylz(42, 18, (6 + p.rodc), 73, 78.1)],
            ["-", "rod_top_2", cylz(42, 18, (6 + p.rodc), 179.9, 189.7)],
            ["-", "rod_stop_m2_1", cylz(28.9, 18, 1.7, 184, 189.7)],
            ["-", "rod_stop_m2_2", cylz(37.1, 18, 1.7, 184, 189.7)],
            ["-", "clip_m3_1", cyly(-5, 63, 3.4, 26.4, 31.6)],
            ["-", "clip_head_1", cyly(-5, 63, 6.4, 28.3, 31.6)],
            ["-", "clip_m3_2", cyly(5, 63, 3.4, 26.4, 31.6)],
            ["-", "clip_head_2", cyly(5, 63, 6.4, 28.3, 31.6)],
            ["-", "mount_m3_1", cyly(-19, 66, 3.4, 26.4, 31.6)],
            ["-", "mount_m3_2", cyly(-19, 184, 3.4, 26.4, 31.6)],
            ["-", "mount_m3_3", cyly(50.5, 104, 3.4, 26.4, 31.6)],
            ["-", "mount_m3_4", cyly(50.5, 160, 3.4, 26.4, 31.6)],
            // These two screw heads sit flush, because the pusher passes in front of them.
            ["-", "mount_head_1", cyly(50.5, 104, 6.5, 26.4, 29.5)],
            ["-", "mount_head_2", cyly(50.5, 160, 6.5, 26.4, 29.5)]
        ], {});
    });

annotation { "Feature Type Name" : "3 Printed pusher" }
export const make_pusher = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
    }
    {
        const p = sizes(context);
        build(context, id + "part", ["Printed pusher", "PETG", 970, [0.1843, 0.498, 0.7686], 1, "Print in PETG, 5 walls, 40% infill"], p.lift, [
            ["+", "arm", box(-11.5, 50, -11, 11, 106, 123, 3)],
            // Long bores for the two sliding bearings keep the pusher from tilting.
            ["+", "arm_back", box(16, 50, 0, 25.7, 84, 123, 3)],
            ["-", "arm_back_trim", box(15.9, 50.1, -0.1, 10.7, 83.9, 106, 0)],
            ["-", "bearing_1", cylz(24, 18, 12.1, 88, 123.1)],
            ["-", "rod_way_1", cylz(24, 18, 8, 83.9, 88.1)],
            ["-", "bearing_2", cylz(42, 18, 12.1, 88, 123.1)],
            ["-", "rod_way_2", cylz(42, 18, 8, 83.9, 88.1)],
            // The round end of the plunger slides into this slot from the front.
            ["-", "disc_slot", cylz(0, 0, (p.pdd + 1), 110, (111 + p.pdt))],
            ["-", "disc_way", box(((-(p.pdd + 1)) / 2), ((p.pdd + 1) / 2), -12, 0, 110, (111 + p.pdt), 0)],
            ["-", "stem_slot", cylz(0, 0, (p.stem + 1.4), 105.9, 110.1)],
            ["-", "stem_way", box(((-(p.stem + 1.4)) / 2), ((p.stem + 1.4) / 2), -12, 0, 105.9, 110.1, 0)],
            ["-", "knob_m3", cylz(0, 0, 3.4, 112, 123.1)],
            ["-", "knob_m3_nut", hexz(0, 0, 5.8, 112, ((111 + p.pdt) + 2.7))],
            ["-", "screw_way", cylz(33, 0, 6.8, 105.9, 123.1)],
            // The top nut pushes the plunger down. The spring and lower nut take up the play, so pulling back starts at once.
            ["-", "top_m6_nut", hexz(33, 0, 10.2, 117.8, 123.1)],
            ["-", "low_m6_nut", hexz(33, 0, 10.3, 105.9, 114.8)],
            ["-", "bearing_stop_m2_1", cylz(31.5, 20.6, 1.7, 117.5, 123.1)],
            ["-", "bearing_stop_m2_2", cylz(34.5, 15.4, 1.7, 117.5, 123.1)]
        ], {});
    });

annotation { "Feature Type Name" : "4 Printed syringe clip" }
export const make_clip = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
    }
    {
        const p = sizes(context);
        build(context, id + "part", ["Printed syringe clip", "PETG", 970, [0.8784, 0.6275, 0.1882], 1, "Print in PETG, 5 walls, 40% infill"], 0, [
            // A separate piece printed lying flat, so its two arms bend along the layers and do not split.
            ["+", "ring", cylz(0, 0, (p.sod + 5), 58, 68)],
            ["+", "neck", box(-4, 4, 7, 21, 58, 68, 0)],
            ["+", "foot", box(-9, 9, 20, 26.5, 58, 68, 0)],
            ["-", "bore", cylz(0, 0, (p.sod + 0.2), 57.9, 68.1)],
            ["-", "mouth", box(-12, 12, -14, -2.3, 57.9, 68.1, 0)],
            ["-", "m3_1", cyly(-5, 63, 2.6, 19.9, 26.6)],
            ["-", "m3_2", cyly(5, 63, 2.6, 19.9, 26.6)]
        ], {});
    });

annotation { "Feature Type Name" : "5 Printed flange clamp" }
export const make_clamp = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
    }
    {
        const p = sizes(context);
        build(context, id + "part", ["Printed flange clamp", "PETG", 970, [0.8784, 0.6275, 0.1882], 1, "Print in PETG, 5 walls, 40% infill"], 0, [
            ["+", "bar", box(-24, -8.8, -5, 5, (97 + p.fth), 104, 1.5)],
            ["+", "heel", box(-24, -21.5, -5, 5, 97, ((97 + p.fth) + 0.1), 0)],
            ["-", "m3", cylz(-18.5, 0, 3.4, 96.9, 104.1)]
        ], {});
    });

annotation { "Feature Type Name" : "6 Printed clamp knob" }
export const make_knob_clamp = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
    }
    {
        const p = sizes(context);
        build(context, id + "part", ["Printed clamp knob", "PETG", 970, [0.1451, 0.1569, 0.1686], 1, "Print in PETG, 5 walls, 40% infill"], 0, [
            ["+", "grip", cylz(-18.5, 0, 13, 104, 111)],
            ["-", "groove_1", cylz(-11.5, 0, 2.4, 103.9, 111.1)],
            ["-", "groove_2", cylz(-12.4378, 3.5, 2.4, 103.9, 111.1)],
            ["-", "groove_3", cylz(-15, 6.0622, 2.4, 103.9, 111.1)],
            ["-", "groove_4", cylz(-18.5, 7, 2.4, 103.9, 111.1)],
            ["-", "groove_5", cylz(-22, 6.0622, 2.4, 103.9, 111.1)],
            ["-", "groove_6", cylz(-24.5622, 3.5, 2.4, 103.9, 111.1)],
            ["-", "groove_7", cylz(-25.5, 0, 2.4, 103.9, 111.1)],
            ["-", "groove_8", cylz(-24.5622, -3.5, 2.4, 103.9, 111.1)],
            ["-", "groove_9", cylz(-22, -6.0622, 2.4, 103.9, 111.1)],
            ["-", "groove_10", cylz(-18.5, -7, 2.4, 103.9, 111.1)],
            ["-", "groove_11", cylz(-15, -6.0622, 2.4, 103.9, 111.1)],
            ["-", "groove_12", cylz(-12.4378, -3.5, 2.4, 103.9, 111.1)],
            ["-", "m3", cylz(-18.5, 0, 3.2, 103.9, 111.1)],
            ["-", "m3_head", cylz(-18.5, 0, 5.9, 108, 111.1)]
        ], {});
    });

annotation { "Feature Type Name" : "7 Printed pusher knob" }
export const make_knob_pusher = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
    }
    {
        const p = sizes(context);
        build(context, id + "part", ["Printed pusher knob", "PETG", 970, [0.1451, 0.1569, 0.1686], 1, "Print in PETG, 5 walls, 40% infill"], p.lift, [
            ["+", "grip", cylz(0, 0, 13, 125, 132)],
            ["-", "groove_1", cylz(7, 0, 2.4, 124.9, 132.1)],
            ["-", "groove_2", cylz(6.0622, 3.5, 2.4, 124.9, 132.1)],
            ["-", "groove_3", cylz(3.5, 6.0622, 2.4, 124.9, 132.1)],
            ["-", "groove_4", cylz(0, 7, 2.4, 124.9, 132.1)],
            ["-", "groove_5", cylz(-3.5, 6.0622, 2.4, 124.9, 132.1)],
            ["-", "groove_6", cylz(-6.0622, 3.5, 2.4, 124.9, 132.1)],
            ["-", "groove_7", cylz(-7, 0, 2.4, 124.9, 132.1)],
            ["-", "groove_8", cylz(-6.0622, -3.5, 2.4, 124.9, 132.1)],
            ["-", "groove_9", cylz(-3.5, -6.0622, 2.4, 124.9, 132.1)],
            ["-", "groove_10", cylz(0, -7, 2.4, 124.9, 132.1)],
            ["-", "groove_11", cylz(3.5, -6.0622, 2.4, 124.9, 132.1)],
            ["-", "groove_12", cylz(6.0622, -3.5, 2.4, 124.9, 132.1)],
            ["-", "m3", cylz(0, 0, 3.2, 124.9, 132.1)],
            ["-", "m3_head", cylz(0, 0, 5.9, 128, 132.1)]
        ], {});
    });

annotation { "Feature Type Name" : "8 Printed bearing sleeve" }
export const make_sleeve = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
    }
    {
        const p = sizes(context);
        build(context, id + "part", ["Printed bearing sleeve", "PETG", 970, [0.1843, 0.498, 0.7686], 1, "Print in PETG, 5 walls, 40% infill"], 0, [
            ["+", "tube", cylz(33, 0, 7.95, 183.1, 189.9)],
            ["-", "bore", cylz(33, 0, 6.15, 183, 190)]
        ], {});
    });

annotation { "Feature Type Name" : "9 Printed push limiter plate" }
export const make_limit_plate = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
    }
    {
        const p = sizes(context);
        build(context, id + "part", ["Printed push limiter plate", "PETG", 970, [0.8784, 0.6275, 0.1882], 1, "Print in PETG, 5 walls, 40% infill"], 0, [
            // Two springs hold this plate down on the bearing. If the tip blocks, the screw lifts it and the switch opens.
            ["+", "half_1", prismy([[33, 190], [45.8, 190], [46.2, 189.6], [46.2, 181.2], [58, 181.2], [58, 184.2], [48.9, 184.2], [48.9, 196], [33, 196]], -12.5, 12.5)],
            ["+", "half_2", prismy([[33, 190], [20.2, 190], [19.8, 189.6], [19.8, 181.2], [8, 181.2], [8, 184.2], [17.1, 184.2], [17.1, 196], [33, 196]], -12.5, 12.5)],
            ["+", "nose", box(26, 40, -24, -12.4, 193, 196, 0)],
            ["-", "nut_hole", cylz(33, 0, 18.6, 189.9, 196.1)],
            // The small screw slides along this slot until it sits over the button of the switch.
            ["-", "m2_slot", box(28.5, 37.5, -21.3, -19.1, 192.9, 196.1, 0)],
            ["-", "m3_1", box(10.6, 15, -1.8, 1.8, 181.1, 184.3, 1.7)],
            ["-", "m3_2", box(51, 55.4, -1.8, 1.8, 181.1, 184.3, 1.7)]
        ], {});
    });

annotation { "Feature Type Name" : "10 Syringe and tip" }
export const make_syringe_group = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
    }
    {
        const p = sizes(context);
        build(context, id + "barrel", ["5 ml syringe barrel", "Polypropylene", 905, [0.8941, 0.9333, 0.949], 0.35, "5 ml luer lock syringe, 12 mm bore. Measure yours, brands differ. New one for each person"], 0, [
            ["+", "barrel", rev(0, 0, [[1.1, 26], [2, 26], [2.1, 33.2], [4.95, 33.2], [4.95, 27], [6.1, 27], [6.1, 35], [(p.sod / 2), 35], [(p.sod / 2), 97], [((p.sod / 2) + 1.2), 97], [((p.sod / 2) + 1.2), (97 + p.fth)], [6.03, (97 + p.fth)], [6.03, 37], [1.1, 37]])],
            ["+", "flange", box(((-p.fw) / 2), (p.fw / 2), -7.5, 7.5, 97, (97 + p.fth), 5)],
            ["-", "bore", cylz(0, 0, 12.06, 96, ((97 + p.fth) + 0.1))]
        ], {});
        build(context, id + "marks", ["Syringe scale", "ABS", 1050, [0.1137, 0.1216, 0.1294], 1, "Printed on the syringe"], 0, [
            ["+", "mark_0", box(-3.6, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 37, 37.3, 0)],
            ["+", "mark_1", box(-2, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 38.751, 39.051, 0)],
            ["+", "mark_2", box(-2, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 40.502, 40.802, 0)],
            ["+", "mark_3", box(-2, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 42.253, 42.553, 0)],
            ["+", "mark_4", box(-2, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 44.004, 44.304, 0)],
            ["+", "mark_5", box(-3.6, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 45.755, 46.055, 0)],
            ["+", "mark_6", box(-2, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 47.506, 47.806, 0)],
            ["+", "mark_7", box(-2, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 49.257, 49.557, 0)],
            ["+", "mark_8", box(-2, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 51.008, 51.308, 0)],
            ["+", "mark_9", box(-2, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 52.759, 53.059, 0)],
            ["+", "mark_10", box(-3.6, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 54.51, 54.81, 0)],
            ["+", "mark_11", box(-2, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 56.261, 56.561, 0)],
            ["+", "mark_12", box(-2, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 58.012, 58.312, 0)],
            ["+", "mark_13", box(-2, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 59.763, 60.063, 0)],
            ["+", "mark_14", box(-2, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 61.514, 61.814, 0)],
            ["+", "mark_15", box(-3.6, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 63.265, 63.565, 0)],
            ["+", "mark_16", box(-2, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 65.016, 65.316, 0)],
            ["+", "mark_17", box(-2, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 66.767, 67.067, 0)],
            ["+", "mark_18", box(-2, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 68.518, 68.818, 0)],
            ["+", "mark_19", box(-2, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 70.269, 70.569, 0)],
            ["+", "mark_20", box(-3.6, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 72.02, 72.32, 0)],
            ["+", "mark_21", box(-2, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 73.771, 74.071, 0)],
            ["+", "mark_22", box(-2, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 75.522, 75.822, 0)],
            ["+", "mark_23", box(-2, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 77.273, 77.573, 0)],
            ["+", "mark_24", box(-2, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 79.024, 79.324, 0)],
            ["+", "mark_25", box(-3.6, 0, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 80.775, 81.075, 0)],
            ["+", "line", box(-0.15, 0.15, (-((p.sod / 2) + 0.05)), (-((p.sod / 2) - 0.9)), 37, 81.075, 0)],
            ["-", "inside", cylz(0, 0, p.sod, 36, 97.1)]
        ], {});
        build(context, id + "tip", ["Tapered tip", "Polypropylene", 905, [0.8157, 0.3765, 0.2275], 0.75, "Tapered plastic dispensing tip, 0.5 mm opening, 32 mm, luer lock. New one for each person"], 0, [
            ["+", "tip", rev(0, 0, [[0.25, 0], [0.7, 0], [3.4, 26], [4.6, 27], [4.6, 33], [2.15, 33], [2.05, 25.8]])]
        ], {});
        build(context, id + "plunger", ["Syringe plunger", "Polypropylene", 905, [0.9451, 0.9569, 0.9608], 1, "Comes with the syringe"], p.lift, [
            ["+", "rib_a", box(-5, 5, -0.8, 0.8, 42, 110.1, 0)],
            ["+", "rib_b", box(-0.8, 0.8, -5, 5, 42, 110.1, 0)],
            ["+", "foot", cylz(0, 0, 11, 42, 43.5)],
            ["+", "end_disc", cylz(0, 0, p.pdd, 110, (110 + p.pdt))]
        ], {});
        build(context, id + "rubber", ["Rubber end of the plunger", "Nitrile rubber", 1200, [0.1451, 0.1569, 0.1686], 1, "Comes with the syringe"], p.lift, [
            ["+", "rubber", rev(0, 0, [[0, 37], [4.6, 37.9], [6, 38.3], [6, 39.3], [5.5, 39.6], [5.5, 40.4], [6, 40.7], [6, 42], [0, 42]])]
        ], {});
        build(context, id + "henna", ["Henna in the syringe", "Henna paste", 1150, [0.4196, 0.2471, 0.0941], 1, "Henna in the syringe"], 0, [
            ["+", "henna", cylz(0, 0, 11.9, 37, 37 + max(p.lift, 0.5))]
        ], {});
        build(context, id + "henna_tip", ["Henna in the tip", "Henna paste", 1150, [0.4196, 0.2471, 0.0941], 1, "Henna in the tip"], 0, [
            ["+", "henna", rev(0, 0, [[0, 5], [0.58, 5], [2, 25.8], [1.05, 26], [1.05, 37], [0, 37]])]
        ], {});
        build(context, id + "henna_end", ["Henna at the opening", "Henna paste", 1150, [0.4196, 0.2471, 0.0941], 1, "Henna at the opening"], 0, [
            ["+", "henna", rev(0, 0, [[0, 0], [0.2, 0], [0.56, 5], [0, 5]])]
        ], {});
    });

annotation { "Feature Type Name" : "11 Motor, screw and bearings" }
export const make_motor_group = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
    }
    {
        const p = sizes(context);
        build(context, id + "motor", ["Motor (NEMA 17)", "Motor iron and copper", 4300, [0.1216, 0.1294, 0.1373], 1, "NEMA 17 stepper motor, 42 x 42 x 23 mm, 17 N·cm, 5 mm shaft"], 0, [
            ["+", "core", box(11.85, 54.15, -21.15, 21.15, 55, 64, 4)],
            ["-", "way", cylz(33, 0, (p.shaft + 0.2), 54.9, 64.1)]
        ], {});
        build(context, id + "motor_caps", ["Motor end caps and shaft", "6061-T6", 2700, [0.7882, 0.8078, 0.8235], 1, "Part of the motor"], 0, [
            ["+", "top_cap", box(11.85, 54.15, -21.15, 21.15, 64, 71, 4)],
            ["+", "low_cap", box(11.85, 54.15, -21.15, 21.15, 48, 55, 4)],
            ["+", "pilot", cylz(33, 0, 22, 70.9, 73)],
            ["+", "shaft", cylz(33, 0, p.shaft, 48.5, 91)],
            ["-", "flat", box(35, 36, -3, 3, 74, 91.1, 0)],
            ["-", "m3_1", cylz(17.5, -15.5, 2.6, 68, 71.1)],
            ["-", "bolt_1", cylz(17.5, -15.5, 5.4, 47.9, 50)],
            ["-", "m3_2", cylz(17.5, 15.5, 2.6, 68, 71.1)],
            ["-", "bolt_2", cylz(17.5, 15.5, 5.4, 47.9, 50)],
            ["-", "m3_3", cylz(48.5, -15.5, 2.6, 68, 71.1)],
            ["-", "bolt_3", cylz(48.5, -15.5, 5.4, 47.9, 50)],
            ["-", "m3_4", cylz(48.5, 15.5, 2.6, 68, 71.1)],
            ["-", "bolt_4", cylz(48.5, 15.5, 5.4, 47.9, 50)],
            ["-", "low_recess", cylz(33, 0, 10, 47.9, 49.5)],
            ["-", "link", box(11, 55, -22, 22, 55, 64, 0)],
            ["+", "spindle", cylz(33, 0, p.shaft, 54.9, 64.1)]
        ], {});
        build(context, id + "plug", ["Motor plug", "ABS", 1050, [0.9333, 0.9176, 0.8784], 1, "Part of the motor"], 0, [
            // Turn the motor so its plug faces the back. The laser arm wraps round the front and right side.
            ["+", "plug", box(25, 41, 21.1, 26, 49, 55, 0)],
            ["-", "socket", box(26, 40, 22.5, 26.1, 50, 54, 0)]
        ], {});
        build(context, id + "coupler_low", ["Jaw coupling, motor half", "6061-T6", 2700, [0.7882, 0.8078, 0.8235], 1, "5 mm to 6 mm jaw (plum) coupling with a rubber star, 20 mm wide, 25 mm long. Its halves can slide apart a little, so lifting the screw does not pull on the motor"], 0, [
            ["+", "hub", cylz(33, 0, 20, 78.5, 86.5)],
            ["+", "jaw_1", cylz(39.9, 0, 5.4, 86.4, 94.5)],
            ["+", "jaw_2", cylz(29.55, 5.9756, 5.4, 86.4, 94.5)],
            ["+", "jaw_3", cylz(29.55, -5.9756, 5.4, 86.4, 94.5)],
            ["-", "bore", cylz(33, 0, (p.shaft + 0.05), 78.4, 86.6)],
            ["-", "set_screw", cyly(33, 82.5, 3, -10.1, 0)]
        ], {});
        build(context, id + "coupler_up", ["Jaw coupling, screw half", "6061-T6", 2700, [0.7882, 0.8078, 0.8235], 1, "5 mm to 6 mm jaw (plum) coupling with a rubber star, 20 mm wide, 25 mm long. Its halves can slide apart a little, so lifting the screw does not pull on the motor"], 0, [
            ["+", "hub", cylz(33, 0, 20, 95.5, 103.5)],
            ["+", "jaw_1", cylz(36.45, 5.9756, 5.4, 87.5, 95.6)],
            ["+", "jaw_2", cylz(26.1, 0, 5.4, 87.5, 95.6)],
            ["+", "jaw_3", cylz(36.45, -5.9756, 5.4, 87.5, 95.6)],
            ["-", "bore", cylz(33, 0, 6.05, 95.4, 103.6)],
            ["-", "set_screw", cyly(33, 99.5, 3, -10.1, 0)]
        ], {});
        build(context, id + "star", ["Rubber star of the coupling", "Nitrile rubber", 1200, [0.7608, 0.2314, 0.1804], 1, "Part of the jaw coupling"], 0, [
            ["+", "ring", cylz(33, 0, 8.3, 87.5, 94.5)],
            ["+", "pad_1a", cylz(37.0703, 2.35, 1.45, 87.5, 94.5)],
            ["+", "pad_1b", cylz(38.0229, 2.9, 1.45, 87.5, 94.5)],
            ["+", "pad_1c", cylz(38.9756, 3.45, 1.45, 87.5, 94.5)],
            ["+", "pad_2a", cylz(33, 4.7, 1.45, 87.5, 94.5)],
            ["+", "pad_2b", cylz(33, 5.8, 1.45, 87.5, 94.5)],
            ["+", "pad_2c", cylz(33, 6.9, 1.45, 87.5, 94.5)],
            ["+", "pad_3a", cylz(28.9297, 2.35, 1.45, 87.5, 94.5)],
            ["+", "pad_3b", cylz(27.9771, 2.9, 1.45, 87.5, 94.5)],
            ["+", "pad_3c", cylz(27.0244, 3.45, 1.45, 87.5, 94.5)],
            ["+", "pad_4a", cylz(28.9297, -2.35, 1.45, 87.5, 94.5)],
            ["+", "pad_4b", cylz(27.9771, -2.9, 1.45, 87.5, 94.5)],
            ["+", "pad_4c", cylz(27.0244, -3.45, 1.45, 87.5, 94.5)],
            ["+", "pad_5a", cylz(33, -4.7, 1.45, 87.5, 94.5)],
            ["+", "pad_5b", cylz(33, -5.8, 1.45, 87.5, 94.5)],
            ["+", "pad_5c", cylz(33, -6.9, 1.45, 87.5, 94.5)],
            ["+", "pad_6a", cylz(37.0703, -2.35, 1.45, 87.5, 94.5)],
            ["+", "pad_6b", cylz(38.0229, -2.9, 1.45, 87.5, 94.5)],
            ["+", "pad_6c", cylz(38.9756, -3.45, 1.45, 87.5, 94.5)],
            ["-", "hole", cylz(33, 0, 7.2, 87.4, 94.6)]
        ], {});
        build(context, id + "screw", ["M6 lead screw", "1018 steel", 7870, [0.7843, 0.6902, 0.4157], 1, "M6 x 1.0 threaded rod, or the M6 bolt on hand with its head and damaged tip cut off, 108 mm"], 0, [
            ["+", "rod", rev(33, 0, threadPoints(95.5, 96, 107, 203.5))]
        ], {});
        build(context, id + "nut_top", ["M6 nut", "1018 steel", 7870, [0.7255, 0.7529, 0.7725], 1, "M6 x 1.0 hex nut (on hand)"], p.lift, [
            ["+", "nut", hexz(33, 0, 9.9, 117.8, 122.8)],
            ["-", "bore", cylz(33, 0, 6.1, 117.7, 122.9)],
            ["-", "bevel_low", rev(33, 0, [[4.9, 117.79], [6.4, 117.79], [6.4, 118.6]])],
            ["-", "bevel_top", rev(33, 0, [[4.9, 122.81], [6.4, 122.81], [6.4, 122]])]
        ], {});
        build(context, id + "nut_low", ["M6 nut", "1018 steel", 7870, [0.7255, 0.7529, 0.7725], 1, "M6 x 1.0 hex nut (on hand)"], p.lift, [
            ["+", "nut", hexz(33, 0, 9.9, 106, 111)],
            ["-", "bore", cylz(33, 0, 6.1, 105.9, 111.1)],
            ["-", "bevel_low", rev(33, 0, [[4.9, 105.99], [6.4, 105.99], [6.4, 106.8]])],
            ["-", "bevel_top", rev(33, 0, [[4.9, 111.01], [6.4, 111.01], [6.4, 110.2]])]
        ], {});
        build(context, id + "lock_1", ["M6 nut", "1018 steel", 7870, [0.7255, 0.7529, 0.7725], 1, "M6 x 1.0 hex nut (on hand)"], 0, [
            ["+", "nut", hexz(33, 0, 9.9, 171.4, 176.4)],
            ["-", "bore", cylz(33, 0, 6.1, 171.3, 176.5)],
            ["-", "bevel_low", rev(33, 0, [[4.9, 171.39], [6.4, 171.39], [6.4, 172.2]])],
            ["-", "bevel_top", rev(33, 0, [[4.9, 176.41], [6.4, 176.41], [6.4, 175.6]])]
        ], {});
        build(context, id + "lock_2", ["M6 nut", "1018 steel", 7870, [0.7255, 0.7529, 0.7725], 1, "M6 x 1.0 hex nut (on hand)"], 0, [
            ["+", "nut", hexz(33, 0, 9.9, 176.4, 181.4)],
            ["-", "bore", cylz(33, 0, 6.1, 176.3, 181.5)],
            ["-", "bevel_low", rev(33, 0, [[4.9, 176.39], [6.4, 176.39], [6.4, 177.2]])],
            ["-", "bevel_top", rev(33, 0, [[4.9, 181.41], [6.4, 181.41], [6.4, 180.6]])]
        ], {});
        build(context, id + "lock_3", ["M6 nut", "1018 steel", 7870, [0.7255, 0.7529, 0.7725], 1, "M6 x 1.0 hex nut (on hand)"], 0, [
            ["+", "nut", hexz(33, 0, 9.9, 191.6, 196.6)],
            ["-", "bore", cylz(33, 0, 6.1, 191.5, 196.7)],
            ["-", "bevel_low", rev(33, 0, [[4.9, 191.59], [6.4, 191.59], [6.4, 192.4]])],
            ["-", "bevel_top", rev(33, 0, [[4.9, 196.61], [6.4, 196.61], [6.4, 195.8]])]
        ], {});
        build(context, id + "lock_4", ["M6 nut", "1018 steel", 7870, [0.7255, 0.7529, 0.7725], 1, "M6 x 1.0 hex nut (on hand)"], 0, [
            ["+", "nut", hexz(33, 0, 9.9, 196.6, 201.6)],
            ["-", "bore", cylz(33, 0, 6.1, 196.5, 201.7)],
            ["-", "bevel_low", rev(33, 0, [[4.9, 196.59], [6.4, 196.59], [6.4, 197.4]])],
            ["-", "bevel_top", rev(33, 0, [[4.9, 201.61], [6.4, 201.61], [6.4, 200.8]])]
        ], {});
        build(context, id + "washer_low", ["M6 flat washer", "1018 steel", 7870, [0.7255, 0.7529, 0.7725], 1, "M6 flat washer (on hand)"], 0, [
            ["+", "washer", cylz(33, 0, 12, 181.4, 183)],
            ["-", "bore", cylz(33, 0, 6.4, 181.3, 183.1)]
        ], {});
        build(context, id + "washer_top", ["M6 flat washer", "1018 steel", 7870, [0.7255, 0.7529, 0.7725], 1, "M6 flat washer (on hand)"], 0, [
            ["+", "washer", cylz(33, 0, 12, 190, 191.6)],
            ["-", "bore", cylz(33, 0, 6.4, 189.9, 191.7)]
        ], {});
        build(context, id + "spring", ["Spring that takes up the play", "304 stainless", 7930, [0.6039, 0.6353, 0.6588], 1, "Small compression spring, 10 mm outside, about 20 N when squeezed to 3.8 mm"], p.lift, [
            ["+", "coil_1", rev(33, 0, [[4.9, 111.5], [4.7536, 111.8536], [4.4, 112], [4.0464, 111.8536], [3.9, 111.5], [4.0464, 111.1464], [4.4, 111], [4.7536, 111.1464]])],
            ["+", "coil_2", rev(33, 0, [[4.9, 112.9], [4.7536, 113.2536], [4.4, 113.4], [4.0464, 113.2536], [3.9, 112.9], [4.0464, 112.5464], [4.4, 112.4], [4.7536, 112.5464]])],
            ["+", "coil_3", rev(33, 0, [[4.9, 114.3], [4.7536, 114.6536], [4.4, 114.8], [4.0464, 114.6536], [3.9, 114.3], [4.0464, 113.9464], [4.4, 113.8], [4.7536, 113.9464]])],
            ["+", "core", rev(33, 0, [[4.3, 111.5], [4.5, 111.5], [4.5, 114.3], [4.3, 114.3]])]
        ], {});
        build(context, id + "bearing", ["608 bearing", "1018 steel", 7870, [0.7255, 0.7529, 0.7725], 1, "608 bearing, 8 x 22 x 7 mm"], 0, [
            ["+", "body", cylz(33, 0, 22, 183, 190)],
            ["-", "bore", cylz(33, 0, 8.05, 182.9, 190.1)],
            ["-", "shield_low", rev(33, 0, [[6.1, 182.9], [9.3, 182.9], [9.3, 183.6], [6.1, 183.6]])],
            ["-", "shield_top", rev(33, 0, [[6.1, 189.4], [9.3, 189.4], [9.3, 190.1], [6.1, 190.1]])]
        ], {});
        build(context, id + "rod_1", ["Guide rod", "1018 steel", 7870, [0.8275, 0.8471, 0.8627], 1, "6 mm hardened, ground linear shaft, 116.5 mm long. Plain soft rod wears under these bearings"], 0, [
            ["+", "rod", cylz(24, 18, 6, 73, 189.5)]
        ], {});
        build(context, id + "slide_1", ["Long sliding bearing", "1018 steel", 7870, [0.5451, 0.5765, 0.6039], 1, "LM6LUU long bearing, 6 x 12 x 35 mm"], p.lift, [
            ["+", "shell", cylz(24, 18, 12, 88, 123)],
            ["-", "bore", cylz(24, 18, 6.1, 87.9, 123.1)],
            ["-", "groove_1", rev(24, 18, [[5.6, 91.5], [6.1, 91.5], [6.1, 92.6], [5.6, 92.6]])],
            ["-", "groove_2", rev(24, 18, [[5.6, 118.4], [6.1, 118.4], [6.1, 119.5], [5.6, 119.5]])]
        ], {});
        build(context, id + "rod_2", ["Guide rod", "1018 steel", 7870, [0.8275, 0.8471, 0.8627], 1, "6 mm hardened, ground linear shaft, 116.5 mm long. Plain soft rod wears under these bearings"], 0, [
            ["+", "rod", cylz(42, 18, 6, 73, 189.5)]
        ], {});
        build(context, id + "slide_2", ["Long sliding bearing", "1018 steel", 7870, [0.5451, 0.5765, 0.6039], 1, "LM6LUU long bearing, 6 x 12 x 35 mm"], p.lift, [
            ["+", "shell", cylz(42, 18, 12, 88, 123)],
            ["-", "bore", cylz(42, 18, 6.1, 87.9, 123.1)],
            ["-", "groove_1", rev(42, 18, [[5.6, 91.5], [6.1, 91.5], [6.1, 92.6], [5.6, 92.6]])],
            ["-", "groove_2", rev(42, 18, [[5.6, 118.4], [6.1, 118.4], [6.1, 119.5], [5.6, 119.5]])]
        ], {});
    });

annotation { "Feature Type Name" : "12 Limiter springs and switch" }
export const make_limiter_group = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
    }
    {
        const p = sizes(context);
        build(context, id + "limit_spring_1", ["Push limiter spring", "304 stainless", 7930, [0.8863, 0.7176, 0.1176], 1, "Yellow die spring, 8 x 4 x 20 mm, the kind used under 3D printer beds, about 7.6 N per mm"], 0, [
            ["+", "coil_1", rev(12.8, 0, [[2.1, 184.2], [3.95, 184.2], [3.95, 186], [2.1, 186]])],
            ["+", "coil_2", rev(12.8, 0, [[2.1, 186.8583], [3.95, 186.8583], [3.95, 188.6583], [2.1, 188.6583]])],
            ["+", "coil_3", rev(12.8, 0, [[2.1, 189.5167], [3.95, 189.5167], [3.95, 191.3167], [2.1, 191.3167]])],
            ["+", "coil_4", rev(12.8, 0, [[2.1, 192.175], [3.95, 192.175], [3.95, 193.975], [2.1, 193.975]])],
            ["+", "coil_5", rev(12.8, 0, [[2.1, 194.8333], [3.95, 194.8333], [3.95, 196.6333], [2.1, 196.6333]])],
            ["+", "coil_6", rev(12.8, 0, [[2.1, 197.4917], [3.95, 197.4917], [3.95, 199.2917], [2.1, 199.2917]])],
            ["+", "coil_7", rev(12.8, 0, [[2.1, 200.15], [3.95, 200.15], [3.95, 201.95], [2.1, 201.95]])],
            ["+", "core", rev(12.8, 0, [[2.1, 184.2], [2.3, 184.2], [2.3, 201.95], [2.1, 201.95]])]
        ], {});
        build(context, id + "limit_spring_2", ["Push limiter spring", "304 stainless", 7930, [0.8863, 0.7176, 0.1176], 1, "Yellow die spring, 8 x 4 x 20 mm, the kind used under 3D printer beds, about 7.6 N per mm"], 0, [
            ["+", "coil_1", rev(53.2, 0, [[2.1, 184.2], [3.95, 184.2], [3.95, 186], [2.1, 186]])],
            ["+", "coil_2", rev(53.2, 0, [[2.1, 186.8583], [3.95, 186.8583], [3.95, 188.6583], [2.1, 188.6583]])],
            ["+", "coil_3", rev(53.2, 0, [[2.1, 189.5167], [3.95, 189.5167], [3.95, 191.3167], [2.1, 191.3167]])],
            ["+", "coil_4", rev(53.2, 0, [[2.1, 192.175], [3.95, 192.175], [3.95, 193.975], [2.1, 193.975]])],
            ["+", "coil_5", rev(53.2, 0, [[2.1, 194.8333], [3.95, 194.8333], [3.95, 196.6333], [2.1, 196.6333]])],
            ["+", "coil_6", rev(53.2, 0, [[2.1, 197.4917], [3.95, 197.4917], [3.95, 199.2917], [2.1, 199.2917]])],
            ["+", "coil_7", rev(53.2, 0, [[2.1, 200.15], [3.95, 200.15], [3.95, 201.95], [2.1, 201.95]])],
            ["+", "core", rev(53.2, 0, [[2.1, 184.2], [2.3, 184.2], [2.3, 201.95], [2.1, 201.95]])]
        ], {});
        build(context, id + "switch", ["Stop switch", "ABS", 1050, [0.1255, 0.1333, 0.1451], 1, "Small button switch without a lever, 20 x 6.4 x 10 mm body, two 2.4 mm holes 9.5 mm apart (Omron SS-5 or SS-01 size). Wire COM and NO"], 0, [
            ["+", "body", boxy(23.1, 42.9, 178.5, 188.7, -23.4, -17, 0)],
            ["-", "m2_1", cyly(28.25, 181.4, 2.35, -23.5, -16.9)],
            ["-", "m2_2", cyly(37.75, 181.4, 2.35, -23.5, -16.9)],
            ["+", "button", cylz(33, -20.2, 2, 188.6, 189.7)],
            ["+", "pin_1", box(24.35, 24.85, -21.8, -18.6, 172.1, 178.6, 0)],
            ["+", "pin_2", box(32.75, 33.25, -21.8, -18.6, 172.1, 178.6, 0)],
            ["+", "pin_3", box(41.15, 41.65, -21.8, -18.6, 172.1, 178.6, 0)]
        ], {4 : [0.7255, 0.7529, 0.7725], 5 : [0.7255, 0.7529, 0.7725], 6 : [0.7255, 0.7529, 0.7725]});
    });

annotation { "Feature Type Name" : "13 Screws, nuts and washers" }
export const make_screws = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
    }
    {
        const p = sizes(context);
        const washer_m3 = build(context, id + "washer_m3", ["M3 washer", "304 stainless", 7930, [0.7255, 0.7529, 0.7725], 1, "M3 washer, 7 mm wide"], 0, [
            ["+", "washer", cylz(0, 0, 7, 0, 0.5)],
            ["-", "bore", cylz(0, 0, 3.2, -0.1, 0.6)]
        ], {});
        place(context, id + "washer_m3_places", washer_m3, ["M3 washer", "304 stainless", 7930, [0.7255, 0.7529, 0.7725], 1, "M3 washer, 7 mm wide"], [
            ["M3 washer, motor", [17.5, -15.5, 78], [0, 0, 1]],
            ["M3 washer, motor", [17.5, 15.5, 78], [0, 0, 1]],
            ["M3 washer, motor", [48.5, -15.5, 78], [0, 0, 1]],
            ["M3 washer, motor", [48.5, 15.5, 78], [0, 0, 1]]
        ]);
        const s3x10 = build(context, id + "m3x10", ["M3 x 10 screw", "304 stainless", 7930, [0.2902, 0.3098, 0.3294], 1, "M3 x 10 mm socket head screw"], 0, [
            ["+", "head", cylz(0, 0, 5.5, 0, 3)],
            ["+", "shank", cylz(0, 0, 2.9, -10, 0.1)],
            ["-", "key", hexz(0, 0, 2.5, 1.35, 3.1)]
        ], {});
        place(context, id + "m3x10_places", s3x10, ["M3 x 10 screw", "304 stainless", 7930, [0.2902, 0.3098, 0.3294], 1, "M3 x 10 mm socket head screw"], [
            ["M3 x 10 screw, motor", [17.5, -15.5, 78.5], [0, 0, 1]],
            ["M3 x 10 screw, motor", [17.5, 15.5, 78.5], [0, 0, 1]],
            ["M3 x 10 screw, motor", [48.5, -15.5, 78.5], [0, 0, 1]],
            ["M3 x 10 screw, motor", [48.5, 15.5, 78.5], [0, 0, 1]]
        ]);
        const s3x8 = build(context, id + "m3x8", ["M3 x 8 screw", "304 stainless", 7930, [0.2902, 0.3098, 0.3294], 1, "M3 x 8 mm socket head screw"], 0, [
            ["+", "head", cylz(0, 0, 5.5, 0, 3)],
            ["+", "shank", cylz(0, 0, 2.9, -8, 0.1)],
            ["-", "key", hexz(0, 0, 2.5, 1.35, 3.1)]
        ], {});
        place(context, id + "m3x8_places", s3x8, ["M3 x 8 screw", "304 stainless", 7930, [0.2902, 0.3098, 0.3294], 1, "M3 x 8 mm socket head screw"], [
            ["M3 x 8 screw, clip", [-5, 28.3, 63], [0, 1, 0]],
            ["M3 x 8 screw, clip", [5, 28.3, 63], [0, 1, 0]]
        ]);
        const washer_m3_wide = build(context, id + "washer_m3_wide", ["Wide M3 washer", "304 stainless", 7930, [0.7255, 0.7529, 0.7725], 1, "Wide M3 washer, 9 mm across, 0.8 mm thick"], 0, [
            ["+", "washer", cylz(0, 0, 9, 0, 0.8)],
            ["-", "bore", cylz(0, 0, 3.2, -0.1, 0.9)]
        ], {});
        place(context, id + "washer_m3_wide_places", washer_m3_wide, ["Wide M3 washer", "304 stainless", 7930, [0.7255, 0.7529, 0.7725], 1, "Wide M3 washer, 9 mm across, 0.8 mm thick"], [
            ["Wide M3 washer, limit", [12.8, 0, 201.95], [0, 0, 1]],
            ["Wide M3 washer, limit", [53.2, 0, 201.95], [0, 0, 1]]
        ]);
        const s3x30 = build(context, id + "m3x30", ["M3 x 30 screw", "304 stainless", 7930, [0.2902, 0.3098, 0.3294], 1, "M3 x 30 mm socket head screw"], 0, [
            ["+", "head", cylz(0, 0, 5.5, 0, 3)],
            ["+", "shank", cylz(0, 0, 2.9, -30, 0.1)],
            ["-", "key", hexz(0, 0, 2.5, 1.35, 3.1)]
        ], {});
        place(context, id + "m3x30_places", s3x30, ["M3 x 30 screw", "304 stainless", 7930, [0.2902, 0.3098, 0.3294], 1, "M3 x 30 mm socket head screw"], [
            ["M3 x 30 screw, limit", [12.8, 0, 202.75], [0, 0, 1]],
            ["M3 x 30 screw, limit", [53.2, 0, 202.75], [0, 0, 1]]
        ]);
        const s3_lock = build(context, id + "m3_lock", ["M3 lock nut", "1018 steel", 7870, [0.7255, 0.7529, 0.7725], 1, "M3 nylon lock nut"], 0, [
            ["+", "nut", hexz(0, 0, 5.5, 0, 2.9)],
            ["+", "collar", cylz(0, 0, 4.9, 2.8, 4)],
            ["-", "bore", cylz(0, 0, 3.05, -0.1, 4.1)]
        ], {});
        place(context, id + "m3_lock_places", s3_lock, ["M3 lock nut", "1018 steel", 7870, [0.7255, 0.7529, 0.7725], 1, "M3 nylon lock nut"], [
            ["M3 lock nut, limit", [12.8, 0, 178], [0, 0, -1]],
            ["M3 lock nut, limit", [53.2, 0, 178], [0, 0, -1]]
        ]);
        const washer_m2 = build(context, id + "washer_m2", ["M2 washer", "304 stainless", 7930, [0.7255, 0.7529, 0.7725], 1, "M2 washer, 5 mm wide"], 0, [
            ["+", "washer", cylz(0, 0, 5, 0, 0.3)],
            ["-", "bore", cylz(0, 0, 2.2, -0.1, 0.4)]
        ], {});
        place(context, id + "washer_m2_places", washer_m2, ["M2 washer", "304 stainless", 7930, [0.7255, 0.7529, 0.7725], 1, "M2 washer, 5 mm wide"], [
            ["M2 washer, switch", [28.25, -23.4, 181.4], [0, -1, 0]],
            ["M2 washer, switch", [37.75, -23.4, 181.4], [0, -1, 0]],
            ["M2 washer, rod", [28.9, 18, 189.6], [0, 0, 1]],
            ["M2 washer, rod", [37.1, 18, 189.6], [0, 0, 1]],
            ["M2 washer, slide", [31.5, 20.6, 123 + p.lift], [0, 0, 1]],
            ["M2 washer, slide", [34.5, 15.4, 123 + p.lift], [0, 0, 1]]
        ]);
        const s2x12 = build(context, id + "m2x12", ["M2 x 12 screw", "304 stainless", 7930, [0.2902, 0.3098, 0.3294], 1, "M2 x 12 mm socket head screw"], 0, [
            ["+", "head", cylz(0, 0, 3.8, 0, 2)],
            ["+", "shank", cylz(0, 0, 1.9, -12, 0.1)],
            ["-", "key", hexz(0, 0, 1.5, 0.9, 2.1)]
        ], {});
        place(context, id + "m2x12_places", s2x12, ["M2 x 12 screw", "304 stainless", 7930, [0.2902, 0.3098, 0.3294], 1, "M2 x 12 mm socket head screw"], [
            ["M2 x 12 screw, switch", [28.25, -23.7, 181.4], [0, -1, 0]],
            ["M2 x 12 screw, switch", [37.75, -23.7, 181.4], [0, -1, 0]]
        ]);
        const s2x10 = build(context, id + "m2x10", ["M2 x 10 screw", "304 stainless", 7930, [0.2902, 0.3098, 0.3294], 1, "M2 x 10 mm socket head screw"], 0, [
            ["+", "head", cylz(0, 0, 3.8, 0, 2)],
            ["+", "shank", cylz(0, 0, 1.9, -10, 0.1)],
            ["-", "key", hexz(0, 0, 1.5, 0.9, 2.1)]
        ], {});
        place(context, id + "m2x10_places", s2x10, ["M2 x 10 screw", "304 stainless", 7930, [0.2902, 0.3098, 0.3294], 1, "M2 x 10 mm socket head screw"], [
            ["M2 x 10 screw, striker", [33, -20.2, 199.7], [0, 0, 1]]
        ]);
        const s2_nut = build(context, id + "m2_nut", ["M2 nut", "1018 steel", 7870, [0.7255, 0.7529, 0.7725], 1, "M2 hex nut"], 0, [
            ["+", "nut", hexz(0, 0, 4, 0, 1.6)],
            ["-", "bore", cylz(0, 0, 2.05, -0.1, 1.7)]
        ], {});
        place(context, id + "m2_nut_places", s2_nut, ["M2 nut", "1018 steel", 7870, [0.7255, 0.7529, 0.7725], 1, "M2 hex nut"], [
            ["M2 nut, striker", [33, -20.2, 196], [0, 0, 1]],
            ["M2 nut, striker", [33, -20.2, 191.4], [0, 0, 1]]
        ]);
        const s2x5 = build(context, id + "m2x5", ["M2 x 5 screw", "304 stainless", 7930, [0.2902, 0.3098, 0.3294], 1, "M2 x 5 mm socket head screw"], 0, [
            ["+", "head", cylz(0, 0, 3.8, 0, 2)],
            ["+", "shank", cylz(0, 0, 1.9, -5, 0.1)],
            ["-", "key", hexz(0, 0, 1.5, 0.9, 2.1)]
        ], {});
        place(context, id + "m2x5_places", s2x5, ["M2 x 5 screw", "304 stainless", 7930, [0.2902, 0.3098, 0.3294], 1, "M2 x 5 mm socket head screw"], [
            ["M2 x 5 screw, rod", [28.9, 18, 189.9], [0, 0, 1]],
            ["M2 x 5 screw, rod", [37.1, 18, 189.9], [0, 0, 1]],
            ["M2 x 5 screw, slide", [31.5, 20.6, 123.3 + p.lift], [0, 0, 1]],
            ["M2 x 5 screw, slide", [34.5, 15.4, 123.3 + p.lift], [0, 0, 1]]
        ]);
        const s3_nut = build(context, id + "m3_nut", ["M3 nut", "1018 steel", 7870, [0.7255, 0.7529, 0.7725], 1, "M3 hex nut"], 0, [
            ["+", "nut", hexz(0, 0, 5.5, 0, 2.4)],
            ["-", "bore", cylz(0, 0, 3.05, -0.1, 2.5)]
        ], {});
        place(context, id + "m3_nut_places", s3_nut, ["M3 nut", "1018 steel", 7870, [0.7255, 0.7529, 0.7725], 1, "M3 hex nut"], [
            ["M3 nut, clamp", [-18.5, 0, 91], [0, 0, 1]],
            ["M3 nut, pusher", [0, 0, 113.1 + p.lift], [0, 0, 1]]
        ]);
        const s3x20 = build(context, id + "m3x20", ["M3 x 20 screw", "304 stainless", 7930, [0.2902, 0.3098, 0.3294], 1, "M3 x 20 mm socket head screw"], 0, [
            ["+", "head", cylz(0, 0, 5.5, 0, 3)],
            ["+", "shank", cylz(0, 0, 2.9, -20, 0.1)],
            ["-", "key", hexz(0, 0, 2.5, 1.35, 3.1)]
        ], {});
        place(context, id + "m3x20_places", s3x20, ["M3 x 20 screw", "304 stainless", 7930, [0.2902, 0.3098, 0.3294], 1, "M3 x 20 mm socket head screw"], [
            ["M3 x 20 screw, clamp", [-18.5, 0, 108], [0, 0, 1]]
        ]);
        const s3x16 = build(context, id + "m3x16", ["M3 x 16 screw", "304 stainless", 7930, [0.2902, 0.3098, 0.3294], 1, "M3 x 16 mm socket head screw"], 0, [
            ["+", "head", cylz(0, 0, 5.5, 0, 3)],
            ["+", "shank", cylz(0, 0, 2.9, -16, 0.1)],
            ["-", "key", hexz(0, 0, 2.5, 1.35, 3.1)]
        ], {});
        place(context, id + "m3x16_places", s3x16, ["M3 x 16 screw", "304 stainless", 7930, [0.2902, 0.3098, 0.3294], 1, "M3 x 16 mm socket head screw"], [
            ["M3 x 16 screw, pusher", [0, 0, 128 + p.lift], [0, 0, 1]]
        ]);
    });
