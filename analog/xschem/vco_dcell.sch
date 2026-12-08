v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {vco_dcell -- generated from analog/scripts/pll_design.py} -100 -260 0 0 0.6 0.6 {}
C {devices/iopin.sym} -300 -160 0 0 {name=p0 lab=vdd}
C {devices/iopin.sym} -300 -130 0 0 {name=p1 lab=vss}
C {devices/ipin.sym} -300 -100 0 0 {name=p2 lab=inp}
C {devices/ipin.sym} -300 -70 0 0 {name=p3 lab=inn}
C {devices/opin.sym} -300 -40 0 1 {name=p4 lab=outp}
C {devices/opin.sym} -300 -10 0 1 {name=p5 lab=outn}
C {devices/ipin.sym} -300 20 0 0 {name=p6 lab=vbn}
C {devices/ipin.sym} -300 50 0 0 {name=p7 lab=vc}
C {devices/ipin.sym} -300 80 0 0 {name=p8 lab=vcc}
C {devices/ipin.sym} -300 110 0 0 {name=p9 lab=b0}
C {devices/ipin.sym} -300 140 0 0 {name=p10 lab=b1}
C {symbols/nfet_03v3.sym} 0 -160 0 0 {name=M1 L=0.28u W=8u nf=2 m=1 model=nfet_03v3 spiceprefix=X ad=0.72p as=1.44p pd=8.36u ps=16.72u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 20 -190 20 -210 {lab=outn}
C {devices/lab_pin.sym} 20 -210 3 0 {name=l1 sig_type=std_logic lab=outn}
N -20 -160 -40 -160 {lab=inp}
C {devices/lab_pin.sym} -40 -160 0 0 {name=l2 sig_type=std_logic lab=inp}
N 20 -130 20 -110 {lab=tail}
C {devices/lab_pin.sym} 20 -110 1 0 {name=l3 sig_type=std_logic lab=tail}
N 20 -160 40 -160 {lab=vss}
C {devices/lab_pin.sym} 40 -160 0 1 {name=l4 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 200 -160 0 0 {name=M2 L=0.28u W=8u nf=2 m=1 model=nfet_03v3 spiceprefix=X ad=0.72p as=1.44p pd=8.36u ps=16.72u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 220 -190 220 -210 {lab=outp}
C {devices/lab_pin.sym} 220 -210 3 0 {name=l5 sig_type=std_logic lab=outp}
N 180 -160 160 -160 {lab=inn}
C {devices/lab_pin.sym} 160 -160 0 0 {name=l6 sig_type=std_logic lab=inn}
N 220 -130 220 -110 {lab=tail}
C {devices/lab_pin.sym} 220 -110 1 0 {name=l7 sig_type=std_logic lab=tail}
N 220 -160 240 -160 {lab=vss}
C {devices/lab_pin.sym} 240 -160 0 1 {name=l8 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 400 -160 0 0 {name=MT L=0.5u W=16u nf=4 m=1 model=nfet_03v3 spiceprefix=X ad=1.44p as=2.16p pd=16.72u ps=25.08u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 420 -190 420 -210 {lab=tail}
C {devices/lab_pin.sym} 420 -210 3 0 {name=l9 sig_type=std_logic lab=tail}
N 380 -160 360 -160 {lab=vbn}
C {devices/lab_pin.sym} 360 -160 0 0 {name=l10 sig_type=std_logic lab=vbn}
N 420 -130 420 -110 {lab=vss}
C {devices/lab_pin.sym} 420 -110 1 0 {name=l11 sig_type=std_logic lab=vss}
N 420 -160 440 -160 {lab=vss}
C {devices/lab_pin.sym} 440 -160 0 1 {name=l12 sig_type=std_logic lab=vss}
C {symbols/pfet_03v3.sym} 600 -160 0 0 {name=MLpa L=0.35u W=8u nf=2 m=1 model=pfet_03v3 spiceprefix=X ad=0.72p as=1.44p pd=8.36u ps=16.72u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 620 -190 620 -210 {lab=vdd}
C {devices/lab_pin.sym} 620 -210 3 0 {name=l13 sig_type=std_logic lab=vdd}
N 580 -160 560 -160 {lab=outp}
C {devices/lab_pin.sym} 560 -160 0 0 {name=l14 sig_type=std_logic lab=outp}
N 620 -130 620 -110 {lab=outp}
C {devices/lab_pin.sym} 620 -110 1 0 {name=l15 sig_type=std_logic lab=outp}
N 620 -160 640 -160 {lab=vdd}
C {devices/lab_pin.sym} 640 -160 0 1 {name=l16 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 800 -160 0 0 {name=MLpf L=0.35u W=4u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 820 -190 820 -210 {lab=vdd}
C {devices/lab_pin.sym} 820 -210 3 0 {name=l17 sig_type=std_logic lab=vdd}
N 780 -160 760 -160 {lab=vc}
C {devices/lab_pin.sym} 760 -160 0 0 {name=l18 sig_type=std_logic lab=vc}
N 820 -130 820 -110 {lab=outp}
C {devices/lab_pin.sym} 820 -110 1 0 {name=l19 sig_type=std_logic lab=outp}
N 820 -160 840 -160 {lab=vdd}
C {devices/lab_pin.sym} 840 -160 0 1 {name=l20 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 1000 -160 0 0 {name=MLpc L=0.35u W=4u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1020 -190 1020 -210 {lab=vdd}
C {devices/lab_pin.sym} 1020 -210 3 0 {name=l21 sig_type=std_logic lab=vdd}
N 980 -160 960 -160 {lab=vcc}
C {devices/lab_pin.sym} 960 -160 0 0 {name=l22 sig_type=std_logic lab=vcc}
N 1020 -130 1020 -110 {lab=outp}
C {devices/lab_pin.sym} 1020 -110 1 0 {name=l23 sig_type=std_logic lab=outp}
N 1020 -160 1040 -160 {lab=vdd}
C {devices/lab_pin.sym} 1040 -160 0 1 {name=l24 sig_type=std_logic lab=vdd}
C {symbols/nfet_03v3.sym} 1200 -160 0 0 {name=MC0p L=4.4u W=2u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.36p as=0.36p pd=4.36u ps=4.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1220 -190 1220 -210 {lab=x0p}
C {devices/lab_pin.sym} 1220 -210 3 0 {name=l25 sig_type=std_logic lab=x0p}
N 1180 -160 1160 -160 {lab=outp}
C {devices/lab_pin.sym} 1160 -160 0 0 {name=l26 sig_type=std_logic lab=outp}
N 1220 -130 1220 -110 {lab=x0p}
C {devices/lab_pin.sym} 1220 -110 1 0 {name=l27 sig_type=std_logic lab=x0p}
N 1220 -160 1240 -160 {lab=vss}
C {devices/lab_pin.sym} 1240 -160 0 1 {name=l28 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 1400 -160 0 0 {name=MS0p L=0.28u W=3u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.54p as=0.54p pd=6.36u ps=6.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1420 -190 1420 -210 {lab=x0p}
C {devices/lab_pin.sym} 1420 -210 3 0 {name=l29 sig_type=std_logic lab=x0p}
N 1380 -160 1360 -160 {lab=b0}
C {devices/lab_pin.sym} 1360 -160 0 0 {name=l30 sig_type=std_logic lab=b0}
N 1420 -130 1420 -110 {lab=vss}
C {devices/lab_pin.sym} 1420 -110 1 0 {name=l31 sig_type=std_logic lab=vss}
N 1420 -160 1440 -160 {lab=vss}
C {devices/lab_pin.sym} 1440 -160 0 1 {name=l32 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 0 20 0 0 {name=MC1p L=4.4u W=4u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 20 -10 20 -30 {lab=x1p}
C {devices/lab_pin.sym} 20 -30 3 0 {name=l33 sig_type=std_logic lab=x1p}
N -20 20 -40 20 {lab=outp}
C {devices/lab_pin.sym} -40 20 0 0 {name=l34 sig_type=std_logic lab=outp}
N 20 50 20 70 {lab=x1p}
C {devices/lab_pin.sym} 20 70 1 0 {name=l35 sig_type=std_logic lab=x1p}
N 20 20 40 20 {lab=vss}
C {devices/lab_pin.sym} 40 20 0 1 {name=l36 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 200 20 0 0 {name=MS1p L=0.28u W=6u nf=2 m=1 model=nfet_03v3 spiceprefix=X ad=0.54p as=1.08p pd=6.36u ps=12.72u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 220 -10 220 -30 {lab=x1p}
C {devices/lab_pin.sym} 220 -30 3 0 {name=l37 sig_type=std_logic lab=x1p}
N 180 20 160 20 {lab=b1}
C {devices/lab_pin.sym} 160 20 0 0 {name=l38 sig_type=std_logic lab=b1}
N 220 50 220 70 {lab=vss}
C {devices/lab_pin.sym} 220 70 1 0 {name=l39 sig_type=std_logic lab=vss}
N 220 20 240 20 {lab=vss}
C {devices/lab_pin.sym} 240 20 0 1 {name=l40 sig_type=std_logic lab=vss}
C {symbols/pfet_03v3.sym} 400 20 0 0 {name=MLna L=0.35u W=8u nf=2 m=1 model=pfet_03v3 spiceprefix=X ad=0.72p as=1.44p pd=8.36u ps=16.72u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 420 -10 420 -30 {lab=vdd}
C {devices/lab_pin.sym} 420 -30 3 0 {name=l41 sig_type=std_logic lab=vdd}
N 380 20 360 20 {lab=outn}
C {devices/lab_pin.sym} 360 20 0 0 {name=l42 sig_type=std_logic lab=outn}
N 420 50 420 70 {lab=outn}
C {devices/lab_pin.sym} 420 70 1 0 {name=l43 sig_type=std_logic lab=outn}
N 420 20 440 20 {lab=vdd}
C {devices/lab_pin.sym} 440 20 0 1 {name=l44 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 600 20 0 0 {name=MLnf L=0.35u W=4u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 620 -10 620 -30 {lab=vdd}
C {devices/lab_pin.sym} 620 -30 3 0 {name=l45 sig_type=std_logic lab=vdd}
N 580 20 560 20 {lab=vc}
C {devices/lab_pin.sym} 560 20 0 0 {name=l46 sig_type=std_logic lab=vc}
N 620 50 620 70 {lab=outn}
C {devices/lab_pin.sym} 620 70 1 0 {name=l47 sig_type=std_logic lab=outn}
N 620 20 640 20 {lab=vdd}
C {devices/lab_pin.sym} 640 20 0 1 {name=l48 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 800 20 0 0 {name=MLnc L=0.35u W=4u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 820 -10 820 -30 {lab=vdd}
C {devices/lab_pin.sym} 820 -30 3 0 {name=l49 sig_type=std_logic lab=vdd}
N 780 20 760 20 {lab=vcc}
C {devices/lab_pin.sym} 760 20 0 0 {name=l50 sig_type=std_logic lab=vcc}
N 820 50 820 70 {lab=outn}
C {devices/lab_pin.sym} 820 70 1 0 {name=l51 sig_type=std_logic lab=outn}
N 820 20 840 20 {lab=vdd}
C {devices/lab_pin.sym} 840 20 0 1 {name=l52 sig_type=std_logic lab=vdd}
C {symbols/nfet_03v3.sym} 1000 20 0 0 {name=MC0n L=4.4u W=2u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.36p as=0.36p pd=4.36u ps=4.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1020 -10 1020 -30 {lab=x0n}
C {devices/lab_pin.sym} 1020 -30 3 0 {name=l53 sig_type=std_logic lab=x0n}
N 980 20 960 20 {lab=outn}
C {devices/lab_pin.sym} 960 20 0 0 {name=l54 sig_type=std_logic lab=outn}
N 1020 50 1020 70 {lab=x0n}
C {devices/lab_pin.sym} 1020 70 1 0 {name=l55 sig_type=std_logic lab=x0n}
N 1020 20 1040 20 {lab=vss}
C {devices/lab_pin.sym} 1040 20 0 1 {name=l56 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 1200 20 0 0 {name=MS0n L=0.28u W=3u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.54p as=0.54p pd=6.36u ps=6.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1220 -10 1220 -30 {lab=x0n}
C {devices/lab_pin.sym} 1220 -30 3 0 {name=l57 sig_type=std_logic lab=x0n}
N 1180 20 1160 20 {lab=b0}
C {devices/lab_pin.sym} 1160 20 0 0 {name=l58 sig_type=std_logic lab=b0}
N 1220 50 1220 70 {lab=vss}
C {devices/lab_pin.sym} 1220 70 1 0 {name=l59 sig_type=std_logic lab=vss}
N 1220 20 1240 20 {lab=vss}
C {devices/lab_pin.sym} 1240 20 0 1 {name=l60 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 1400 20 0 0 {name=MC1n L=4.4u W=4u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1420 -10 1420 -30 {lab=x1n}
C {devices/lab_pin.sym} 1420 -30 3 0 {name=l61 sig_type=std_logic lab=x1n}
N 1380 20 1360 20 {lab=outn}
C {devices/lab_pin.sym} 1360 20 0 0 {name=l62 sig_type=std_logic lab=outn}
N 1420 50 1420 70 {lab=x1n}
C {devices/lab_pin.sym} 1420 70 1 0 {name=l63 sig_type=std_logic lab=x1n}
N 1420 20 1440 20 {lab=vss}
C {devices/lab_pin.sym} 1440 20 0 1 {name=l64 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 0 200 0 0 {name=MS1n L=0.28u W=6u nf=2 m=1 model=nfet_03v3 spiceprefix=X ad=0.54p as=1.08p pd=6.36u ps=12.72u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 20 170 20 150 {lab=x1n}
C {devices/lab_pin.sym} 20 150 3 0 {name=l65 sig_type=std_logic lab=x1n}
N -20 200 -40 200 {lab=b1}
C {devices/lab_pin.sym} -40 200 0 0 {name=l66 sig_type=std_logic lab=b1}
N 20 230 20 250 {lab=vss}
C {devices/lab_pin.sym} 20 250 1 0 {name=l67 sig_type=std_logic lab=vss}
N 20 200 40 200 {lab=vss}
C {devices/lab_pin.sym} 40 200 0 1 {name=l68 sig_type=std_logic lab=vss}
