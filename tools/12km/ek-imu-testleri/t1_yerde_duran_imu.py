# T1: f16 at rest on the runway, brakes on. Are JSBSim f = F/m and pi,qi,ri true IMU quantities?
# Usage: python3 t1_yerde_duran_imu.py
# Expected: |f| ~ 9.8017 m/s2 (J2 + centrifugal, 0 m), |w_ib| ~ 7.29212e-5 rad/s (Earth rate)
import jsbsim, numpy as np, math
ft=0.3048
fdm = jsbsim.FGFDMExec(None); fdm.set_debug_level(0)
fdm.load_model('f16')
fdm['ic/lat-geod-deg']=39.9; fdm['ic/long-gc-deg']=32.8
fdm['ic/h-agl-ft']=0.0; fdm['ic/terrain-elevation-ft']=0.0
fdm['ic/vt-kts']=0; fdm['ic/psi-true-deg']=90; fdm['ic/theta-deg']=0; fdm['ic/phi-deg']=0
fdm.run_ic()
fdm['fcs/throttle-cmd-norm']=0; fdm['fcs/left-brake-cmd-norm']=1; fdm['fcs/right-brake-cmd-norm']=1
fdm['fcs/center-brake-cmd-norm']=1
F=[];W=[];Wr=[];N=[]
for i in range(int(20/fdm.get_delta_t())):
    fdm.run()
    t=fdm.get_sim_time()
    if t>15:
        m=fdm['inertia/mass-slugs']
        F.append(np.array([fdm['forces/fbx-total-lbs'],fdm['forces/fby-total-lbs'],fdm['forces/fbz-total-lbs']])/m*ft)
        W.append([fdm['velocities/pi-rad_sec'],fdm['velocities/qi-rad_sec'],fdm['velocities/ri-rad_sec']])
        Wr.append([fdm['velocities/p-rad_sec'],fdm['velocities/q-rad_sec'],fdm['velocities/r-rad_sec']])
        N.append([fdm['accelerations/Nx'],fdm['accelerations/Ny'],fdm['accelerations/Nz']])
F=np.array(F).mean(0);W=np.array(W).mean(0);Wr=np.array(Wr).mean(0);N=np.array(N).mean(0)
print('dt',fdm.get_delta_t(),'gravity-model',fdm['simulation/gravity-model'])
print('f_body mean [m/s2]',F,'|f|',np.linalg.norm(F))
print('N*g0', N*9.80665)
print('w_ib mean',W,'|w_ib|',np.linalg.norm(W))
print('w_eb mean (p,q,r)',Wr,'|w_eb|',np.linalg.norm(Wr))
print('theta,phi,psi', fdm['attitude/theta-deg'],fdm['attitude/phi-deg'],fdm['attitude/psi-deg'], 'vt',fdm['velocities/vt-fps']*ft, 'h agl', fdm['position/h-agl-ft']*ft)
lat=math.radians(39.9); Om=7.292115e-5
print('expected Earth rate NED:', Om*math.cos(lat), 0, -Om*math.sin(lat))
