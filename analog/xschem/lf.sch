v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {lf -- generated from analog/scripts/pll_design.py} -100 -260 0 0 0.6 0.6 {}
C {devices/iopin.sym} -300 -160 0 0 {name=p0 lab=vdd}
C {devices/iopin.sym} -300 -130 0 0 {name=p1 lab=vss}
C {devices/ipin.sym} -300 -100 0 0 {name=p2 lab=en}
C {devices/ipin.sym} -300 -70 0 0 {name=p3 lab=vclg}
C {devices/ipin.sym} -300 -40 0 0 {name=p4 lab=rs0}
C {devices/ipin.sym} -300 -10 0 0 {name=p5 lab=rs1}
C {devices/ipin.sym} -300 20 0 0 {name=p6 lab=rs2}
C {devices/ipin.sym} -300 50 0 0 {name=p7 lab=rs3}
C {devices/ipin.sym} -300 80 0 0 {name=p8 lab=rs4}
C {devices/ipin.sym} -300 110 0 0 {name=p9 lab=rs5}
C {devices/ipin.sym} -300 140 0 0 {name=p10 lab=r3byp}
C {devices/ipin.sym} -300 170 0 0 {name=p11 lab=dual}
C {devices/opin.sym} -300 200 0 1 {name=p12 lab=vcp}
C {devices/opin.sym} -300 230 0 1 {name=p13 lab=vcv}
C {devices/ipin.sym} -300 260 0 0 {name=p14 lab=vcc}
C {symbols/ppolyf_u_1k.sym} 0 -160 0 0 {name=R100 W=1u L=5u model=ppolyf_u_1k spiceprefix=X m=1}
N 0 -130 0 -110 {lab=vcp}
C {devices/lab_pin.sym} 0 -110 1 0 {name=l1 sig_type=std_logic lab=vcp}
N 0 -190 0 -210 {lab=t0}
C {devices/lab_pin.sym} 0 -210 3 0 {name=l2 sig_type=std_logic lab=t0}
N -20 -160 -40 -160 {lab=vdd}
C {devices/lab_pin.sym} -40 -160 0 0 {name=l3 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 200 -160 0 0 {name=XS0p L=0.28u W=1u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.18p as=0.18p pd=2.36u ps=2.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 220 -190 220 -210 {lab=vdd}
C {devices/lab_pin.sym} 220 -210 3 0 {name=l4 sig_type=std_logic lab=vdd}
N 180 -160 160 -160 {lab=rs0}
C {devices/lab_pin.sym} 160 -160 0 0 {name=l5 sig_type=std_logic lab=rs0}
N 220 -130 220 -110 {lab=rsb0}
C {devices/lab_pin.sym} 220 -110 1 0 {name=l6 sig_type=std_logic lab=rsb0}
N 220 -160 240 -160 {lab=vdd}
C {devices/lab_pin.sym} 240 -160 0 1 {name=l7 sig_type=std_logic lab=vdd}
C {symbols/nfet_03v3.sym} 400 -160 0 0 {name=XS0n L=0.28u W=0.5u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.09p as=0.09p pd=1.36u ps=1.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 420 -190 420 -210 {lab=rsb0}
C {devices/lab_pin.sym} 420 -210 3 0 {name=l8 sig_type=std_logic lab=rsb0}
N 380 -160 360 -160 {lab=rs0}
C {devices/lab_pin.sym} 360 -160 0 0 {name=l9 sig_type=std_logic lab=rs0}
N 420 -130 420 -110 {lab=vss}
C {devices/lab_pin.sym} 420 -110 1 0 {name=l10 sig_type=std_logic lab=vss}
N 420 -160 440 -160 {lab=vss}
C {devices/lab_pin.sym} 440 -160 0 1 {name=l11 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 600 -160 0 0 {name=MT0n L=0.28u W=4u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 620 -190 620 -210 {lab=t0}
C {devices/lab_pin.sym} 620 -210 3 0 {name=l12 sig_type=std_logic lab=t0}
N 580 -160 560 -160 {lab=rs0}
C {devices/lab_pin.sym} 560 -160 0 0 {name=l13 sig_type=std_logic lab=rs0}
N 620 -130 620 -110 {lab=r1m}
C {devices/lab_pin.sym} 620 -110 1 0 {name=l14 sig_type=std_logic lab=r1m}
N 620 -160 640 -160 {lab=vss}
C {devices/lab_pin.sym} 640 -160 0 1 {name=l15 sig_type=std_logic lab=vss}
C {symbols/pfet_03v3.sym} 800 -160 0 0 {name=MT0p L=0.28u W=8u nf=2 m=1 model=pfet_03v3 spiceprefix=X ad=0.72p as=1.44p pd=8.36u ps=16.72u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 820 -190 820 -210 {lab=r1m}
C {devices/lab_pin.sym} 820 -210 3 0 {name=l16 sig_type=std_logic lab=r1m}
N 780 -160 760 -160 {lab=rsb0}
C {devices/lab_pin.sym} 760 -160 0 0 {name=l17 sig_type=std_logic lab=rsb0}
N 820 -130 820 -110 {lab=t0}
C {devices/lab_pin.sym} 820 -110 1 0 {name=l18 sig_type=std_logic lab=t0}
N 820 -160 840 -160 {lab=vdd}
C {devices/lab_pin.sym} 840 -160 0 1 {name=l19 sig_type=std_logic lab=vdd}
C {symbols/ppolyf_u_1k.sym} 1000 -160 0 0 {name=R110 W=1u L=5u model=ppolyf_u_1k spiceprefix=X m=1}
N 1000 -130 1000 -110 {lab=t0}
C {devices/lab_pin.sym} 1000 -110 1 0 {name=l20 sig_type=std_logic lab=t0}
N 1000 -190 1000 -210 {lab=t1}
C {devices/lab_pin.sym} 1000 -210 3 0 {name=l21 sig_type=std_logic lab=t1}
N 980 -160 960 -160 {lab=vdd}
C {devices/lab_pin.sym} 960 -160 0 0 {name=l22 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 1200 -160 0 0 {name=XS1p L=0.28u W=1u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.18p as=0.18p pd=2.36u ps=2.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1220 -190 1220 -210 {lab=vdd}
C {devices/lab_pin.sym} 1220 -210 3 0 {name=l23 sig_type=std_logic lab=vdd}
N 1180 -160 1160 -160 {lab=rs1}
C {devices/lab_pin.sym} 1160 -160 0 0 {name=l24 sig_type=std_logic lab=rs1}
N 1220 -130 1220 -110 {lab=rsb1}
C {devices/lab_pin.sym} 1220 -110 1 0 {name=l25 sig_type=std_logic lab=rsb1}
N 1220 -160 1240 -160 {lab=vdd}
C {devices/lab_pin.sym} 1240 -160 0 1 {name=l26 sig_type=std_logic lab=vdd}
C {symbols/nfet_03v3.sym} 1400 -160 0 0 {name=XS1n L=0.28u W=0.5u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.09p as=0.09p pd=1.36u ps=1.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1420 -190 1420 -210 {lab=rsb1}
C {devices/lab_pin.sym} 1420 -210 3 0 {name=l27 sig_type=std_logic lab=rsb1}
N 1380 -160 1360 -160 {lab=rs1}
C {devices/lab_pin.sym} 1360 -160 0 0 {name=l28 sig_type=std_logic lab=rs1}
N 1420 -130 1420 -110 {lab=vss}
C {devices/lab_pin.sym} 1420 -110 1 0 {name=l29 sig_type=std_logic lab=vss}
N 1420 -160 1440 -160 {lab=vss}
C {devices/lab_pin.sym} 1440 -160 0 1 {name=l30 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 0 20 0 0 {name=MT1n L=0.28u W=4u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 20 -10 20 -30 {lab=t1}
C {devices/lab_pin.sym} 20 -30 3 0 {name=l31 sig_type=std_logic lab=t1}
N -20 20 -40 20 {lab=rs1}
C {devices/lab_pin.sym} -40 20 0 0 {name=l32 sig_type=std_logic lab=rs1}
N 20 50 20 70 {lab=r1m}
C {devices/lab_pin.sym} 20 70 1 0 {name=l33 sig_type=std_logic lab=r1m}
N 20 20 40 20 {lab=vss}
C {devices/lab_pin.sym} 40 20 0 1 {name=l34 sig_type=std_logic lab=vss}
C {symbols/pfet_03v3.sym} 200 20 0 0 {name=MT1p L=0.28u W=8u nf=2 m=1 model=pfet_03v3 spiceprefix=X ad=0.72p as=1.44p pd=8.36u ps=16.72u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 220 -10 220 -30 {lab=r1m}
C {devices/lab_pin.sym} 220 -30 3 0 {name=l35 sig_type=std_logic lab=r1m}
N 180 20 160 20 {lab=rsb1}
C {devices/lab_pin.sym} 160 20 0 0 {name=l36 sig_type=std_logic lab=rsb1}
N 220 50 220 70 {lab=t1}
C {devices/lab_pin.sym} 220 70 1 0 {name=l37 sig_type=std_logic lab=t1}
N 220 20 240 20 {lab=vdd}
C {devices/lab_pin.sym} 240 20 0 1 {name=l38 sig_type=std_logic lab=vdd}
C {symbols/ppolyf_u_1k.sym} 400 20 0 0 {name=R120 W=1u L=10u model=ppolyf_u_1k spiceprefix=X m=1}
N 400 50 400 70 {lab=t1}
C {devices/lab_pin.sym} 400 70 1 0 {name=l39 sig_type=std_logic lab=t1}
N 400 -10 400 -30 {lab=t2}
C {devices/lab_pin.sym} 400 -30 3 0 {name=l40 sig_type=std_logic lab=t2}
N 380 20 360 20 {lab=vdd}
C {devices/lab_pin.sym} 360 20 0 0 {name=l41 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 600 20 0 0 {name=XS2p L=0.28u W=1u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.18p as=0.18p pd=2.36u ps=2.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 620 -10 620 -30 {lab=vdd}
C {devices/lab_pin.sym} 620 -30 3 0 {name=l42 sig_type=std_logic lab=vdd}
N 580 20 560 20 {lab=rs2}
C {devices/lab_pin.sym} 560 20 0 0 {name=l43 sig_type=std_logic lab=rs2}
N 620 50 620 70 {lab=rsb2}
C {devices/lab_pin.sym} 620 70 1 0 {name=l44 sig_type=std_logic lab=rsb2}
N 620 20 640 20 {lab=vdd}
C {devices/lab_pin.sym} 640 20 0 1 {name=l45 sig_type=std_logic lab=vdd}
C {symbols/nfet_03v3.sym} 800 20 0 0 {name=XS2n L=0.28u W=0.5u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.09p as=0.09p pd=1.36u ps=1.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 820 -10 820 -30 {lab=rsb2}
C {devices/lab_pin.sym} 820 -30 3 0 {name=l46 sig_type=std_logic lab=rsb2}
N 780 20 760 20 {lab=rs2}
C {devices/lab_pin.sym} 760 20 0 0 {name=l47 sig_type=std_logic lab=rs2}
N 820 50 820 70 {lab=vss}
C {devices/lab_pin.sym} 820 70 1 0 {name=l48 sig_type=std_logic lab=vss}
N 820 20 840 20 {lab=vss}
C {devices/lab_pin.sym} 840 20 0 1 {name=l49 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 1000 20 0 0 {name=MT2n L=0.28u W=4u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1020 -10 1020 -30 {lab=t2}
C {devices/lab_pin.sym} 1020 -30 3 0 {name=l50 sig_type=std_logic lab=t2}
N 980 20 960 20 {lab=rs2}
C {devices/lab_pin.sym} 960 20 0 0 {name=l51 sig_type=std_logic lab=rs2}
N 1020 50 1020 70 {lab=r1m}
C {devices/lab_pin.sym} 1020 70 1 0 {name=l52 sig_type=std_logic lab=r1m}
N 1020 20 1040 20 {lab=vss}
C {devices/lab_pin.sym} 1040 20 0 1 {name=l53 sig_type=std_logic lab=vss}
C {symbols/pfet_03v3.sym} 1200 20 0 0 {name=MT2p L=0.28u W=8u nf=2 m=1 model=pfet_03v3 spiceprefix=X ad=0.72p as=1.44p pd=8.36u ps=16.72u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1220 -10 1220 -30 {lab=r1m}
C {devices/lab_pin.sym} 1220 -30 3 0 {name=l54 sig_type=std_logic lab=r1m}
N 1180 20 1160 20 {lab=rsb2}
C {devices/lab_pin.sym} 1160 20 0 0 {name=l55 sig_type=std_logic lab=rsb2}
N 1220 50 1220 70 {lab=t2}
C {devices/lab_pin.sym} 1220 70 1 0 {name=l56 sig_type=std_logic lab=t2}
N 1220 20 1240 20 {lab=vdd}
C {devices/lab_pin.sym} 1240 20 0 1 {name=l57 sig_type=std_logic lab=vdd}
C {symbols/ppolyf_u_1k.sym} 1400 20 0 0 {name=R130 W=1u L=10u model=ppolyf_u_1k spiceprefix=X m=1}
N 1400 50 1400 70 {lab=t2}
C {devices/lab_pin.sym} 1400 70 1 0 {name=l58 sig_type=std_logic lab=t2}
N 1400 -10 1400 -30 {lab=r13_1}
C {devices/lab_pin.sym} 1400 -30 3 0 {name=l59 sig_type=std_logic lab=r13_1}
N 1380 20 1360 20 {lab=vdd}
C {devices/lab_pin.sym} 1360 20 0 0 {name=l60 sig_type=std_logic lab=vdd}
C {symbols/ppolyf_u_1k.sym} 0 200 0 0 {name=R131 W=1u L=10u model=ppolyf_u_1k spiceprefix=X m=1}
N 0 230 0 250 {lab=r13_1}
C {devices/lab_pin.sym} 0 250 1 0 {name=l61 sig_type=std_logic lab=r13_1}
N 0 170 0 150 {lab=t3}
C {devices/lab_pin.sym} 0 150 3 0 {name=l62 sig_type=std_logic lab=t3}
N -20 200 -40 200 {lab=vdd}
C {devices/lab_pin.sym} -40 200 0 0 {name=l63 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 200 200 0 0 {name=XS3p L=0.28u W=1u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.18p as=0.18p pd=2.36u ps=2.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 220 170 220 150 {lab=vdd}
C {devices/lab_pin.sym} 220 150 3 0 {name=l64 sig_type=std_logic lab=vdd}
N 180 200 160 200 {lab=rs3}
C {devices/lab_pin.sym} 160 200 0 0 {name=l65 sig_type=std_logic lab=rs3}
N 220 230 220 250 {lab=rsb3}
C {devices/lab_pin.sym} 220 250 1 0 {name=l66 sig_type=std_logic lab=rsb3}
N 220 200 240 200 {lab=vdd}
C {devices/lab_pin.sym} 240 200 0 1 {name=l67 sig_type=std_logic lab=vdd}
C {symbols/nfet_03v3.sym} 400 200 0 0 {name=XS3n L=0.28u W=0.5u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.09p as=0.09p pd=1.36u ps=1.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 420 170 420 150 {lab=rsb3}
C {devices/lab_pin.sym} 420 150 3 0 {name=l68 sig_type=std_logic lab=rsb3}
N 380 200 360 200 {lab=rs3}
C {devices/lab_pin.sym} 360 200 0 0 {name=l69 sig_type=std_logic lab=rs3}
N 420 230 420 250 {lab=vss}
C {devices/lab_pin.sym} 420 250 1 0 {name=l70 sig_type=std_logic lab=vss}
N 420 200 440 200 {lab=vss}
C {devices/lab_pin.sym} 440 200 0 1 {name=l71 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 600 200 0 0 {name=MT3n L=0.28u W=4u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 620 170 620 150 {lab=t3}
C {devices/lab_pin.sym} 620 150 3 0 {name=l72 sig_type=std_logic lab=t3}
N 580 200 560 200 {lab=rs3}
C {devices/lab_pin.sym} 560 200 0 0 {name=l73 sig_type=std_logic lab=rs3}
N 620 230 620 250 {lab=r1m}
C {devices/lab_pin.sym} 620 250 1 0 {name=l74 sig_type=std_logic lab=r1m}
N 620 200 640 200 {lab=vss}
C {devices/lab_pin.sym} 640 200 0 1 {name=l75 sig_type=std_logic lab=vss}
C {symbols/pfet_03v3.sym} 800 200 0 0 {name=MT3p L=0.28u W=8u nf=2 m=1 model=pfet_03v3 spiceprefix=X ad=0.72p as=1.44p pd=8.36u ps=16.72u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 820 170 820 150 {lab=r1m}
C {devices/lab_pin.sym} 820 150 3 0 {name=l76 sig_type=std_logic lab=r1m}
N 780 200 760 200 {lab=rsb3}
C {devices/lab_pin.sym} 760 200 0 0 {name=l77 sig_type=std_logic lab=rsb3}
N 820 230 820 250 {lab=t3}
C {devices/lab_pin.sym} 820 250 1 0 {name=l78 sig_type=std_logic lab=t3}
N 820 200 840 200 {lab=vdd}
C {devices/lab_pin.sym} 840 200 0 1 {name=l79 sig_type=std_logic lab=vdd}
C {symbols/ppolyf_u_1k.sym} 1000 200 0 0 {name=R140 W=1u L=20u model=ppolyf_u_1k spiceprefix=X m=1}
N 1000 230 1000 250 {lab=t3}
C {devices/lab_pin.sym} 1000 250 1 0 {name=l80 sig_type=std_logic lab=t3}
N 1000 170 1000 150 {lab=r14_1}
C {devices/lab_pin.sym} 1000 150 3 0 {name=l81 sig_type=std_logic lab=r14_1}
N 980 200 960 200 {lab=vdd}
C {devices/lab_pin.sym} 960 200 0 0 {name=l82 sig_type=std_logic lab=vdd}
C {symbols/ppolyf_u_1k.sym} 1200 200 0 0 {name=R141 W=1u L=20u model=ppolyf_u_1k spiceprefix=X m=1}
N 1200 230 1200 250 {lab=r14_1}
C {devices/lab_pin.sym} 1200 250 1 0 {name=l83 sig_type=std_logic lab=r14_1}
N 1200 170 1200 150 {lab=t4}
C {devices/lab_pin.sym} 1200 150 3 0 {name=l84 sig_type=std_logic lab=t4}
N 1180 200 1160 200 {lab=vdd}
C {devices/lab_pin.sym} 1160 200 0 0 {name=l85 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 1400 200 0 0 {name=XS4p L=0.28u W=1u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.18p as=0.18p pd=2.36u ps=2.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1420 170 1420 150 {lab=vdd}
C {devices/lab_pin.sym} 1420 150 3 0 {name=l86 sig_type=std_logic lab=vdd}
N 1380 200 1360 200 {lab=rs4}
C {devices/lab_pin.sym} 1360 200 0 0 {name=l87 sig_type=std_logic lab=rs4}
N 1420 230 1420 250 {lab=rsb4}
C {devices/lab_pin.sym} 1420 250 1 0 {name=l88 sig_type=std_logic lab=rsb4}
N 1420 200 1440 200 {lab=vdd}
C {devices/lab_pin.sym} 1440 200 0 1 {name=l89 sig_type=std_logic lab=vdd}
C {symbols/nfet_03v3.sym} 0 380 0 0 {name=XS4n L=0.28u W=0.5u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.09p as=0.09p pd=1.36u ps=1.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 20 350 20 330 {lab=rsb4}
C {devices/lab_pin.sym} 20 330 3 0 {name=l90 sig_type=std_logic lab=rsb4}
N -20 380 -40 380 {lab=rs4}
C {devices/lab_pin.sym} -40 380 0 0 {name=l91 sig_type=std_logic lab=rs4}
N 20 410 20 430 {lab=vss}
C {devices/lab_pin.sym} 20 430 1 0 {name=l92 sig_type=std_logic lab=vss}
N 20 380 40 380 {lab=vss}
C {devices/lab_pin.sym} 40 380 0 1 {name=l93 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 200 380 0 0 {name=MT4n L=0.28u W=4u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 220 350 220 330 {lab=t4}
C {devices/lab_pin.sym} 220 330 3 0 {name=l94 sig_type=std_logic lab=t4}
N 180 380 160 380 {lab=rs4}
C {devices/lab_pin.sym} 160 380 0 0 {name=l95 sig_type=std_logic lab=rs4}
N 220 410 220 430 {lab=r1m}
C {devices/lab_pin.sym} 220 430 1 0 {name=l96 sig_type=std_logic lab=r1m}
N 220 380 240 380 {lab=vss}
C {devices/lab_pin.sym} 240 380 0 1 {name=l97 sig_type=std_logic lab=vss}
C {symbols/pfet_03v3.sym} 400 380 0 0 {name=MT4p L=0.28u W=8u nf=2 m=1 model=pfet_03v3 spiceprefix=X ad=0.72p as=1.44p pd=8.36u ps=16.72u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 420 350 420 330 {lab=r1m}
C {devices/lab_pin.sym} 420 330 3 0 {name=l98 sig_type=std_logic lab=r1m}
N 380 380 360 380 {lab=rsb4}
C {devices/lab_pin.sym} 360 380 0 0 {name=l99 sig_type=std_logic lab=rsb4}
N 420 410 420 430 {lab=t4}
C {devices/lab_pin.sym} 420 430 1 0 {name=l100 sig_type=std_logic lab=t4}
N 420 380 440 380 {lab=vdd}
C {devices/lab_pin.sym} 440 380 0 1 {name=l101 sig_type=std_logic lab=vdd}
C {symbols/ppolyf_u_1k.sym} 600 380 0 0 {name=R150 W=1u L=20u model=ppolyf_u_1k spiceprefix=X m=1}
N 600 410 600 430 {lab=t4}
C {devices/lab_pin.sym} 600 430 1 0 {name=l102 sig_type=std_logic lab=t4}
N 600 350 600 330 {lab=r15_1}
C {devices/lab_pin.sym} 600 330 3 0 {name=l103 sig_type=std_logic lab=r15_1}
N 580 380 560 380 {lab=vdd}
C {devices/lab_pin.sym} 560 380 0 0 {name=l104 sig_type=std_logic lab=vdd}
C {symbols/ppolyf_u_1k.sym} 800 380 0 0 {name=R151 W=1u L=20u model=ppolyf_u_1k spiceprefix=X m=1}
N 800 410 800 430 {lab=r15_1}
C {devices/lab_pin.sym} 800 430 1 0 {name=l105 sig_type=std_logic lab=r15_1}
N 800 350 800 330 {lab=r15_2}
C {devices/lab_pin.sym} 800 330 3 0 {name=l106 sig_type=std_logic lab=r15_2}
N 780 380 760 380 {lab=vdd}
C {devices/lab_pin.sym} 760 380 0 0 {name=l107 sig_type=std_logic lab=vdd}
C {symbols/ppolyf_u_1k.sym} 1000 380 0 0 {name=R152 W=1u L=20u model=ppolyf_u_1k spiceprefix=X m=1}
N 1000 410 1000 430 {lab=r15_2}
C {devices/lab_pin.sym} 1000 430 1 0 {name=l108 sig_type=std_logic lab=r15_2}
N 1000 350 1000 330 {lab=r15_3}
C {devices/lab_pin.sym} 1000 330 3 0 {name=l109 sig_type=std_logic lab=r15_3}
N 980 380 960 380 {lab=vdd}
C {devices/lab_pin.sym} 960 380 0 0 {name=l110 sig_type=std_logic lab=vdd}
C {symbols/ppolyf_u_1k.sym} 1200 380 0 0 {name=R153 W=1u L=20u model=ppolyf_u_1k spiceprefix=X m=1}
N 1200 410 1200 430 {lab=r15_3}
C {devices/lab_pin.sym} 1200 430 1 0 {name=l111 sig_type=std_logic lab=r15_3}
N 1200 350 1200 330 {lab=t5}
C {devices/lab_pin.sym} 1200 330 3 0 {name=l112 sig_type=std_logic lab=t5}
N 1180 380 1160 380 {lab=vdd}
C {devices/lab_pin.sym} 1160 380 0 0 {name=l113 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 1400 380 0 0 {name=XS5p L=0.28u W=1u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.18p as=0.18p pd=2.36u ps=2.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1420 350 1420 330 {lab=vdd}
C {devices/lab_pin.sym} 1420 330 3 0 {name=l114 sig_type=std_logic lab=vdd}
N 1380 380 1360 380 {lab=rs5}
C {devices/lab_pin.sym} 1360 380 0 0 {name=l115 sig_type=std_logic lab=rs5}
N 1420 410 1420 430 {lab=rsb5}
C {devices/lab_pin.sym} 1420 430 1 0 {name=l116 sig_type=std_logic lab=rsb5}
N 1420 380 1440 380 {lab=vdd}
C {devices/lab_pin.sym} 1440 380 0 1 {name=l117 sig_type=std_logic lab=vdd}
C {symbols/nfet_03v3.sym} 0 560 0 0 {name=XS5n L=0.28u W=0.5u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.09p as=0.09p pd=1.36u ps=1.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 20 530 20 510 {lab=rsb5}
C {devices/lab_pin.sym} 20 510 3 0 {name=l118 sig_type=std_logic lab=rsb5}
N -20 560 -40 560 {lab=rs5}
C {devices/lab_pin.sym} -40 560 0 0 {name=l119 sig_type=std_logic lab=rs5}
N 20 590 20 610 {lab=vss}
C {devices/lab_pin.sym} 20 610 1 0 {name=l120 sig_type=std_logic lab=vss}
N 20 560 40 560 {lab=vss}
C {devices/lab_pin.sym} 40 560 0 1 {name=l121 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 200 560 0 0 {name=MT5n L=0.28u W=4u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 220 530 220 510 {lab=t5}
C {devices/lab_pin.sym} 220 510 3 0 {name=l122 sig_type=std_logic lab=t5}
N 180 560 160 560 {lab=rs5}
C {devices/lab_pin.sym} 160 560 0 0 {name=l123 sig_type=std_logic lab=rs5}
N 220 590 220 610 {lab=r1m}
C {devices/lab_pin.sym} 220 610 1 0 {name=l124 sig_type=std_logic lab=r1m}
N 220 560 240 560 {lab=vss}
C {devices/lab_pin.sym} 240 560 0 1 {name=l125 sig_type=std_logic lab=vss}
C {symbols/pfet_03v3.sym} 400 560 0 0 {name=MT5p L=0.28u W=8u nf=2 m=1 model=pfet_03v3 spiceprefix=X ad=0.72p as=1.44p pd=8.36u ps=16.72u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 420 530 420 510 {lab=r1m}
C {devices/lab_pin.sym} 420 510 3 0 {name=l126 sig_type=std_logic lab=r1m}
N 380 560 360 560 {lab=rsb5}
C {devices/lab_pin.sym} 360 560 0 0 {name=l127 sig_type=std_logic lab=rsb5}
N 420 590 420 610 {lab=t5}
C {devices/lab_pin.sym} 420 610 1 0 {name=l128 sig_type=std_logic lab=t5}
N 420 560 440 560 {lab=vdd}
C {devices/lab_pin.sym} 440 560 0 1 {name=l129 sig_type=std_logic lab=vdd}
C {symbols/ppolyf_u_1k.sym} 600 560 0 0 {name=R30 W=1u L=10u model=ppolyf_u_1k spiceprefix=X m=1}
N 600 590 600 610 {lab=vcp}
C {devices/lab_pin.sym} 600 610 1 0 {name=l130 sig_type=std_logic lab=vcp}
N 600 530 600 510 {lab=r3_1}
C {devices/lab_pin.sym} 600 510 3 0 {name=l131 sig_type=std_logic lab=r3_1}
N 580 560 560 560 {lab=vdd}
C {devices/lab_pin.sym} 560 560 0 0 {name=l132 sig_type=std_logic lab=vdd}
C {symbols/ppolyf_u_1k.sym} 800 560 0 0 {name=R31 W=1u L=10u model=ppolyf_u_1k spiceprefix=X m=1}
N 800 590 800 610 {lab=r3_1}
C {devices/lab_pin.sym} 800 610 1 0 {name=l133 sig_type=std_logic lab=r3_1}
N 800 530 800 510 {lab=vcv}
C {devices/lab_pin.sym} 800 510 3 0 {name=l134 sig_type=std_logic lab=vcv}
N 780 560 760 560 {lab=vdd}
C {devices/lab_pin.sym} 760 560 0 0 {name=l135 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 1000 560 0 0 {name=XR3p L=0.28u W=1u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.18p as=0.18p pd=2.36u ps=2.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1020 530 1020 510 {lab=vdd}
C {devices/lab_pin.sym} 1020 510 3 0 {name=l136 sig_type=std_logic lab=vdd}
N 980 560 960 560 {lab=r3byp}
C {devices/lab_pin.sym} 960 560 0 0 {name=l137 sig_type=std_logic lab=r3byp}
N 1020 590 1020 610 {lab=r3bb}
C {devices/lab_pin.sym} 1020 610 1 0 {name=l138 sig_type=std_logic lab=r3bb}
N 1020 560 1040 560 {lab=vdd}
C {devices/lab_pin.sym} 1040 560 0 1 {name=l139 sig_type=std_logic lab=vdd}
C {symbols/nfet_03v3.sym} 1200 560 0 0 {name=XR3n L=0.28u W=0.5u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.09p as=0.09p pd=1.36u ps=1.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1220 530 1220 510 {lab=r3bb}
C {devices/lab_pin.sym} 1220 510 3 0 {name=l140 sig_type=std_logic lab=r3bb}
N 1180 560 1160 560 {lab=r3byp}
C {devices/lab_pin.sym} 1160 560 0 0 {name=l141 sig_type=std_logic lab=r3byp}
N 1220 590 1220 610 {lab=vss}
C {devices/lab_pin.sym} 1220 610 1 0 {name=l142 sig_type=std_logic lab=vss}
N 1220 560 1240 560 {lab=vss}
C {devices/lab_pin.sym} 1240 560 0 1 {name=l143 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 1400 560 0 0 {name=MR3n L=0.28u W=4u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1420 530 1420 510 {lab=vcp}
C {devices/lab_pin.sym} 1420 510 3 0 {name=l144 sig_type=std_logic lab=vcp}
N 1380 560 1360 560 {lab=r3byp}
C {devices/lab_pin.sym} 1360 560 0 0 {name=l145 sig_type=std_logic lab=r3byp}
N 1420 590 1420 610 {lab=vcv}
C {devices/lab_pin.sym} 1420 610 1 0 {name=l146 sig_type=std_logic lab=vcv}
N 1420 560 1440 560 {lab=vss}
C {devices/lab_pin.sym} 1440 560 0 1 {name=l147 sig_type=std_logic lab=vss}
C {symbols/pfet_03v3.sym} 0 740 0 0 {name=MR3p L=0.28u W=8u nf=2 m=1 model=pfet_03v3 spiceprefix=X ad=0.72p as=1.44p pd=8.36u ps=16.72u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 20 710 20 690 {lab=vcv}
C {devices/lab_pin.sym} 20 690 3 0 {name=l148 sig_type=std_logic lab=vcv}
N -20 740 -40 740 {lab=r3bb}
C {devices/lab_pin.sym} -40 740 0 0 {name=l149 sig_type=std_logic lab=r3bb}
N 20 770 20 790 {lab=vcp}
C {devices/lab_pin.sym} 20 790 1 0 {name=l150 sig_type=std_logic lab=vcp}
N 20 740 40 740 {lab=vdd}
C {devices/lab_pin.sym} 40 740 0 1 {name=l151 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 200 740 0 0 {name=XDPp L=0.28u W=1u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.18p as=0.18p pd=2.36u ps=2.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 220 710 220 690 {lab=vdd}
C {devices/lab_pin.sym} 220 690 3 0 {name=l152 sig_type=std_logic lab=vdd}
N 180 740 160 740 {lab=dual}
C {devices/lab_pin.sym} 160 740 0 0 {name=l153 sig_type=std_logic lab=dual}
N 220 770 220 790 {lab=dualb}
C {devices/lab_pin.sym} 220 790 1 0 {name=l154 sig_type=std_logic lab=dualb}
N 220 740 240 740 {lab=vdd}
C {devices/lab_pin.sym} 240 740 0 1 {name=l155 sig_type=std_logic lab=vdd}
C {symbols/nfet_03v3.sym} 400 740 0 0 {name=XDPn L=0.28u W=0.5u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.09p as=0.09p pd=1.36u ps=1.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 420 710 420 690 {lab=dualb}
C {devices/lab_pin.sym} 420 690 3 0 {name=l156 sig_type=std_logic lab=dualb}
N 380 740 360 740 {lab=dual}
C {devices/lab_pin.sym} 360 740 0 0 {name=l157 sig_type=std_logic lab=dual}
N 420 770 420 790 {lab=vss}
C {devices/lab_pin.sym} 420 790 1 0 {name=l158 sig_type=std_logic lab=vss}
N 420 740 440 740 {lab=vss}
C {devices/lab_pin.sym} 440 740 0 1 {name=l159 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 600 740 0 0 {name=MDAn L=0.28u W=4u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 620 710 620 690 {lab=vcc}
C {devices/lab_pin.sym} 620 690 3 0 {name=l160 sig_type=std_logic lab=vcc}
N 580 740 560 740 {lab=dual}
C {devices/lab_pin.sym} 560 740 0 0 {name=l161 sig_type=std_logic lab=dual}
N 620 770 620 790 {lab=r1m}
C {devices/lab_pin.sym} 620 790 1 0 {name=l162 sig_type=std_logic lab=r1m}
N 620 740 640 740 {lab=vss}
C {devices/lab_pin.sym} 640 740 0 1 {name=l163 sig_type=std_logic lab=vss}
C {symbols/pfet_03v3.sym} 800 740 0 0 {name=MDAp L=0.28u W=8u nf=2 m=1 model=pfet_03v3 spiceprefix=X ad=0.72p as=1.44p pd=8.36u ps=16.72u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 820 710 820 690 {lab=r1m}
C {devices/lab_pin.sym} 820 690 3 0 {name=l164 sig_type=std_logic lab=r1m}
N 780 740 760 740 {lab=dualb}
C {devices/lab_pin.sym} 760 740 0 0 {name=l165 sig_type=std_logic lab=dualb}
N 820 770 820 790 {lab=vcc}
C {devices/lab_pin.sym} 820 790 1 0 {name=l166 sig_type=std_logic lab=vcc}
N 820 740 840 740 {lab=vdd}
C {devices/lab_pin.sym} 840 740 0 1 {name=l167 sig_type=std_logic lab=vdd}
C {symbols/nfet_03v3.sym} 1000 740 0 0 {name=MDBn L=0.28u W=4u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1020 710 1020 690 {lab=vcc}
C {devices/lab_pin.sym} 1020 690 3 0 {name=l168 sig_type=std_logic lab=vcc}
N 980 740 960 740 {lab=dualb}
C {devices/lab_pin.sym} 960 740 0 0 {name=l169 sig_type=std_logic lab=dualb}
N 1020 770 1020 790 {lab=vcv}
C {devices/lab_pin.sym} 1020 790 1 0 {name=l170 sig_type=std_logic lab=vcv}
N 1020 740 1040 740 {lab=vss}
C {devices/lab_pin.sym} 1040 740 0 1 {name=l171 sig_type=std_logic lab=vss}
C {symbols/pfet_03v3.sym} 1200 740 0 0 {name=MDBp L=0.28u W=8u nf=2 m=1 model=pfet_03v3 spiceprefix=X ad=0.72p as=1.44p pd=8.36u ps=16.72u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1220 710 1220 690 {lab=vcv}
C {devices/lab_pin.sym} 1220 690 3 0 {name=l172 sig_type=std_logic lab=vcv}
N 1180 740 1160 740 {lab=dual}
C {devices/lab_pin.sym} 1160 740 0 0 {name=l173 sig_type=std_logic lab=dual}
N 1220 770 1220 790 {lab=vcc}
C {devices/lab_pin.sym} 1220 790 1 0 {name=l174 sig_type=std_logic lab=vcc}
N 1220 740 1240 740 {lab=vdd}
C {devices/lab_pin.sym} 1240 740 0 1 {name=l175 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 1400 740 0 0 {name=MC1 L=10u W=11.7u nf=1 m=48 model=pfet_03v3 spiceprefix=X ad=2.106p as=2.106p pd=23.76u ps=23.76u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1420 710 1420 690 {lab=vdd}
C {devices/lab_pin.sym} 1420 690 3 0 {name=l176 sig_type=std_logic lab=vdd}
N 1380 740 1360 740 {lab=r1m}
C {devices/lab_pin.sym} 1360 740 0 0 {name=l177 sig_type=std_logic lab=r1m}
N 1420 770 1420 790 {lab=vdd}
C {devices/lab_pin.sym} 1420 790 1 0 {name=l178 sig_type=std_logic lab=vdd}
N 1420 740 1440 740 {lab=vdd}
C {devices/lab_pin.sym} 1440 740 0 1 {name=l179 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 0 920 0 0 {name=MC2 L=10u W=11.7u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=2.106p as=2.106p pd=23.76u ps=23.76u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 20 890 20 870 {lab=vdd}
C {devices/lab_pin.sym} 20 870 3 0 {name=l180 sig_type=std_logic lab=vdd}
N -20 920 -40 920 {lab=vcp}
C {devices/lab_pin.sym} -40 920 0 0 {name=l181 sig_type=std_logic lab=vcp}
N 20 950 20 970 {lab=vdd}
C {devices/lab_pin.sym} 20 970 1 0 {name=l182 sig_type=std_logic lab=vdd}
N 20 920 40 920 {lab=vdd}
C {devices/lab_pin.sym} 40 920 0 1 {name=l183 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 200 920 0 0 {name=MC3 L=4u W=11.7u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=2.106p as=2.106p pd=23.76u ps=23.76u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 220 890 220 870 {lab=vdd}
C {devices/lab_pin.sym} 220 870 3 0 {name=l184 sig_type=std_logic lab=vdd}
N 180 920 160 920 {lab=vcv}
C {devices/lab_pin.sym} 160 920 0 0 {name=l185 sig_type=std_logic lab=vcv}
N 220 950 220 970 {lab=vdd}
C {devices/lab_pin.sym} 220 970 1 0 {name=l186 sig_type=std_logic lab=vdd}
N 220 920 240 920 {lab=vdd}
C {devices/lab_pin.sym} 240 920 0 1 {name=l187 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 400 920 0 0 {name=MRSTA L=0.28u W=2u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.36p as=0.36p pd=4.36u ps=4.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 420 890 420 870 {lab=vdd}
C {devices/lab_pin.sym} 420 870 3 0 {name=l188 sig_type=std_logic lab=vdd}
N 380 920 360 920 {lab=en}
C {devices/lab_pin.sym} 360 920 0 0 {name=l189 sig_type=std_logic lab=en}
N 420 950 420 970 {lab=vcp}
C {devices/lab_pin.sym} 420 970 1 0 {name=l190 sig_type=std_logic lab=vcp}
N 420 920 440 920 {lab=vdd}
C {devices/lab_pin.sym} 440 920 0 1 {name=l191 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 600 920 0 0 {name=MRSTB L=0.28u W=2u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.36p as=0.36p pd=4.36u ps=4.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 620 890 620 870 {lab=vdd}
C {devices/lab_pin.sym} 620 870 3 0 {name=l192 sig_type=std_logic lab=vdd}
N 580 920 560 920 {lab=en}
C {devices/lab_pin.sym} 560 920 0 0 {name=l193 sig_type=std_logic lab=en}
N 620 950 620 970 {lab=vcv}
C {devices/lab_pin.sym} 620 970 1 0 {name=l194 sig_type=std_logic lab=vcv}
N 620 920 640 920 {lab=vdd}
C {devices/lab_pin.sym} 640 920 0 1 {name=l195 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 800 920 0 0 {name=MRSTC L=0.28u W=2u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.36p as=0.36p pd=4.36u ps=4.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 820 890 820 870 {lab=vdd}
C {devices/lab_pin.sym} 820 870 3 0 {name=l196 sig_type=std_logic lab=vdd}
N 780 920 760 920 {lab=en}
C {devices/lab_pin.sym} 760 920 0 0 {name=l197 sig_type=std_logic lab=en}
N 820 950 820 970 {lab=r1m}
C {devices/lab_pin.sym} 820 970 1 0 {name=l198 sig_type=std_logic lab=r1m}
N 820 920 840 920 {lab=vdd}
C {devices/lab_pin.sym} 840 920 0 1 {name=l199 sig_type=std_logic lab=vdd}
C {symbols/nfet_03v3.sym} 1000 920 0 0 {name=MCL L=1u W=4u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1020 890 1020 870 {lab=vdd}
C {devices/lab_pin.sym} 1020 870 3 0 {name=l200 sig_type=std_logic lab=vdd}
N 980 920 960 920 {lab=vclg}
C {devices/lab_pin.sym} 960 920 0 0 {name=l201 sig_type=std_logic lab=vclg}
N 1020 950 1020 970 {lab=vcv}
C {devices/lab_pin.sym} 1020 970 1 0 {name=l202 sig_type=std_logic lab=vcv}
N 1020 920 1040 920 {lab=vss}
C {devices/lab_pin.sym} 1040 920 0 1 {name=l203 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 1200 920 0 0 {name=MCL2 L=1u W=8u nf=2 m=1 model=nfet_03v3 spiceprefix=X ad=0.72p as=1.44p pd=8.36u ps=16.72u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1220 890 1220 870 {lab=vdd}
C {devices/lab_pin.sym} 1220 870 3 0 {name=l204 sig_type=std_logic lab=vdd}
N 1180 920 1160 920 {lab=vclg}
C {devices/lab_pin.sym} 1160 920 0 0 {name=l205 sig_type=std_logic lab=vclg}
N 1220 950 1220 970 {lab=r1m}
C {devices/lab_pin.sym} 1220 970 1 0 {name=l206 sig_type=std_logic lab=r1m}
N 1220 920 1240 920 {lab=vss}
C {devices/lab_pin.sym} 1240 920 0 1 {name=l207 sig_type=std_logic lab=vss}
