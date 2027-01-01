import shutil,os,re
SRC='/home/claude/cad/head/project'; OUT='/home/claude/cad/'
def W(d,n,t): open(f'{OUT}{d}/project/{n}.txt','w').write(t)
def sub(t,a,b):
    assert a in t,a[:80]; return t.replace(a,b,1)
def block(t,name): # drop "sketch X {..}\n  Y = ..."
    return t
HDR='partdown 3\n'
STOPCOCK2='''partdown 3
part "One-way tap" {
  material "Polycarbonate"
  bought
  designation "1-way luer-lock stopcock, rated 200 psi if possible (buy a pack)"
  // rough: outside sizes are typical ones, not measured. Measure yours before printing the holder.
  color "#dfe8ee"
  sketch ring_plan on xy(26 mm) { outline = circle(d: 10 mm) - circle(d: 2 mm) }
  ring = extrude(ring_plan, 8 mm)
  sketch neck_plan on xy(34 mm) { outline = circle(d: 7 mm) - circle(d: 2 mm) }
  neck = extrude(neck_plan, 22 mm)
  sketch house_plan on yz(-6 mm) { outline = circle(d: 11 mm, center: [0, 45 mm]) }
  house = extrude(house_plan, 12 mm)
SIDE  color house.sides "#5b8fd6"
  frame opening = place(origin: [0, 0, 0], z: [0, 0, 1])
  frame plug = place(origin: [-9 mm, 0, 45 mm], z: [1, 0, 0], x: [0, 0, 1])
  frame top = place(origin: [0, 0, 30 mm], z: [0, 0, 1])
}
'''
SIDE='''  sketch side_plan on xz(5 mm) { outline = circle(d: 7 mm, center: [0, 45 mm]) }
  side_port = extrude(side_plan, 7 mm)
'''
CAP='''partdown 3
part "Rubber button cap" {
  material "Polycarbonate"
  bought
  designation "Luer-lock injection cap with a soft rubber end, sterile (buy a pack)"
  // rough: outside sizes are typical ones, not measured.
  color "#eceff1"
  sketch body_plan on xz(12 mm) { outline = circle(d: 9 mm, center: [0, 45 mm]) }
  body = extrude(body_plan, 8 mm)
  sketch rubber_plan on xz(20 mm) { outline = circle(d: 6.5 mm, center: [0, 45 mm]) }
  rubber = extrude(rubber_plan, 1.5 mm)
  color rubber "#c8a24b"
  frame opening = place(origin: [0, 0, 0], z: [0, 0, 1])
}
'''
FINGER='''partdown 3
part "Pull-back finger" {
  material "PETG"
  made by print(walls: 5, infill: 100)
  or made by print(walls: 5, infill: 100), material "ABS"
  color "#d9822b"
  // why: the finger presses the rubber button while drawing and lets go after the tap shuts, so a little henna is drawn back up the tip.
  sketch plan on xy(43.2 mm) { outline = slot(from: [8 mm, -95.7 mm], to: [-1 mm, -98.5 mm], width: 8.5 mm, end_width: 5 mm) - circle(d: 4.9 mm, center: [8 mm, -95.7 mm]) }
  finger = extrude(plan, 3.6 mm)
  sketch boss_plan on xy(46.5 mm) { outline = circle(d: 8.5 mm, center: [8 mm, -95.7 mm]) - circle(d: 4.9 mm, center: [8 mm, -95.7 mm]) }
  boss = extrude(boss_plan, 6.4 mm)
  frame press_axis = place(origin: [8 mm, -95.7 mm, 50 mm], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(origin: [4 mm, -97 mm, 43.2 mm], z: [0, 0, 1])
}
'''
COUPLER='''partdown 3
part "Tap key" {
  material "PETG"
  made by print(walls: 5, infill: 100)
  or made by print(walls: 5, infill: 100), material "ABS"
  color "#d9822b"
  // Joins the servo shaft to the tap. The tap's own handle is cut off. z = 0 is the end that faces the servo.
  sketch plan on xy(0.3 mm) { outline = circle(d: 11 mm) }
  body = extrude(plan, 7.1 mm)
  sketch shaft_plan on xy(3.4 mm) { outline = circle(d: 4.9 mm) }
  shaft_hole = cut(shaft_plan, depth: 3.4 mm)
  sketch slot_plan on xy(7.4 mm) { outline = rect(4.2 mm, 6.2 mm, corner: 0.5 mm) }
  tap_slot = cut(slot_plan, depth: 3.1 mm)
  frame servo_end = place(origin: [0, 0, 0], z: [0, 0, 1])
  frame print_bed = place(origin: [0, 0, 7.4 mm], z: [0, 0, 1])
}
'''
PLUG='''partdown 3
part "Tap plug stub" {
  material "Polycarbonate"
  bought
  designation ""
  // The plug of the tap with its handle cut off, leaving a flat-sided stub.
  color "#5b8fd6"
  sketch plan on xy(4.4 mm) { outline = rect(4 mm, 6 mm, corner: 0.5 mm) }
  stub = extrude(plan, 3 mm)
  frame servo_end = place(origin: [0, 0, 0], z: [0, 0, 1])
}
'''
def holder(t,button):
    # the henna path moves 6 mm forward, so the tap clears the pivot cap
    t=sub(t,'''  sketch fitting_clamp_plan on xy(35.5 mm) { outline = rect(18 mm, 17 mm, center: [0, -64.5 mm], corner: 2 mm) }
  fitting_clamp = extrude(fitting_clamp_plan, 6 mm)
''','''  // why: two forks hold the tap above and below its plug, so the servo turns the plug and not the whole tap.
  sketch fitting_clamp_plan on xy(34.6 mm) { outline = rect(14 mm, 21 mm, center: [0, -67.5 mm], corner: 2 mm) }
  fitting_clamp = extrude(fitting_clamp_plan, 4.2 mm)
  sketch upper_fork_plan on xy(51.2 mm) { outline = rect(14 mm, 21 mm, center: [0, -67.5 mm], corner: 2 mm) }
  upper_fork = extrude(upper_fork_plan, 4.3 mm)

  // Plate for the servo that turns the tap.
  sketch tap_plate_plan on yz(-22 mm) { outline = rect(25 mm, 38 mm, center: [-68.5 mm, 50.5 mm], corner: 2 mm) - rect(12.8 mm, 23.4 mm, center: [-72 mm, 50.5 mm]) }
  tap_plate = extrude(tap_plate_plan, 4 mm)
  sketch tap_arm_plan on xy(36 mm) { outline = rect(15 mm, 5 mm, center: [-14.5 mm, -58.5 mm]) }
  tap_arm = extrude(tap_arm_plan, 24 mm)
''')
    i=t.index('  // The valve finger squeezes'); j=t.index('  // Two rails that carry'); t=t[:i]+t[j:]
    t=sub(t,'  // Two rails that carry the valve servo, with the camera bar at their end.','  // Two rails that carry the camera bar'+(' and the pull-back servo.' if button else '.'))
    i=t.index('  sketch neck_plan'); j=t.index('  sketch link_hole_plan')
    t=t[:i]+'''  sketch neck_plan on xy(55.6 mm) { outline = circle(d: 7.2 mm, center: [0, -72 mm]) + rect(6.5 mm, 10 mm, center: [0, -77 mm]) }
  neck_slot = cut(neck_plan, depth: 21 mm)
  tap_servo_screws = hole(tap_plate.left, at: [[-72 mm, 36.6 mm], [-72 mm, 64.4 mm]], d: 1.8 mm)
'''+t[j:]
    i=t.index('  servo_screws = hole(left_rail'); j=t.index('  // Cable ties')
    t=t[:i]+('''  servo_screws = hole(left_rail.top, at: [-11.4 mm, -96 mm], d: 1.8 mm)
  servo_screws_2 = hole(right_rail.top, at: [16.4 mm, -96 mm], d: 1.8 mm)

''' if button else '\n')+t[j:]
    t=sub(t,'param neck = 6 mm in 5..8 mm "Neck of the tube fitting"','param play = 0.2 mm in 0.1..0.4 mm "Play around the tap"')
    t=sub(t,'circle(d: 7.2 mm, center: [0, -72 mm])','circle(d: 7 mm + play, center: [0, -72 mm])')
    t=sub(t,'  frame tip_end = place(origin: [0, -66 mm, 0], z: [0, 0, 1])\n','  frame tip_end = place(origin: [0, -72 mm, 0], z: [0, 0, 1])\n  frame tap_servo_seat = place(origin: [-22 mm, -72 mm, 45 mm], z: [1, 0, 0], x: [0, 0, 1])\n  frame tap_axis = place(origin: [-13.4 mm, -72 mm, 45 mm], z: [1, 0, 0], x: [0, 0, 1])\n')
    i=t.index('  frame valve_servo_seat'); j=t.index('  frame print_bed')
    t=t[:i]+('''  frame press_servo_seat = place(origin: [8 mm, -95.7 mm, 62 mm], z: [0, 0, -1], x: [-1, 0, 0])
  frame press_axis = place(origin: [8 mm, -95.7 mm, 50 mm], z: [0, 0, 1], x: [1, 0, 0])
''' if button else '')+t[j:]
    return t
def lift(t,D,cy,opening,ledge):
    R=D/2
    for c in('left','right'): t=sub(t,f'extrude({c}_cheek_plan, 34 mm)',f'extrude({c}_cheek_plan, 42.5 mm)')
    t=sub(t,'  // The screw passes right through.',f'''  // Clip for the henna pod. The two arms pass outside the rail block screws, so those stay reachable.
  // why: printed in one piece with the lift, so the pod cannot rock against the nozzle.
  // why: the clip starts at 128 mm so that a hex key still reaches the two upper rail block screws at 123.85 mm.
  sketch pod_clip_plan on xy(128 mm) {{ outline = rect(4 mm, {abs(cy)-31:.2f} mm, center: [-15.3 mm, {-(abs(cy)+31)/2:.2f} mm]) + rect(4 mm, {abs(cy)-31:.2f} mm, center: [15.3 mm, {-(abs(cy)+31)/2:.2f} mm]) + rect(34.6 mm, 6 mm, center: [0, -66 mm]) + circle(d: {D+8.8:.1f} mm, center: [0, {cy} mm]) - circle(d: {D+.3:.1f} mm, center: [0, {cy} mm]) - polygon([[-{opening/2} mm, {cy-R*.55:.2f} mm], [{opening/2} mm, {cy-R*.55:.2f} mm], [{opening/2+3} mm, {cy-R-10} mm], [-{opening/2+3} mm, {cy-R-10} mm]]) }}
  pod_clip = extrude(pod_clip_plan, 13.5 mm)
{ledge}
  // Tab for a light spring up to the motor shelf. It is meant to carry most of the weight of the lift, so the tip presses lightly if it touches skin.
  sketch spring_tab_plan on xy(129 mm) {{ outline = rect(10 mm, 9 mm, center: [-21 mm, -36 mm], corner: 2 mm) - circle(d: 3 mm, center: [-22.5 mm, -36 mm]) }}
  spring_tab = extrude(spring_tab_plan, 4 mm)

  // The screw passes right through.''')
    return t
LEDGE_S='''
  // Ledge under the shoulder of the barrel, so the pod cannot slide down onto the nozzle. Two posts hang it below the screws.
  sketch pod_post_plan on xy(116.6 mm) { outline = rect(4 mm, 16 mm, center: [-15.3 mm, -68 mm]) + rect(4 mm, 16 mm, center: [15.3 mm, -68 mm]) }
  pod_posts = extrude(pod_post_plan, 12 mm)
  sketch pod_ledge_plan on xy(116.6 mm) { outline = rect(34.6 mm, 19.9 mm, center: [0, -71.55 mm], corner: 2 mm) - circle(d: 10.6 mm, center: [0, -76 mm]) - rect(10.6 mm, 20 mm, center: [0, -86 mm]) }
  pod_ledge = extrude(pod_ledge_plan, 1.7 mm)
'''
LEDGE_C='''
  // Pocket for the neck ring of the bottle, so the pod cannot slide down onto the nozzle.
  sketch pod_web_plan on xy(113 mm) { outline = (circle(d: 39 mm, center: [0, -82.3 mm]) & rect(50 mm, 21 mm, center: [0, -72.3 mm])) - circle(d: 33.6 mm, center: [0, -82.3 mm]) }
  pod_web = extrude(pod_web_plan, 6.8 mm)
  sketch pod_post_plan on xy(113 mm) { outline = rect(4 mm, 16 mm, center: [-15.3 mm, -68 mm]) + rect(4 mm, 16 mm, center: [15.3 mm, -68 mm]) - circle(d: 33.6 mm, center: [0, -82.3 mm]) }
  pod_posts = extrude(pod_post_plan, 15.5 mm)
  sketch pod_ledge_plan on xy(113 mm) { outline = (circle(d: 39 mm, center: [0, -82.3 mm]) & rect(50 mm, 21 mm, center: [0, -72.3 mm])) - circle(d: 31 mm, center: [0, -82.3 mm]) }
  pod_ledge = extrude(pod_ledge_plan, 2.7 mm)
'''
def tube(top_y,top_z,top_x=0):
    m=-1 if top_x else 1
    loop='[-2 mm, -79 mm, 81 mm], [-1 mm, -91 mm, 82 mm], [6 mm, -97 mm, 84 mm], [11 mm, -90 mm, 85.5 mm]' if top_x else '[8 mm, -78 mm, 82 mm], [10 mm, -90 mm, 84 mm], [0, -97 mm, 85 mm], [-9 mm, -90 mm, 85.5 mm]'
    return f'''partdown 3
part "Henna tube" {{
  material "Silicone" (density: 1100 kg/m3)
  bought
  designation "Soft silicone tube, 2 mm inside, 4 mm outside, about 60 mm (buy)"
  // rough: drawn for an upright nozzle. It bows forward so that it can flex when the nozzle leans.
  color "#8a5a35"
  hose = tube(along: spline([[0, -72 mm, 72.5 mm], [0, -72 mm, 77 mm], {loop}, [{-7*m} mm, {top_y-3} mm, {top_z-6.5} mm], [{top_x} mm, {top_y} mm, {top_z} mm]]), d: 4 mm)
  frame home = place(origin: [0, 0, 0], z: [0, 0, 1])
}}
'''
BARREL='''partdown 3
part "Henna barrel" {
  material "Polypropylene" (density: 905 kg/m3)
  bought
  designation "10 cc dispensing barrel with luer-lock outlet (buy a few, one per fill)"
  // rough: 91.2 mm long, 18.64 mm outside and 15.6 mm inside are listed for the Jensen JG10A-BLL. Measure yours before printing the clip.
  color "#dfe8ee"
  sketch half on xz { wall = polygon([[1 mm, 0], [4.5 mm, 0], [4.5 mm, 8 mm], [9.3 mm, 12 mm], [9.3 mm, 89.2 mm], [12 mm, 89.2 mm], [12 mm, 91.2 mm], [7.8 mm, 91.2 mm], [7.8 mm, 12.5 mm], [1 mm, 7 mm]]) }
  shell = revolve(half, axis: y)
  // rough: a window is drawn only so that the henna and piston show. The real barrel is see-through.
  sketch window_plan on xz(15 mm) { outline = rect(8 mm, 58 mm, center: [0, 46 mm], corner: 2 mm) }
  window = cut(window_plan, depth: 14 mm)
  frame outlet = place(origin: [0, 0, 0], z: [0, 0, 1])
}
'''
PASTE='''partdown 3
part "Henna" {
  material "Henna paste" (density: 1150 kg/m3)
  bought
  designation "Henna from any cone, squeezed in"
  color "#6b3f1d"
  sketch half on xz { body = polygon([[0, 1 mm], [0.9 mm, 1 mm], [0.9 mm, 7.1 mm], [7.7 mm, 12.6 mm], [7.7 mm, 50 mm], [0, 50 mm]]) }
  paste = revolve(half, axis: y)
  frame outlet = place(origin: [0, 0, 0], z: [0, 0, 1])
}
'''
PISTON='''partdown 3
part "Floating piston" {
  material "Polyethylene" (density: 940 kg/m3)
  bought
  designation "Wiper piston for the 10 cc barrel (buy with the barrels)"
  // rough: a plain cup stands in for the real wiper shape.
  color "#f4f4f0"
  sketch plan on xy(50 mm) { outline = circle(d: 15.5 mm) }
  cup = extrude(plan, 10 mm)
  sketch hollow_plan on xy(60 mm) { outline = circle(d: 12 mm) }
  hollow = cut(hollow_plan, depth: 7 mm)
  frame outlet = place(origin: [0, 0, 0], z: [0, 0, 1])
}
'''
PCAP='''partdown 3
part "Water cap" {
  material "ABS"
  bought
  designation "10 cc barrel adapter cap with O-ring and hose (buy)"
  // rough: a stand-in with the hose leaving sideways. Cut the hose and join it to the water line.
  color "#3b6ea5"
  sketch top_plan on xy(91.2 mm) { outline = circle(d: 25 mm) }
  top = extrude(top_plan, 6 mm)
  sketch plug_plan on xy(91.2 mm) { outline = circle(d: 15.5 mm) }
  plug = extrude(plug_plan, 6 mm, down: true)
  spout = tube(along: [[0, 0, 88 mm], [0, 0, 98.7 mm], [-14 mm, 4 mm, 98.7 mm]], d: 4 mm, bend: 3 mm)
  frame outlet = place(origin: [0, 0, 0], z: [0, 0, 1])
}
'''
def line(pts,note): return f'''partdown 3
part "Water line" {{
  material "PTFE" (density: 2200 kg/m3)
  bought
  designation "PTFE tube, 2 mm inside, 4 mm outside, about 300 mm (on hand or buy)"
  // rough: {note} Leave a loose loop long enough for the whole lift.
  color "#4f9bd9"
  hose = tube(along: spline([{', '.join('[%g mm, %g mm, %g mm]'%p for p in pts)}]), d: 4 mm)
  frame home = place(origin: [0, 0, 0], z: [0, 0, 1])
}}
'''
def common(d,button):
    shutil.rmtree(f'{OUT}{d}',ignore_errors=True); os.makedirs(f'{OUT}{d}'); shutil.copytree(SRC,f'{OUT}{d}/project')
    rd=lambda n:open(f'{SRC}/{n}.txt').read()
    for n in('valve_finger.part','tube.part'): os.remove(f'{OUT}{d}/project/{n}.txt')
    W(d,'nozzle_holder.part',holder(rd('nozzle_holder.part'),button))
    W(d,'tap.part',STOPCOCK2.replace('SIDE',SIDE if button else '').replace('One-way tap','Three-way tap' if button else 'One-way tap').replace('1-way luer','3-way luer' if button else '1-way luer'))
    sv=rd('servo.part'); sv=sub(sv,'part "Small servo"','part "Tap servo"'); sv=sub(sv,'MG90S metal-gear servo, 23 x 12 x 29 mm (buy)','MG92B metal-gear servo, 23 x 12 x 31 mm (buy)'); sv=sub(sv,'  // rough: sizes are the usual MG90S figures.','  // why: BD lists up to 0.35 N m to turn a stopcock. An MG92B stalls near 0.30 N m at 4.8 V and an MG90S near 0.18, so measure your tap first.\n  // rough: same outline as the small servos, body up to 2 mm longer.'); W(d,'tap_servo.part',sv)
    W(d,'tap_key.part',COUPLER); W(d,'tap_plug.part',PLUG)
    c=rd('camera.part'); W(d,'camera.part',sub(c,'z: [0, 4, -5]','z: [0, 42, -60]'))
    a=rd('main.asm')
    a=sub(a,'  use fitting = part("barb.part")\n  joint fitting_place = fixed(nozzle.tip_end, fitting.opening, same_way: true)\n','''  use tap = part("tap.part")
  joint tap_place = fixed(nozzle.tip_end, tap.opening, same_way: true)
  use tap_servo = part("tap_servo.part")
  joint tap_servo_place = fixed(nozzle.tap_servo_seat, tap_servo.ears_top, same_way: true)
  use tap_key = part("tap_key.part")
  joint tap_turn = revolute(nozzle.tap_axis, tap_key.servo_end, same_way: true, limit: 0..90 deg, at: 0 deg)
  use tap_plug = part("tap_plug.part")
  joint tap_plug_place = fixed(tap_key.servo_end, tap_plug.servo_end, same_way: true)
  use fitting = part("barb.part")
  joint fitting_place = fixed(tap.top, fitting.opening, same_way: true)
''')
    i=a.index('  use valve_servo'); j=a.index('  use camera = part')
    a=a[:i]+('''  use button_cap = part("button_cap.part")
  joint button_cap_place = fixed(nozzle.tip_end, button_cap.opening, same_way: true)
  use press_servo = part("servo.part")
  joint press_servo_place = fixed(nozzle.press_servo_seat, press_servo.ears_top, same_way: true)
  use press_finger = part("press_finger.part")
  joint press = revolute(nozzle.press_axis, press_finger.press_axis, same_way: true, limit: 0..8 deg, at: 0 deg)
''' if button else '')+a[j:]
    if button: W(d,'button_cap.part',CAP); W(d,'press_finger.part',FINGER)
    h=rd('head_plate.part'); W(d,'head_plate.part',sub(h,'  // Upper','  // Upper') if '  // Upper' in h else sub(h,'  // Fixed wheels on top','  // Hook hole for the light spring that carries most of the lift.\n  sketch spring_hole_plan on xy(228 mm) { outline = circle(d: 3 mm, center: [-20.3 mm, -58 mm]) }\n  spring_hole = cut(spring_hole_plan, depth: 4 mm)\n\n  // Fixed wheels on top'))
    a=sub(a,'  pose parked = [beam_slide: 185 mm, head_slide: 100 mm','  // why: parked on the left, because the electronics lid and its wire gap are under the right side and henna or water could drip there.\n  pose parked = [beam_slide: 185 mm, head_slide: -100 mm')
    return a,rd
def syringe(d,name,button):
    a,rd=common(d,button); cy=-76; z0=110
    W(d,'lift_body.part',lift(rd('lift_body.part'),18.6,cy,16.5,LEDGE_S)); W(d,'henna_tube.part',tube(cy,z0-16.5))
    for n,t in(('pod_barrel',BARREL),('pod_henna',PASTE),('pod_piston',PISTON),('pod_cap',PCAP)): W(d,n+'.part',t)
    W(d,'water_line.part',line([(-16.5,-71.5,z0+98.7),(-30,-66,z0+94),(-34,-66,z0+60),(-34,-62,z0+40)],'only the part beside the pod is drawn. It runs on around the side of the head plate to the pump.'))
    a=sub(a,'assembly "Bridal henna machine"',f'assembly "{name}"')
    a=sub(a,'  use paste_tube = part("tube.part")\n  joint paste_tube_place = fixed(nozzle.home, paste_tube.home, same_way: true)\n',f'''  use paste_tube = part("henna_tube.part")
  joint paste_tube_place = fixed(nozzle.home, paste_tube.home, same_way: true)

  // Henna pod, clipped to the lift. Water from the pump behind the beam pushes its piston.
  frame pod_outlet_down = place(origin: [0, {cy} mm, 128 mm], z: [0, 0, -1], x: [1, 0, 0])
  frame pod_place = place(origin: [0, {cy} mm, {z0} mm], z: [0, 0, 1])
''')
    a=a.replace('  frame pod_outlet_down','  //FR1').replace('  frame pod_place','  //FR2')
    a='\n'.join(l for l in a.split('\n') if '//FR' not in l)
    lb=open(f'{OUT}{d}/project/lift_body.part.txt').read()
    lb=sub(lb,'  frame print_bed',f'  frame pod_outlet = place(origin: [0, {cy} mm, {z0} mm], z: [0, 0, 1], x: [1, 0, 0])\n  frame pod_fitting = place(origin: [0, {cy} mm, {z0+26} mm], z: [0, 0, -1], x: [1, 0, 0])\n  frame print_bed'); W(d,'lift_body.part',lb)
    a=sub(a,"sPLIT" if 0 else '  use camera = part','''  use pod_barrel = part("pod_barrel.part")
  joint pod_barrel_place = fixed(lift.pod_outlet, pod_barrel.outlet, same_way: true)
  use pod_henna = part("pod_henna.part")
  joint pod_henna_place = fixed(lift.pod_outlet, pod_henna.outlet, same_way: true)
  use pod_piston = part("pod_piston.part")
  joint pod_piston_place = fixed(lift.pod_outlet, pod_piston.outlet, same_way: true)
  use pod_cap = part("pod_cap.part")
  joint pod_cap_place = fixed(lift.pod_outlet, pod_cap.outlet, same_way: true)
  use pod_fitting = part("barb.part")
  joint pod_fitting_place = fixed(lift.pod_fitting, pod_fitting.opening, same_way: true)
  use water_line = part("water_line.part")
  joint water_line_place = fixed(lift.home, water_line.home, same_way: true)
  use camera = part''')
    a=sub(a,'limit: -15..90 mm, at: 45 mm','limit: -15..62 mm, at: 45 mm')
    a=sub(a,'  // Lift. The nut pushes it up','  // why: the lift stops at 62 mm, not 90, so that the top of the pod stays under the lid.\n  // Lift. The nut pushes it up')
    a=sub(a,'head_slide: -100 mm, lift_slide: 70 mm','head_slide: -100 mm, lift_slide: 58 mm')
    W(d,'main.asm',a)
if __name__=='__main__':
    syringe('d1','Henna machine with pull-back tap',True); syringe('d2','Henna machine with turning tap',False)
BOTTLE='''partdown 3
part "Pressure bottle" {
  material "PET" (density: 1380 kg/m3)
  bought
  designation "Soda bottle preform, 2 litre size, 28 mm neck, with cap (buy 2)"
  // why: a preform is the thick tube that soda bottles are blown from, so it is made to hold pressure, and it opens with one screw cap.
  // rough: 30 mm wide and 150 mm long with its cap is typical, not measured. A window is drawn in it only so that the cone shows.
  color "#cfe3ea"
  sketch half on xz { wall = polygon([[10.8 mm, 2 mm], [13 mm, 2 mm], [13 mm, 17 mm], [16.5 mm, 17 mm], [16.5 mm, 20 mm], [15 mm, 20 mm], [15 mm, 139 mm], [10 mm, 147 mm], [0, 150 mm], [0, 146.5 mm], [8 mm, 144 mm], [11.9 mm, 138 mm], [11.9 mm, 24 mm], [10.8 mm, 20 mm]]) }
  shell = revolve(half, axis: y)
  sketch window_plan on xz(20 mm) { outline = rect(13 mm, 92 mm, center: [0, 88 mm], corner: 3 mm) }
  window = cut(window_plan, depth: 14 mm)
  frame outlet = place(origin: [0, 0, 0], z: [0, 0, 1])
}
'''
BCAP='''partdown 3
part "Bottle cap" {
  material "Polypropylene" (density: 905 kg/m3)
  bought
  designation "28 mm bottle cap, drilled twice"
  color "#3b6ea5"
  sketch plan on xy { outline = circle(d: 30.5 mm) - circle(d: 8.2 mm, center: [3 mm, 0]) - circle(d: 5.2 mm, center: [-7 mm, 0]) }
  floor_disc = extrude(plan, 2 mm)
  sketch skirt_plan on xy(2 mm) { outline = circle(d: 30.5 mm) - circle(d: 26.1 mm) }
  skirt = extrude(skirt_plan, 14.5 mm)
  frame outlet = place(origin: [0, 0, 0], z: [0, 0, 1])
}
'''
SPIGOT='''partdown 3
part "Cone nose fitting" {
  material "PETG"
  made by print(walls: 5, infill: 100)
  or made by print(walls: 5, infill: 100), material "ABS"
  // why: the nose tapers from 4 to 8 mm, so the cut end of any henna cone pushes on until it is tight. A small cable tie holds it.
  // why: it goes in from inside the cap, with an O-ring under its flange and a nut outside, so pressure pushes the flange onto its seal.
  color "#d9822b"
  sketch half on xz { body = polygon([[0.9 mm, -9 mm], [1.5 mm, -9 mm], [1.7 mm, -5 mm], [1.7 mm, -4.4 mm], [4 mm, -4.4 mm], [4 mm, 2 mm], [6 mm, 2 mm], [6 mm, 5 mm], [4 mm, 6 mm], [2 mm, 20 mm], [1.2 mm, 20 mm], [0.9 mm, 4 mm]]) }
  body = revolve(half, axis: y)
  frame outlet = place(origin: [-3 mm, 0, 0], z: [0, 0, 1])
  frame print_bed = place(origin: [0, 0, -9 mm], z: [0, 0, 1])
}
'''
NUT='''partdown 3
part "Cone fitting nut" {
  material "1018 steel"
  bought
  designation "M8 thin nut, with an 8 mm O-ring for inside the cap (buy)"
  color "#a4a9af"
  // Flats face the water fitting beside it, so the two clear each other.
  sketch plan on xy(-4 mm) { outline = polygon([[6.5 mm, -3.75 mm], [6.5 mm, 3.75 mm], [0, 7.5 mm], [-6.5 mm, 3.75 mm], [-6.5 mm, -3.75 mm], [0, -7.5 mm]]) - circle(d: 8 mm) }
  nut = extrude(plan, 4 mm)
  frame outlet = place(origin: [-3 mm, 0, 0], z: [0, 0, 1])
}
'''
WFIT='''partdown 3
part "Water fitting" {
  material "360 brass"
  bought
  designation "M5 bulkhead barb for 2 mm tube, with nut and O-ring (buy)"
  // rough: typical sizes, not measured.
  color "#c8a24b"
  sketch half on xz { body = polygon([[0.8 mm, -12 mm], [1.3 mm, -12 mm], [1.5 mm, -6 mm], [3.4 mm, -6 mm], [3.4 mm, 0], [2.5 mm, 0], [2.5 mm, 2 mm], [3.4 mm, 2 mm], [3.4 mm, 4.5 mm], [0.8 mm, 4.5 mm]]) }
  body = revolve(half, axis: y)
  frame outlet = place(origin: [7 mm, 0, 0], z: [0, 0, 1])
}
'''
CONE='''partdown 3
part "Henna cone" {
  material "Henna paste" (density: 1150 kg/m3)
  bought
  designation "Any henna cone. Drawn: 135.4 mm long, 22.5 x 16 mm at its wide end, measured by Akash"
  // rough: the pointed end is cut off where it is about 7 mm wide. The flat crimped end is not drawn.
  param full_length = 135.4 mm in 100..160 mm "Whole cone length"
  param wide = 22.5 mm in 15..23 mm "Width of the wide end"
  param deep = 16 mm in 12..23 mm "Depth of the wide end"
  color "#2f7d4f"
  let cut_part = full_length * 7 / 22.5
  sketch nose on xy(12 mm) { outline = circle(d: 7.2 mm) }
  sketch wide_end on xy(12 mm + full_length - cut_part) { outline = ellipse(deep, wide) }
  skin = loft([nose, wide_end])
  sketch room on xy(20.3 mm) { outline = circle(d: 6.4 mm) }
  nose_room = cut(room, depth: 9 mm)
  frame outlet = place(origin: [-3 mm, 0, 0], z: [0, 0, 1])
}
'''
def shift(t,names,dz): return t
def cone():
    d='d3'; a,rd=common(d,True); cy=-82.3; z0=99; up=50
    lb=lift(rd('lift_body.part'),30,cy,25,LEDGE_C)
    lb=sub(lb,'  frame print_bed',f'  frame pod_outlet = place(origin: [0, {cy} mm, {z0} mm], z: [0, 0, 1], x: [1, 0, 0])\n  frame print_bed'); W(d,'lift_body.part',lb)
    W(d,'henna_tube.part',tube(cy,z0-6,3))
    for n,t in(('pod_bottle',BOTTLE),('pod_cap',BCAP),('pod_spigot',SPIGOT),('pod_cone',CONE),('pod_nut',NUT),('pod_water_fitting',WFIT)): W(d,n+'.part',t)
    W(d,'water_line.part',line([(-7,cy,z0-7.5),(-8.5,cy+1,z0-12),(-16,cy+5,z0-13.5),(-20,cy+11,z0-3),(-24,cy+13,z0+28),(-34,-66,z0+70)],'only the part beside the pod is drawn. It runs on around the side of the head plate to the pump.'))
    # lid and phone go up 50 mm
    def bump(n,subs):
        t=rd(n)
        for x,y in subs: t=sub(t,x,y)
        W(d,n,t)
    bump('lid.part',[('xy(276 mm)',f'xy({276+up} mm)')]); bump('lens_collar.part',[('xy(279 mm)',f'xy({279+up} mm)'),('72 mm, 279 mm',f'72 mm, {279+up} mm')]); bump('phone.part',[('xy(292 mm)',f'xy({292+up} mm)')])
    bump('lid_post.part',[('xy(-30 mm)',f'xy(-{30+up} mm)'),('extrude(post_plan, 30 mm)',f'extrude(post_plan, {30+up} mm)'),('[[-6 mm, -14 mm], [6 mm, -14 mm]]',f'[[-6 mm, -{14+up} mm], [6 mm, -{14+up} mm]]')])
    t=rd('phone_holder.part'); t=sub(t,'rect(70 mm, 133 mm, center: [20 mm, 240.5 mm]',f'rect(70 mm, {133+up} mm, center: [20 mm, {240.5+up/2} mm]')
    for x in('xy(301 mm)','xy(306 mm)','xy(288.3 mm)'): t=t.replace(x,'xy(%g mm)'%(float(x[3:-4])+up))
    t=t.replace('281 mm]',f'{281+up} mm]').replace('302 mm]',f'{302+up} mm]'); W(d,'phone_holder.part',t)
    W(d,'lid_skirt.part',f'''partdown 3
part "Lid skirt" {{
  material "Plywood" (density: 680 kg/m3)
  made by saw then drill
  // why: the lid sits {up} mm higher to clear the cone bottle. These four strips close the gap, so a finger cannot reach the belts.
  // rough: drawn as one ring. Cut four strips, {up} mm tall, from the same 6 mm sheet as the panels, and screw them to the lid posts.
  color "#d8c3a0"
  sketch plan on xy(270 mm) {{ outline = rect(442.4 mm, 447 mm, center: [0, 74.5 mm]) - rect(430.4 mm, 435 mm, center: [0, 74.5 mm]) }}
  skirt = extrude(plan, {up} mm)
  frame home = place(origin: [0, 0, 0], z: [0, 0, 1])
}}
''')
    a=a.replace(', 276 mm], z: [0, 0, 1], x: [-1, 0, 0])',f', {276+up} mm], z: [0, 0, 1], x: [-1, 0, 0])').replace(', 276 mm], z: [0, 0, 1], x: [1, 0, 0])',f', {276+up} mm], z: [0, 0, 1], x: [1, 0, 0])')
    a=sub(a,'assembly "Bridal henna machine"','assembly "Henna machine with whole-cone bottle"')
    a=sub(a,'  use lid = part("lid.part")','  use lid_skirt = part("lid_skirt.part")\n  joint lid_skirt_place = fixed(world, lid_skirt.home, same_way: true)\n  use lid = part("lid.part")')
    a=sub(a,'  use paste_tube = part("tube.part")','  use paste_tube = part("henna_tube.part")')
    a=sub(a,'  use camera = part','  // Whole henna cone inside a strong bottle of water. The pump behind the beam pushes water in, and the water squeezes the cone.\n'+''.join(f'  use {n} = part("{n}.part")\n  joint {n}_place = fixed(lift.pod_outlet, {n}.outlet, same_way: true)\n' for n in('pod_bottle','pod_cap','pod_spigot','pod_nut','pod_water_fitting','pod_cone'))+'''  use water_line = part("water_line.part")
  joint water_line_place = fixed(lift.home, water_line.home, same_way: true)
  use camera = part''')
    a=sub(a,'limit: -15..90 mm, at: 45 mm','limit: -15..70 mm, at: 45 mm')
    a=sub(a,'  // Lift. The nut pushes it up','  // why: the lift stops at 70 mm, not 90, and the lid sits 50 mm higher, so that the bottle stays under the lid.\n  // Lift. The nut pushes it up')
    a=sub(a,'lift_slide: 70 mm, lean','lift_slide: 62 mm, lean'); W(d,'main.asm',a)
if __name__=='__main__': cone()
import json
T={'d1':('Henna dispenser 1: barrel with pull-back tap','Fit a henna barrel'),'d2':('Henna dispenser 2: barrel with simple tap','Fit a henna barrel'),'d3':('Henna dispenser 3: whole cone in a water bottle','Hold a whole cone')}
for d,(t,c) in T.items():
    json.dump({"title":t,"units":"engineering","couldInjure":True,"risks":["injury"],"suggest":[{"title":"Try it","about":"Watch it draw on a hand"},{"title":"Build it","about":"Build order and shopping list"}]},open(f'{OUT}{d}/project/design.json','w'))
    json.dump({"title":c,"reason":"The henna should sit close to the tip, so that lines start and stop cleanly."},open(f'{OUT}{d}/project/change.json','w'))
