#!/usr/bin/env python3
import sys, numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from spicelib import crossings
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fn = sys.argv[1]; fref = float(sys.argv[2]) if len(sys.argv) > 2 else 25e6; N = float(sys.argv[3]) if len(sys.argv) > 3 else 32
title = sys.argv[4] if len(sys.argv) > 4 else fn
# the locked-state statistics start this long after the lock time (s)
settle = float(sys.argv[5]) if len(sys.argv) > 5 else 1e-6
d = np.loadtxt(fn)
t, ck, vcv, ref, fb, up, dn, idd = d.T[:8]
vdd = 3.3
ce = crossings(t, ck, vdd/2)
per = np.diff(ce); tm = ce[1:]
f = 1/per
# smooth frequency over one reference period
win = int(round(N))
fs = np.convolve(f, np.ones(win)/win, mode='valid'); ts = tm[win-1:]
ftarget = N*fref
# lock time: last time |fs-ftarget| > 0.1%
bad = np.where(np.abs(fs/ftarget - 1) > 1e-3)[0]
tlock = ts[bad[-1]] if len(bad) else ts[0]
locked = tm > tlock + settle
rc = crossings(t, ref, vdd/2); fc = crossings(t, fb, vdd/2)
# static phase error between ref and fb edges (locked part)
pe = np.array([x - rc[np.argmin(np.abs(rc - x))] for x in fc[fc > tlock + settle]])
print(f"target {ftarget/1e6:.3f} MHz, lock time {tlock*1e6:.2f} us")
if locked.sum() > 50:
    pl = per[locked]
    print(f"locked: mean f {1/pl.mean()/1e6:.4f} MHz  (err {((1/pl.mean())/ftarget-1)*1e6:.1f} ppm)")
    print(f"  period jitter (deterministic, rms) {pl.std()*1e12:.3f} ps, pk-pk {np.ptp(pl)*1e12:.2f} ps")
    # TIE (time interval error) vs ideal clock
    tl = ce[1:][locked]
    nidx = np.arange(len(tl)); A = np.vstack([nidx, np.ones_like(nidx)]).T
    sl, ic = np.linalg.lstsq(A, tl, rcond=None)[0]
    tie = tl - (sl*nidx + ic)
    print(f"  TIE rms {tie.std()*1e12:.3f} ps  pk-pk {np.ptp(tie)*1e12:.2f} ps")
    vl = vcv[t > tlock + settle]
    print(f"  vcv mean {vl.mean():.4f} V  ripple pk-pk {np.ptp(vl)*1e3:.3f} mV")
    print(f"  ref->fb static phase error {pe.mean()*1e12:.1f} ps (std {pe.std()*1e12:.2f} ps)")
    print(f"  supply current {-idd[t > tlock].mean()*1e3:.2f} mA")
fig, ax = plt.subplots(3, 1, figsize=(9, 8), sharex=True)
ax[0].plot(ts*1e6, fs/1e6); ax[0].axhline(ftarget/1e6, color='r', ls='--', lw=0.8); ax[0].set_ylabel('f_vco (MHz)')
ax[0].set_title(title)
ax[1].plot(t*1e6, vcv); ax[1].set_ylabel('Vc (V)')
ax[2].plot(t*1e6, up, lw=0.5, label='UP'); ax[2].plot(t*1e6, dn+3.6, lw=0.5, label='DN (+3.6V)'); ax[2].set_ylabel('PFD'); ax[2].legend(loc='upper right')
ax[2].set_xlabel('time (us)')
plt.tight_layout(); plt.savefig(fn.replace('.dat', '.png'), dpi=110)
print("plot", fn.replace('.dat', '.png'))
