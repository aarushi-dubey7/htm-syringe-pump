import re
L='lift rail_block block_screw_a block_screw_b block_screw_c block_screw_d lean_servo stop_pin plunger_ball pivot_nut nozzle front_bearing rear_bearing pivot_screw tip fitting paste_tube valve_servo valve_finger camera lean_arm lean_link tap tap_servo tap_key tap_plug button_cap press_servo press_finger pod_barrel pod_henna pod_piston pod_cap pod_fitting water_line pod_bottle pod_cone pod_spigot'.split()
for d in('head','d1','d2','d3'):
    t=open(f'/home/claude/cad/{d}.txt').read(); m={}
    for l in t.split('\n'):
        k=re.match(r'PARTS "([^"]+)" \|.*"([\d.]+) (g|kg)"',l)
        if k: m[k[1]]=float(k[2])*(1000 if k[3]=='kg' else 1)
    g={k:m[k] for k in L if k in m}; print(d,round(sum(g.values()),1),{k:v for k,v in g.items() if v>2})
