"""Shared helpers for the ngspice testbenches: model header, run, waveform crossings."""
import os
import re
import subprocess
import tempfile

import numpy as np

PDK = os.path.join(os.environ.get('PDK_ROOT', '/root/pdk'), 'gf180mcuD')
STDCELLS = f'{PDK}/libs.ref/gf180mcu_as_sc_mcu7t3v3/spice/gf180mcu_as_sc_mcu7t3v3.spice'


def header(corner='typical', temp=27):
    c2 = 'typical' if corner in ('typical', 'fs', 'sf') else corner[:2]
    return f""".include {PDK}/libs.tech/ngspice/design.ngspice
.lib {PDK}/libs.tech/ngspice/sm141064.ngspice {corner}
.lib {PDK}/libs.tech/ngspice/sm141064.ngspice res_{c2}
.lib {PDK}/libs.tech/ngspice/sm141064.ngspice moscap_{c2}
.temp {temp}
"""


def bits(names, value, vdd):
    """DC sources that drive the binary code `value` onto the nets `names` (LSB first)."""
    return ''.join(f'V{n} {n} 0 {(value >> k & 1) * vdd}\n' for k, n in enumerate(names))


def run(netlist, timeout=1800, data=None):
    """Run ngspice in batch mode in a scratch directory, so parallel runs never share files.

    Returns (values, log): `name = value` lines printed by the netlist (including @device
    parameters).  With data= the name of the file a `wrdata` in the netlist writes, returns
    (array, log) instead and raises RuntimeError if ngspice did not write it.

    ngspice's output goes to files in the scratch directory while it runs, so a long
    transient can be followed: its progress lines (`Reference value : <time>`) end in
    carriage returns, e.g.  for f in /tmp/ngspice_*/stdout.txt; do tr '\\r' '\\n' < $f | tail -1; done"""
    with tempfile.TemporaryDirectory(prefix='ngspice_') as tmp:
        path = os.path.join(tmp, 'bench.sp')
        with open(path, 'w') as f:
            f.write(netlist)
        streams = [os.path.join(tmp, n) for n in ('stdout.txt', 'stderr.txt')]
        with open(streams[0], 'w') as so, open(streams[1], 'w') as se:
            subprocess.run(['ngspice', '-b', path], cwd=tmp, stdout=so, stderr=se, timeout=timeout)
        out = ''.join(open(s).read() for s in streams)
        if data is not None:
            fn = os.path.join(tmp, data)
            if not os.path.exists(fn):
                raise RuntimeError(f'ngspice wrote no {data}:\n{out[-2000:]}')
            return np.loadtxt(fn), out
    vals = {m[1].lower(): float(m[2])
            for m in re.finditer(r'^\s*(@\S+|[A-Za-z_]\w*)\s*=\s*([-+0-9.eE]+)', out, re.M)}
    return vals, out


def crossings(t, v, level=0.0, rising=True):
    s = v - level
    if rising:
        idx = np.where((s[:-1] < 0) & (s[1:] >= 0))[0]
    else:
        idx = np.where((s[:-1] > 0) & (s[1:] <= 0))[0]
    return t[idx] - s[idx] * (t[idx + 1] - t[idx]) / (s[idx + 1] - s[idx])


def rate(c):
    """Mean frequency of a list of crossing times."""
    return (len(c) - 1) / (c[-1] - c[0])


def freq(t, v, level=0.0, last=20):
    c = crossings(t, v, level)
    if len(c) < 4:
        return None
    return rate(c[-last:] if len(c) > last else c[len(c) // 2:])
