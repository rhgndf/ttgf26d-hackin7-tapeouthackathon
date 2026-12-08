v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {d2s -- generated from analog/scripts/pll_design.py} -100 -260 0 0 0.6 0.6 {}
C {devices/iopin.sym} -300 -160 0 0 {name=p0 lab=vdd}
C {devices/iopin.sym} -300 -130 0 0 {name=p1 lab=vss}
C {devices/ipin.sym} -300 -100 0 0 {name=p2 lab=inp}
C {devices/ipin.sym} -300 -70 0 0 {name=p3 lab=inn}
C {devices/ipin.sym} -300 -40 0 0 {name=p4 lab=vc}
C {devices/ipin.sym} -300 -10 0 0 {name=p5 lab=enb}
C {devices/opin.sym} -300 20 0 1 {name=p6 lab=out}
C {symbols/pfet_03v3.sym} 0 -160 0 0 {name=MPT L=0.5u W=8u nf=2 m=1 model=pfet_03v3 spiceprefix=X ad=0.72p as=1.44p pd=8.36u ps=16.72u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 20 -190 20 -210 {lab=vdd}
C {devices/lab_pin.sym} 20 -210 3 0 {name=l1 sig_type=std_logic lab=vdd}
N -20 -160 -40 -160 {lab=vc}
C {devices/lab_pin.sym} -40 -160 0 0 {name=l2 sig_type=std_logic lab=vc}
N 20 -130 20 -110 {lab=ts}
C {devices/lab_pin.sym} 20 -110 1 0 {name=l3 sig_type=std_logic lab=ts}
N 20 -160 40 -160 {lab=vdd}
C {devices/lab_pin.sym} 40 -160 0 1 {name=l4 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 200 -160 0 0 {name=MPA L=0.28u W=4u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 220 -190 220 -210 {lab=ts}
C {devices/lab_pin.sym} 220 -210 3 0 {name=l5 sig_type=std_logic lab=ts}
N 180 -160 160 -160 {lab=inp}
C {devices/lab_pin.sym} 160 -160 0 0 {name=l6 sig_type=std_logic lab=inp}
N 220 -130 220 -110 {lab=a}
C {devices/lab_pin.sym} 220 -110 1 0 {name=l7 sig_type=std_logic lab=a}
N 220 -160 240 -160 {lab=vdd}
C {devices/lab_pin.sym} 240 -160 0 1 {name=l8 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 400 -160 0 0 {name=MPB L=0.28u W=4u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 420 -190 420 -210 {lab=ts}
C {devices/lab_pin.sym} 420 -210 3 0 {name=l9 sig_type=std_logic lab=ts}
N 380 -160 360 -160 {lab=inn}
C {devices/lab_pin.sym} 360 -160 0 0 {name=l10 sig_type=std_logic lab=inn}
N 420 -130 420 -110 {lab=b}
C {devices/lab_pin.sym} 420 -110 1 0 {name=l11 sig_type=std_logic lab=b}
N 420 -160 440 -160 {lab=vdd}
C {devices/lab_pin.sym} 440 -160 0 1 {name=l12 sig_type=std_logic lab=vdd}
C {symbols/nfet_03v3.sym} 600 -160 0 0 {name=MNB L=0.5u W=2u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.36p as=0.36p pd=4.36u ps=4.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 620 -190 620 -210 {lab=b}
C {devices/lab_pin.sym} 620 -210 3 0 {name=l13 sig_type=std_logic lab=b}
N 580 -160 560 -160 {lab=b}
C {devices/lab_pin.sym} 560 -160 0 0 {name=l14 sig_type=std_logic lab=b}
N 620 -130 620 -110 {lab=vss}
C {devices/lab_pin.sym} 620 -110 1 0 {name=l15 sig_type=std_logic lab=vss}
N 620 -160 640 -160 {lab=vss}
C {devices/lab_pin.sym} 640 -160 0 1 {name=l16 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 800 -160 0 0 {name=MNA L=0.5u W=2u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.36p as=0.36p pd=4.36u ps=4.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 820 -190 820 -210 {lab=a}
C {devices/lab_pin.sym} 820 -210 3 0 {name=l17 sig_type=std_logic lab=a}
N 780 -160 760 -160 {lab=b}
C {devices/lab_pin.sym} 760 -160 0 0 {name=l18 sig_type=std_logic lab=b}
N 820 -130 820 -110 {lab=vss}
C {devices/lab_pin.sym} 820 -110 1 0 {name=l19 sig_type=std_logic lab=vss}
N 820 -160 840 -160 {lab=vss}
C {devices/lab_pin.sym} 840 -160 0 1 {name=l20 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 1000 -160 0 0 {name=MENA L=0.28u W=0.5u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.09p as=0.09p pd=1.36u ps=1.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1020 -190 1020 -210 {lab=a}
C {devices/lab_pin.sym} 1020 -210 3 0 {name=l21 sig_type=std_logic lab=a}
N 980 -160 960 -160 {lab=enb}
C {devices/lab_pin.sym} 960 -160 0 0 {name=l22 sig_type=std_logic lab=enb}
N 1020 -130 1020 -110 {lab=vss}
C {devices/lab_pin.sym} 1020 -110 1 0 {name=l23 sig_type=std_logic lab=vss}
N 1020 -160 1040 -160 {lab=vss}
C {devices/lab_pin.sym} 1040 -160 0 1 {name=l24 sig_type=std_logic lab=vss}
C {symbols/pfet_03v3.sym} 0 20 0 0 {name=XO1p L=0.28u W=3u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.54p as=0.54p pd=6.36u ps=6.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 20 -10 20 -30 {lab=vdd}
C {devices/lab_pin.sym} 20 -30 3 0 {name=l25 sig_type=std_logic lab=vdd}
N -20 20 -40 20 {lab=a}
C {devices/lab_pin.sym} -40 20 0 0 {name=l26 sig_type=std_logic lab=a}
N 20 50 20 70 {lab=c}
C {devices/lab_pin.sym} 20 70 1 0 {name=l27 sig_type=std_logic lab=c}
N 20 20 40 20 {lab=vdd}
C {devices/lab_pin.sym} 40 20 0 1 {name=l28 sig_type=std_logic lab=vdd}
C {symbols/nfet_03v3.sym} 200 20 0 0 {name=XO1n L=0.28u W=1.5u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.27p as=0.27p pd=3.36u ps=3.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 220 -10 220 -30 {lab=c}
C {devices/lab_pin.sym} 220 -30 3 0 {name=l29 sig_type=std_logic lab=c}
N 180 20 160 20 {lab=a}
C {devices/lab_pin.sym} 160 20 0 0 {name=l30 sig_type=std_logic lab=a}
N 220 50 220 70 {lab=vss}
C {devices/lab_pin.sym} 220 70 1 0 {name=l31 sig_type=std_logic lab=vss}
N 220 20 240 20 {lab=vss}
C {devices/lab_pin.sym} 240 20 0 1 {name=l32 sig_type=std_logic lab=vss}
C {symbols/pfet_03v3.sym} 400 20 0 0 {name=XO2p L=0.28u W=8u nf=2 m=1 model=pfet_03v3 spiceprefix=X ad=0.72p as=1.44p pd=8.36u ps=16.72u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 420 -10 420 -30 {lab=vdd}
C {devices/lab_pin.sym} 420 -30 3 0 {name=l33 sig_type=std_logic lab=vdd}
N 380 20 360 20 {lab=c}
C {devices/lab_pin.sym} 360 20 0 0 {name=l34 sig_type=std_logic lab=c}
N 420 50 420 70 {lab=out}
C {devices/lab_pin.sym} 420 70 1 0 {name=l35 sig_type=std_logic lab=out}
N 420 20 440 20 {lab=vdd}
C {devices/lab_pin.sym} 440 20 0 1 {name=l36 sig_type=std_logic lab=vdd}
C {symbols/nfet_03v3.sym} 600 20 0 0 {name=XO2n L=0.28u W=4u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 620 -10 620 -30 {lab=out}
C {devices/lab_pin.sym} 620 -30 3 0 {name=l37 sig_type=std_logic lab=out}
N 580 20 560 20 {lab=c}
C {devices/lab_pin.sym} 560 20 0 0 {name=l38 sig_type=std_logic lab=c}
N 620 50 620 70 {lab=vss}
C {devices/lab_pin.sym} 620 70 1 0 {name=l39 sig_type=std_logic lab=vss}
N 620 20 640 20 {lab=vss}
C {devices/lab_pin.sym} 640 20 0 1 {name=l40 sig_type=std_logic lab=vss}
