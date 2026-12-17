import sys,time
from models import *
J={ # name:(fn,yaw,pitch,W,H)
'tank':(tank,-38,17),'ifv':(ifv,-38,17),'kit':(lambda m:soldier(m),-30,8),'art':(rocket,-40,15),'sam':(sam,-40,15),'uav':(drone,-35,24),'fgt':(fighter,-38,26),'stk':(lambda m:fighter(m,1),-38,26),'msl':(missile,-60,14),'nuk':(warhead,-48,20),'sub':(subm,-42,16),'esc':(escort,-40,17),'car':(carrier,-40,24),'squad':(people,-25,10),
'b_civ':(civ,-55,30),'b_mil':(mil,-55,30),'b_yard':(yard,-55,30),'b_infra':(infra,-55,32),'b_air':(airb,-55,34),'b_fort':(fortb,-55,32),'b_aa':(aab,-55,28),'b_well':(well,-55,24),'b_pow':(power,-55,26),'b_hub':(hub,-55,32),
'i_cash':(cash,-60,32),'i_mand':(mand,-55,24),'i_oil':(oilr,-55,24),'i_steel':(steelr,-50,24),'i_chip':(chipr,-55,42),'i_flag':(flagg,-80,8),'i_globe':(radarg,-60,14),'i_lab':(lab,-70,16),'i_eye':(eyeg,-38,18),'i_gear':(gearg,-70,58),'i_medal':(medal,-76,6),'i_tower':(tower,-60,10),'i_hands':(hands,-84,14),'i_bolt':(bolt,-70,8),'i_unity':(heart,-84,8),'i_fist':(fist,-35,10),'i_alarm':(alarmg,-60,16),'i_war':(swords,-86,6)}
P=sys.argv[1:] or list(J)
for k in P:
    f,y,p=J[k];t=time.time();reset();m=M();f(m);big=not k.startswith(('i_'));frame(y,p,1.06,480 if big else 240,320 if big else 240)
    if k=='kit':bpy.context.scene.render.resolution_x=240
    shoot(k,36);print('ART',k,round(time.time()-t,1),flush=True)
