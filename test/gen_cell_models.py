#!/usr/bin/env python3
# SPDX-FileCopyrightText: © 2026 Hackin7
# SPDX-License-Identifier: Apache-2.0
"""Write gf180mcu_as_sc_mcu7t3v3_cells.v: simulation models of the 3.3 V standard cells
that the hackin7_pll_dig macro is built from, generated from the cell library's liberty file.

The PDK's own Verilog models (libs.ref/gf180mcu_as_sc_mcu7t3v3/verilog) cannot be used:
dfsrtp_2 (the PFD flip-flop, and every flop with an asynchronous reset) never stores D and
assigns its output port from an always block, and ao211 / aoi211 / oai211 are missing.  The
liberty file is what synthesis mapped the design to, so models built from its `function`,
`three_state` and `ff` statements behave like the cells the macro was synthesised with.

Delays: each output gets one rise and one fall delay, the largest cell_rise / cell_fall of
its timing arcs at a fixed operating point (LOAD, SLEW below, typical corner).  The liberty
has no arcs from the asynchronous clear / preset of dfsrtp_2; ASYNC holds those delays,
measured on the cell's SPICE netlist at the same operating point (ngspice, typical, 27 C,
3.3 V).  A flop output takes the clear / preset delay when its last change came from those
pins.  Flip-flops start at 0 (a known power-up state, so the PFD does not stay at X).
Power pins are ports but are not modelled.

usage: gen_cell_models.py [liberty]     (default: the tt_025C_3v30 file in $PDK_ROOT)
"""
import os
import re
import sys

LOAD = 0.010    # pF, output load of the delay operating point (fan-out of 2-3 plus wire)
SLEW = 0.060    # ns, input transition of the delay operating point
LIB = os.path.join(os.environ.get('PDK_ROOT', '/root/pdk'), 'gf180mcuD', 'libs.ref',
                   'gf180mcu_as_sc_mcu7t3v3', 'lib', 'gf180mcu_as_sc_mcu7t3v3__tt_025C_3v30.lib')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gf180mcu_as_sc_mcu7t3v3_cells.v')
PREFIX = 'gf180mcu_as_sc_mcu7t3v3__'
EXTRA = ['tap_2']   # physical-only cells in the netlist that the liberty does not list
# (preset -> Q rise, clear -> Q fall) in ns, SPICE at LOAD / SLEW (the clock -> Q delay of
# dfsrtp_2 is 0.431 / 0.455 ns, so the PFD reset path is ~3x faster than a clocked change)
ASYNC = {'dfsrtp_2': (0.336, 0.152)}


def groups(text, kind):
    """(argument, body) of every `kind (arg) { ... }` group directly inside text."""
    out, depth, i = [], 0, 0
    pat = re.compile(r'\b' + kind + r'\s*\(\s*"?([^")]*)"?\s*\)\s*\{')
    while True:
        m = pat.search(text, i)
        if not m:
            return out
        depth, j = 1, m.end()
        while depth:
            depth += {'{': 1, '}': -1}.get(text[j], 0)
            j += 1
        out.append((m[1].strip(), text[m.end():j - 1]))
        i = j


def attr(body, name):
    m = re.search(r'\b' + name + r'\s*:\s*"?([^";]*)"?\s*;', body)
    return m[1].strip() if m else None


def expr(f):
    """Liberty boolean function -> Verilog expression."""
    f = f.replace('!', '~').replace('*', '&').replace('+', '|')
    if "'" in f or re.search(r'[\w)]\s+[\w(~]', f):
        raise ValueError(f'unsupported liberty function syntax: {f}')
    return {'1': "1'b1", '0': "1'b0"}.get(f, f)


def table_at(body, which):
    """Bilinear interpolation of a 2-D cell_rise / cell_fall table at (LOAD, SLEW)."""
    g = groups(body, which)
    if not g:
        return None
    t = g[0][1]
    nums = lambda s: [float(x) for x in re.findall(r'[-+0-9.eE]+', s)]
    i1 = nums(re.search(r'index_1\s*\((.*?)\);', t, re.S)[1])
    i2 = nums(re.search(r'index_2\s*\((.*?)\);', t, re.S)[1])
    v = nums(re.search(r'values\s*\((.*?)\);', t, re.S)[1])
    rows = [v[k * len(i2):(k + 1) * len(i2)] for k in range(len(i1))]

    def interp(axis, x):
        k = max(0, min(len(axis) - 2, sum(a <= x for a in axis) - 1))
        return k, (x - axis[k]) / (axis[k + 1] - axis[k])
    # delay_template_7x7: variable_1 = output load, variable_2 = input transition
    a, fa = interp(i1, LOAD)
    b, fb = interp(i2, SLEW)
    r0 = rows[a][b] + fb * (rows[a][b + 1] - rows[a][b])
    r1 = rows[a + 1][b] + fb * (rows[a + 1][b + 1] - rows[a + 1][b])
    return r0 + fa * (r1 - r0)


def delay(pin_body):
    """(rise, fall) in ns: the largest delay over the pin's timing arcs."""
    arcs = [b for _, b in groups(pin_body, 'timing')]
    rise = max([table_at(b, 'cell_rise') or 0 for b in arcs] or [0])
    fall = max([table_at(b, 'cell_fall') or 0 for b in arcs] or [0])
    return rise, fall


def cell_model(name, body):
    pg = [p for p, _ in groups(body, 'pg_pin')]
    pins = {p: b for p, b in groups(body, 'pin')}
    ins = [p for p, b in pins.items() if attr(b, 'direction') == 'input']
    outs = [p for p, b in pins.items() if attr(b, 'direction') == 'output']
    ports = [f'    inout  wire {p},' for p in pg] + [f'    input  wire {p},' for p in ins]
    ports += [f'    output wire {p},' for p in outs]
    lines = [f'module {name} (', *ports]
    lines[-1] = lines[-1].rstrip(',')
    lines.append(');')
    ffs = groups(body, 'ff')
    if ffs:
        (vars_, ff), = ffs
        iq, iqn = [v.strip() for v in vars_.split(',')]
        clk = attr(ff, 'clocked_on').strip('()')
        edge = 'negedge' if clk.startswith('!') else 'posedge'
        clk = clk.lstrip('!')
        clr, pre = attr(ff, 'clear'), attr(ff, 'preset')
        lines.append(f'  reg {iq} = 1\'b0;')
        async_ = bool(clr or pre)
        if async_:
            # level-sensitive clear (dominant) and preset, as in the cell; by_async marks a
            # value set by them, so the output takes their delay
            lines.append(f"  reg by_async = 1'b0;")
            lines.append(f'  wire clr = {expr(clr) if clr else "1\'b0"};')
            lines.append(f'  wire pre = {expr(pre) if pre else "1\'b0"};')
            lines.append(f'  always @({edge} {clk}) if (!clr && !pre) begin {iq} <= '
                         f'{expr(attr(ff, "next_state"))}; by_async <= 1\'b0; end')
            lines.append(f"  always @(clr or pre) if (clr) begin {iq} <= 1'b0; by_async <= 1'b1; end")
            lines.append(f"                       else if (pre) begin {iq} <= 1'b1; by_async <= 1'b1; end")
        else:
            lines.append(f'  always @({edge} {clk}) {iq} <= {expr(attr(ff, "next_state"))};')
        lines.append(f'  wire {iqn} = ~{iq};')
    else:
        async_ = False
    for p in outs:
        f = attr(pins[p], 'function')
        z = attr(pins[p], 'three_state')
        rhs = expr(f)
        if z:
            rhs = f"({expr(z)}) ? 1'bz : {rhs}"
        r, fl = delay(pins[p])
        dly = f' #({r:.3f}, {fl:.3f})' if r or fl else ''
        short = name[len(PREFIX):]
        if async_ and short in ASYNC:
            lines.append(f'  wire {p}_clk, {p}_async;')
            lines.append(f'  assign{dly} {p}_clk = {rhs};')
            lines.append(f'  assign #({ASYNC[short][0]:.3f}, {ASYNC[short][1]:.3f}) {p}_async = {rhs};')
            lines.append(f'  assign {p} = by_async ? {p}_async : {p}_clk;')
        else:
            lines.append(f'  assign{dly} {p} = {rhs};')
    lines.append('endmodule\n')
    return '\n'.join(lines)


def main():
    lib = sys.argv[1] if len(sys.argv) > 1 else LIB
    text = open(lib).read()
    (_, library), = groups(text, 'library')
    cells = groups(library, 'cell')
    out = [f"""// SPDX-FileCopyrightText: © 2026 Hackin7
// SPDX-License-Identifier: Apache-2.0
//
// SIMULATION ONLY - generated by gen_cell_models.py from
//   {os.path.basename(lib)}
// Functional models with one rise / fall delay per output (typical corner, {LOAD * 1e3:g} fF
// load, {SLEW * 1e3:g} ps input transition). Do not edit; re-run the script.

`timescale 1ns / 1ps
"""]
    for name, body in cells:
        out.append(cell_model(name, body))
    for c in EXTRA:
        out.append(f'module {PREFIX}{c} (\n    inout  wire VDD,\n    inout  wire VSS,\n'
                   f'    inout  wire VNW,\n    inout  wire VPW\n);\nendmodule\n')
    with open(OUT, 'w') as f:
        f.write('\n'.join(out))
    print(f'wrote {OUT}: {len(cells) + len(EXTRA)} cells')


if __name__ == '__main__':
    main()
