#!/usr/bin/env python3
"""Pin-mode loop presets (src/project.v, uio[3:2]; PRESETS in loop_model.py).

For each class of PFD frequencies, every LOOP_A setting (ICP, R1SEL, R3_BYP; LOOP_B = 0 in
pin mode) is checked at four f_pfd across the class: >= 45 deg phase margin and <= 3 dB
closed-loop peaking at the nominal Kv, >= 38 deg with Kv x0.65 / x1.35.  Among the settings
that pass everywhere, the one with the lowest worst-case integer-N jitter (12 kHz - 20 MHz,
noise sources of pll_phase_noise.py at f_vco = 800 MHz) is printed next to the preset that
src/project.v implements.  Kv / f_vco is nearly the same in every band, so the loop gain
Icp Kv / N_tot = Icp (Kv / f_vco) f_pfd, and the best setting, depend on f_pfd only.
usage: loop_opt.py
"""
import itertools

import numpy as np

import pll_phase_noise as pn
from loop_model import PRESETS


def worst(setting, span, kv, c_vco, s_cp):
    """Worst-case jitter over the f_pfd span, or None if a stability check fails."""
    tj = []
    for fpfd in span:
        if not pn.robust(setting, fpfd, kv, c_vco, s_cp):
            return None
        tj.append(pn.jitter(sum(pn.budget(setting, fpfd, False, kv, c_vco, s_cp)[0].values())))
    return max(tj)


if __name__ == '__main__':
    kv = pn.kv_post_layout()
    _, c_vco, _, _ = pn.vco_noise()
    s_cp = {code: pn.cp_noise(code) for code in range(16)}
    for p, ((lo, hi), r1, r3, code) in sorted(PRESETS.items(), key=lambda x: -x[1][0][0]):
        span = np.geomspace(lo, hi, 4)
        res = []
        for s in itertools.product(range(16), range(6), (0, 1), (0,)):
            w = worst(s, span, kv, c_vco, s_cp)
            if w is not None:
                res.append((w, s))
        res.sort()
        impl = (code, r1, r3, 0)
        w_impl = worst(impl, span, kv, c_vco, s_cp)
        print(f'preset {p}: f_pfd {lo / 1e6:4.1f} - {hi / 1e6:4.1f} MHz')
        print(f'  implemented [{pn.setting_name(impl)}]: worst-case jitter '
              + (f'{w_impl * 1e12:.2f} ps' if w_impl is not None else 'FAILS the stability checks'))
        for w, s in res[:3]:
            print(f'  candidate   [{pn.setting_name(s)}]: worst-case jitter {w * 1e12:.2f} ps')
        for fpfd in (lo, hi):
            L, fc, pm, pk = pn.budget(impl, fpfd, False, kv, c_vco, s_cp)
            print(f'    implemented at f_pfd {fpfd / 1e6:4.1f} MHz: fc {fc / 1e6:.2f} MHz, PM {pm:.1f} deg, '
                  f'peaking {pk:.1f} dB, jitter {pn.jitter(sum(L.values())) * 1e12:.2f} ps')
