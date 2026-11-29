# T2: behavior of JSBSim sensor components (accelerometer/gyro, set_dt order, channel rate).
# Setup: R=$(python3 -c "import jsbsim;print(jsbsim.get_default_root_dir())"); mkdir d2; cp -r $R/aircraft $R/engine $R/systems d2/
#   cp imu_test.xml d2/aircraft/f16/Systems/ ; in f16.xml add <system file="imu_test"/> below <system file="hook"/>
# Run: python3 t2_jsbsim_sensor_davranisi.py $PWD/d2
import jsbsim, numpy as np, sys
ft=0.3048
def run(dt, pre, T=10.0):
    fdm=jsbsim.FGFDMExec(sys.argv[1]); fdm.set_debug_level(0)
    if pre: fdm.set_dt(dt)
    fdm.load_model('f16')
    if not pre: fdm.set_dt(dt)
    fdm['ic/lat-geod-deg']=39.9; fdm['ic/long-gc-deg']=32.8; fdm['ic/h-sl-ft']=40000
    fdm['ic/vt-kts']=378; fdm['ic/psi-true-deg']=90
    fdm.run_ic(); fdm['propulsion/set-running']=-1; fdm['fcs/throttle-cmd-norm']=0.8
    R=[]
    while fdm.get_sim_time()<T:
        t=fdm.get_sim_time()
        fdm['fcs/aileron-cmd-norm']=0.3 if 2<t<4 else 0.0
        fdm['fcs/elevator-cmd-norm']=-0.1 if 5<t<7 else 0.0
        fdm.run(); m=fdm['inertia/mass-slugs']
        R.append([fdm['forces/fbx-total-lbs']/m,fdm['forces/fby-total-lbs']/m,fdm['forces/fbz-total-lbs']/m,
          fdm['imu/ax'],fdm['imu/ay'],fdm['imu/az'],fdm['imu/gx_drift']-fdm['velocities/pi-rad_sec'],fdm['accelerations/Nz'],
          fdm['inertia/cg-x-in'],fdm['inertia/cg-y-in'],fdm['inertia/cg-z-in'],fdm['simulation/channel-dt']])
    return np.array(R)
for pre in (False,True):
  for dt in (1/120,1/480):
    A=run(dt,pre)
    print(f"set_dt {'BEFORE' if pre else 'AFTER'} dt=1/{round(1/dt)} channel-dt={A[-1,11]:.6f}  drift_end={A[-1,6]:.4f}")
print("CG [in]:", A[0,8:11], A[-1,8:11])
d0=np.abs(A[:,3:6]-A[:,0:3]).max()*ft; d1=np.abs(A[1:,3:6]-A[:-1,0:3]).max()*ft
print("acc - F/m same step:",d0,"  shifted by one step:",d1)
print("Nz*g0 vs -fz(previous step):", np.abs(A[1:,7]*9.80665 + A[:-1,2]*ft).max())
