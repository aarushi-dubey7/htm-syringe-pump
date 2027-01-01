import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
f,ax=plt.subplots(figsize=(15,9.6)); ax.set_xlim(0,155); ax.set_ylim(-9,92); ax.axis('off')
R,K,B,G='#b3261e','#222222','#1f5fa8','#2e7d32'
def box(x,y,w,h,t,c='#f6f3ec',fs=10.5):
    ax.add_patch(plt.Rectangle((x,y),w,h,fc=c,ec='#555',lw=1.4,zorder=3)); ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=fs,zorder=4)
def wire(pts,c=R,lw=2.4,ls='-'): ax.plot(*zip(*pts),color=c,lw=lw,ls=ls,zorder=2,solid_capstyle='round')
def lab(x,y,t,c=K,fs=9.5,ha='center'): ax.text(x,y,t,color=c,fontsize=fs,ha=ha,va='center',zorder=5)
def dot(x,y,c=R): ax.plot(x,y,'o',color=c,ms=7,zorder=5)
ax.text(1,89,'Henna machine wiring (first draft, nothing here has been built or tested)',fontsize=15,weight='bold')
# power line
box(1,70,17,13,'Bought sealed\n24 V 5 A adapter\n(UL or ETL mark)'); box(23,72.5,11,8,'Fuse F1\n5 A')
box(44,70,19,13,'STOP button\ncontact A\n(opens when hit)','#fbdcd8'); box(72,70,19,13,'Relay pole 1\nCOM to NO\n(open until green)','#dce8f6')
wire([(18,76.5),(23,76.5)]); wire([(34,76.5),(44,76.5)]); wire([(63,76.5),(72,76.5)]); wire([(91,76.5),(112,76.5)])
lab(101,79,'switched 24 V, 18 AWG',R)
# loads
box(112,71,36,11,'Old printer board, 24 V input\n4 motors: XY left, XY right, lift, pump'); 
dot(101,76.5); wire([(101,76.5),(101,46.5),(112,46.5)]); dot(101,60.5); wire([(101,60.5),(112,60.5)])
box(112,55,36,11,'TMC2209 driver, motor supply\n5th motor: cradle roll\n(large capacitor at its supply pins)')
box(112,42,11,9,'Fuse F2\n3 A'); wire([(123,46.5),(127,46.5)]); box(127,41,21,11,'24 V to 5 V\nconverter, 5 A')
wire([(137.5,41),(137.5,35)],'#d9822b'); box(112,24,36,11,'2 servos: lean and paste valve\n1000 µF capacitor across 5 V')
# coil circuit
dot(39,76.5); wire([(39,76.5),(39,49.5),(44,49.5)],R,1.6)
box(44,43,19,13,'STOP button\ncontact B\n(opens when hit)','#fbdcd8'); wire([(63,49.5),(68,49.5)],R,1.6); dot(68,49.5)
wire([(68,49.5),(68,58),(72,58)],R,1.6); wire([(68,49.5),(68,43),(72,43)],R,1.6)
box(72,53.5,19,9,'GREEN restart\n(press to close)','#d9efd9'); box(72,37.5,19,11,'Relay pole 2\nCOM to NO\n(holds itself on)','#dce8f6')
wire([(91,58),(95,58),(95,43),(91,43)],R,1.6); dot(95,43); wire([(95,43),(95,29.5),(91,29.5)],R,1.6)
box(72,24,19,11,'Relay coil, 24 V\ncoil pins','#dce8f6'); wire([(72,29.5),(39,29.5),(39,17)],K,1.6)
lab(55,33.5,'1N4007 diode across the coil,\nstripe on the + side',K)
lab(55,59.5,'thin wires, 22 AWG',R)
# ground
wire([(9.5,70),(9.5,17),(149,17)],K,3); lab(30,14.4,'0 V common line: adapter, relay coil, board, driver, converter, servos, Pico',K,ha='left'); dot(39,17,K)
for x in (149,): wire([(x,17),(x,76.5),(148,76.5)],K,1.8); 
for y in (60.5,46.5,29.5): wire([(148,y),(149,y)],K,1.8)
# signals
box(12,1,20,10,'Laptop\n(Klipper, cameras)','#eee7f7'); box(50,1,28,10,'Raspberry Pi Pico\npowered by USB only','#eee7f7')
wire([(32,6),(50,6)],B,1.8,'--'); lab(41,8,'USB',B)
wire([(22,1),(22,-3),(153,-3),(153,79),(148,79)],B,1.8,'--'); lab(88,-1.2,'second USB cable, laptop to the old printer board',B)
wire([(56,11),(56,17)],K,1.8); dot(56,17,K)
lab(1,-7,'Use the contact and coil numbers printed on the relay you buy. Check the driver data sheet: may its logic pin stay powered from the Pico when motor power is off?',K,ha='left')
wire([(78,8.5),(108,8.5),(108,29.5),(112,29.5)],B,1.8,'--'); wire([(108,29.5),(108,57.5),(112,57.5)],B,1.8,'--')
lab(93,10.4,'signals: 2 servos, step / dir / enable',B)
f.savefig('wiring.png',dpi=130,bbox_inches='tight')
