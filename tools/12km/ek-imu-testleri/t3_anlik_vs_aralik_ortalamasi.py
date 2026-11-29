# T3: error when aerialsynth (external) treats JSBSim instantaneous samples as interval means
# (imu.rs:155-205 logic in Python). 5 Hz sine, IMU 200 Hz, records at 1000/120 Hz;
# instantaneous vs trapezoid vs exact interval mean.
import numpy as np
# aerialsynth (external) Records (imu.rs:155-205): record i constant on (t[i-1], t[i]];
# IMU sample = mean over [t-dt/2, t+dt/2]
def as_window(tr, fr, a, b):
    t_first = 2*tr[0]-tr[1]
    start = np.concatenate([[t_first], tr[:-1]])
    cum = np.concatenate([[0], np.cumsum(fr*(tr-start))])
    def integ(t):
        t = np.clip(t, t_first, tr[-1]); i = np.minimum(np.searchsorted(tr, t), len(tr)-1)
        s = np.where(i==0, t_first, tr[np.maximum(i-1,0)]); return cum[i] + fr[i]*(t-s)
    return (integ(b)-integ(a))/(b-a)
nu=5.0; F=lambda t: np.sin(2*np.pi*nu*t)
Fint=lambda a,b: (-np.cos(2*np.pi*nu*b)+np.cos(2*np.pi*nu*a))/(2*np.pi*nu)/(b-a)
fimu=200.0; dt=1/fimu; tk=np.arange(1.0,9.0,dt)
for frec in (1000.0,120.0):
    tr=np.arange(0,10+1e-9,1/frec)
    truth=Fint(tk-dt/2,tk+dt/2)
    for name,fr in (("instant f(t_i)",F(tr)),("trapezoid 1/2(f_i-1+f_i)",np.concatenate([[F(tr[0])],0.5*(F(tr[:-1])+F(tr[1:]))])),("exact interval mean",np.concatenate([[F(tr[0])],Fint(tr[:-1],tr[1:])]))):
        y=as_window(tr,fr,tk-dt/2,tk+dt/2); e=y-truth
        # equivalent time shift: e ~ -tau*dF/dt -> tau = -<e,dF>/<dF,dF>
        dF=2*np.pi*nu*np.cos(2*np.pi*nu*tk); tau=-(e@dF)/(dF@dF)
        print(f"record {frec:6.0f} Hz | {name:24s} | max err {np.abs(e).max():.2e} | equiv. shift {tau*1e3:+.3f} ms")
