#!/usr/bin/env python3
"""Closed-loop lock figure for the docs and the numbers next to it.

usage: plot_lock.py OUT.png DAT FREF N LABEL [DAT FREF N LABEL ...]

DAT are tb_pll.py results (columns: ckv, Vc, ref, fb, up, dn, i(Vdd)).  f_vco = 2 f_ckv,
averaged over one reference period (N ckv periods), as the phase detector sees it.  Printed
per run: the time after which f_vco stays within 0.4 % (the default LOCK tolerance of the
frequency counter, TOL = 4 at N = 16) and within 0.1 %, and over the last 0.25 us of the
run: the mean frequency error, the ripple of Vc, the static phase offset between the
reference and feedback edges and the supply current.
"""
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from spicelib import crossings

VDD = 3.3
TAIL = 0.25e-6          # final window for the steady-state numbers
COLORS = ['#2a6fdb', '#e07a1f']


def analyse(fn, fref, n):
    t, ck, vc, ref, fb, up, dn, idd = np.loadtxt(fn).T[:8]
    ce = crossings(t, ck, VDD / 2)
    f = 2 / np.diff(ce)                                  # f_vco, one value per ckv period
    fs = np.convolve(f, np.ones(n) / n, mode='valid')    # over one reference period
    ts = ce[n:]
    target = 2 * n * fref
    err = fs / target - 1

    def settle(tol):
        bad = np.where(np.abs(err) > tol)[0]
        return ts[bad[-1]] if len(bad) else ts[0]

    t_end = t[-1]
    tail = ts > t_end - TAIL
    rc, fc = crossings(t, ref, VDD / 2), crossings(t, fb, VDD / 2)
    fc = fc[fc > t_end - TAIL]
    pe = np.array([x - rc[np.argmin(np.abs(rc - x))] for x in fc])
    m = t > t_end - TAIL
    return dict(t=t, vc=vc, ts=ts, fs=fs, target=target, t_end=t_end,
                t04=settle(4e-3), t01=settle(1e-3), err_ppm=err[tail].mean() * 1e6,
                ripple=np.ptp(vc[m]), phase=pe.mean(), idd=-idd[m].mean())


def main():
    out, args = sys.argv[1], sys.argv[2:]
    runs = [(args[i], float(args[i + 1]), int(args[i + 2]), args[i + 3]) for i in range(0, len(args), 4)]
    fig, ax = plt.subplots(2, 1, figsize=(8, 5.6), sharex=True)
    for (fn, fref, n, label), color in zip(runs, COLORS):
        r = analyse(fn, fref, n)
        locked = lambda x: f'{x * 1e6:.2f} us' if x < r['t_end'] - 1e-9 else f'> {r["t_end"] * 1e6:.1f} us'
        print(f'{label}: target {r["target"] / 1e6:.0f} MHz, within 0.4 % after {locked(r["t04"])}, '
              f'0.1 % after {locked(r["t01"])}; last {TAIL * 1e6:.2f} us: error {r["err_ppm"]:+.0f} ppm, '
              f'Vc ripple {r["ripple"] * 1e3:.0f} mV pk-pk, phase offset {r["phase"] * 1e12:+.0f} ps, '
              f'supply {r["idd"] * 1e3:.2f} mA')
        ax[0].plot(r['ts'] * 1e6, r['fs'] / 1e6, color=color, lw=1.5, label=label)
        ax[1].plot(r['t'] * 1e6, r['vc'], color=color, lw=0.8, label=label)
        ax[0].axhline(r['target'] / 1e6, color='0.4', lw=0.8, ls='--')
    ax[0].set_ylabel('f_vco (MHz), averaged\nover one reference period')
    ax[0].set_ylim(780, 860)
    ax[0].legend(loc='upper right', frameon=False)
    ax[1].set_ylabel('VCO control node vcv (V)')
    ax[1].set_xlabel('time (us)')
    for a in ax:
        a.grid(color='0.9', lw=0.6)
        a.spines[['top', 'right']].set_visible(False)
    fig.tight_layout()
    fig.savefig(out, dpi=100)
    print('wrote', out)


if __name__ == '__main__':
    main()
