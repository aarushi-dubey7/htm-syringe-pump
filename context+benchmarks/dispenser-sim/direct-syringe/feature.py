"""Writes the same parts as Onshape FeatureScript (onshape_pump.fs), from pump.py. Paste it into an empty Feature Studio."""
import math
from pump import *
from partdown import DENS
RHO={'PETG':970,'Polypropylene':905,'Henna paste':1150,'Nitrile rubber':1200,'Motor iron and copper':4300,'6061-T6':2700,'1018 steel':7870,'304 stainless':7930,'ABS':1050}
LIB=r'''
// 5 ml henna pump. Sizes are in mm. z = 0 is the opening of the tip, the syringe stands on x = y = 0, and -y is the front.
// Add "1 Pump sizes" first, then the other features in order. Change a size there and every part follows.
// This file is written by feature.py from pump.py in the project's GitHub folder.

const SIZES = {
@SIZES@
    };

annotation { "Feature Type Name" : "1 Pump sizes" }
export const pumpSizes = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
@PRE@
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
'''
def E(v): return ex(v)
def pts(p): return '['+', '.join(f'[{E(a)}, {E(b)}]' for a,b in p)+']'
def rgb(h): return '['+', '.join(n(int(h[i:i+2],16)/255) for i in(1,3,5))+']'
def q(s): return '"'+s.replace('"','')+'"'
def look(p):
    d=p.made.split('designation ')[-1].strip('"') if 'designation' in p.made else ('Print in PETG, 5 walls, 40% infill' if p.group=='printed' else p.title)
    return f'[{q(p.title)}, {q(p.mat)}, {RHO[p.mat]}, {rgb(p.color)}, {n(p.alpha)}, {q(d)}]'
LIFTED=('pusher','nut_top','nut_low','spring','slide_1','slide_2','plunger','rubber','knob_pusher')
def steps(p):
    L=[]
    for m,nm,k,a,why in p.ops:
        if why: L.append('            // '+why)
        if p.k=='screw': s='rev(33, 0, threadPoints(95.5, 96, 107, 203.5))'
        elif p.k=='henna': s='cylz(0, 0, 11.9, 37, 37 + max(p.lift, 0.5))'
        else: s=f'{k}('+', '.join(pts(x) if isinstance(x,(list,tuple)) else E(x) for x in a)+')'
        L.append(f'            ["{m}", "{nm}", {s}],')
    L[-1]=L[-1].rstrip(','); return '\n'.join(L)
def call(p,sub):
    t='{'+', '.join(f'{[o[1] for o in p.ops].index(k)} : {rgb(c)}' for k,c in p.tint.items())+'}'
    return f'        build(context, id + "{sub}", {look(p)}, {"p.lift" if p.k in LIFTED else 0}, [\n{steps(p)}\n        ], {t});'
def feat(name,title,body): return f'''
annotation {{ "Feature Type Name" : "{title}" }}
export const {name} = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {{
    }}
    {{
        const p = sizes(context);
{body}
    }});
'''
def write():
    S=PAR+[('lift','Pusher height above empty (0 to 44)',40.)]
    lo={'fw':18,'stem':5,'sod':8,'fth':1,'pdd':8,'pdt':.8,'shaft':3,'rodc':0,'lift':0}; hi={'fw':30,'stem':14,'sod':18,'fth':4,'pdd':20,'pdt':4,'shaft':8,'rodc':.6,'lift':44}
    o=LIB.replace('@SIZES@',',\n'.join(f'        "{k}" : {n(v)}' for k,_,v in S))
    o=o.replace('@PRE@','\n'.join(f'        annotation {{ "Name" : "{t}" }}\n        isLength(definition.{k}, {{ (millimeter) : [{n(lo[k])}, {n(v)}, {n(hi[k])}] }} as LengthBoundSpec);' for k,t,v in S))
    i=2
    for k in order:
        p=parts[k]
        if p.group=='printed': o+=feat('make_'+k,f'{i} {p.title}',call(p,'part')); i+=1
    G=[('Syringe and tip',[k for k in order if parts[k].group=='syringe'])]
    rest=[k for k in order if parts[k].group=='bought' and k not in STOCK]; lim=[k for k in rest if k.startswith(('limit','switch'))]
    G+=[('Motor, screw and bearings',[k for k in rest if k not in lim]),('Limiter springs and switch',lim)]
    for t,ks in G: o+=feat('make_'+t.split()[0].strip(',').lower()+'_group',f'{i} {t}','\n'.join(call(parts[k],k) for k in ks)); i+=1
    b=[]
    for k in [k for k in order if k in STOCK]:
        p=parts[k]; pl=[]
        for nm,kk,par,at,up in SCR:
            if kk!=k: continue
            z=E(at[2])+(' + p.lift' if par in('pusher','knob_pusher') else '')
            pl.append(f'            [{q(p.title+", "+nm.rsplit("_screw",1)[0].rsplit("_washer",1)[0].rsplit("_nut",1)[0].replace("_"," "))}, [{E(at[0])}, {E(at[1])}, {z}], [{up[0]}, {up[1]}, {up[2]}]]')
        b.append(call(p,k).replace('        build(',f'        const {k.replace("m","s",1) if k[0]=="m" else k} = build(',1)+f'\n        place(context, id + "{k}_places", {k.replace("m","s",1) if k[0]=="m" else k}, {look(p)}, [\n'+',\n'.join(pl)+'\n        ]);')
    o+=feat('make_screws',f'{i} Screws, nuts and washers','\n'.join(b))
    open(os.path.join(H,'onshape_pump.fs'),'w').write(o)
if __name__=='__main__': write()
