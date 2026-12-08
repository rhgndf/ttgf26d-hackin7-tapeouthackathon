v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {cp_bias -- generated from analog/scripts/pll_design.py} -100 -260 0 0 0.6 0.6 {}
C {devices/iopin.sym} -300 -160 0 0 {name=p0 lab=vdd}
C {devices/iopin.sym} -300 -130 0 0 {name=p1 lab=vss}
C {devices/ipin.sym} -300 -100 0 0 {name=p2 lab=en}
C {devices/ipin.sym} -300 -70 0 0 {name=p3 lab=enb}
C {devices/ipin.sym} -300 -40 0 0 {name=p4 lab=icp0}
C {devices/ipin.sym} -300 -10 0 0 {name=p5 lab=icp1}
C {devices/ipin.sym} -300 20 0 0 {name=p6 lab=icp2}
C {devices/ipin.sym} -300 50 0 0 {name=p7 lab=clamp_dis}
C {devices/ipin.sym} -300 80 0 0 {name=p8 lab=vbncp}
C {devices/ipin.sym} -300 110 0 0 {name=p9 lab=vbpcp}
C {devices/ipin.sym} -300 140 0 0 {name=p10 lab=vclg}
C {symbols/pfet_03v3.sym} 0 -160 0 0 {name=MSWR L=0.28u W=2u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.36p as=0.36p pd=4.36u ps=4.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 20 -190 20 -210 {lab=vdd}
C {devices/lab_pin.sym} 20 -210 3 0 {name=l1 sig_type=std_logic lab=vdd}
N -20 -160 -40 -160 {lab=enb}
C {devices/lab_pin.sym} -40 -160 0 0 {name=l2 sig_type=std_logic lab=enb}
N 20 -130 20 -110 {lab=rtop}
C {devices/lab_pin.sym} 20 -110 1 0 {name=l3 sig_type=std_logic lab=rtop}
N 20 -160 40 -160 {lab=vdd}
C {devices/lab_pin.sym} 40 -160 0 1 {name=l4 sig_type=std_logic lab=vdd}
C {symbols/ppolyf_u_1k.sym} 200 -160 0 0 {name=RB0 W=1u L=12u model=ppolyf_u_1k spiceprefix=X m=1}
N 200 -130 200 -110 {lab=rtop}
C {devices/lab_pin.sym} 200 -110 1 0 {name=l5 sig_type=std_logic lab=rtop}
N 200 -190 200 -210 {lab=rb1}
C {devices/lab_pin.sym} 200 -210 3 0 {name=l6 sig_type=std_logic lab=rb1}
N 180 -160 160 -160 {lab=vdd}
C {devices/lab_pin.sym} 160 -160 0 0 {name=l7 sig_type=std_logic lab=vdd}
C {symbols/ppolyf_u_1k.sym} 400 -160 0 0 {name=RB1 W=1u L=12u model=ppolyf_u_1k spiceprefix=X m=1}
N 400 -130 400 -110 {lab=rb1}
C {devices/lab_pin.sym} 400 -110 1 0 {name=l8 sig_type=std_logic lab=rb1}
N 400 -190 400 -210 {lab=rb2}
C {devices/lab_pin.sym} 400 -210 3 0 {name=l9 sig_type=std_logic lab=rb2}
N 380 -160 360 -160 {lab=vdd}
C {devices/lab_pin.sym} 360 -160 0 0 {name=l10 sig_type=std_logic lab=vdd}
C {symbols/ppolyf_u_1k.sym} 600 -160 0 0 {name=RB2 W=1u L=12u model=ppolyf_u_1k spiceprefix=X m=1}
N 600 -130 600 -110 {lab=rb2}
C {devices/lab_pin.sym} 600 -110 1 0 {name=l11 sig_type=std_logic lab=rb2}
N 600 -190 600 -210 {lab=rb3}
C {devices/lab_pin.sym} 600 -210 3 0 {name=l12 sig_type=std_logic lab=rb3}
N 580 -160 560 -160 {lab=vdd}
C {devices/lab_pin.sym} 560 -160 0 0 {name=l13 sig_type=std_logic lab=vdd}
C {symbols/ppolyf_u_1k.sym} 800 -160 0 0 {name=RB3 W=1u L=12u model=ppolyf_u_1k spiceprefix=X m=1}
N 800 -130 800 -110 {lab=rb3}
C {devices/lab_pin.sym} 800 -110 1 0 {name=l14 sig_type=std_logic lab=rb3}
N 800 -190 800 -210 {lab=rb4}
C {devices/lab_pin.sym} 800 -210 3 0 {name=l15 sig_type=std_logic lab=rb4}
N 780 -160 760 -160 {lab=vdd}
C {devices/lab_pin.sym} 760 -160 0 0 {name=l16 sig_type=std_logic lab=vdd}
C {symbols/ppolyf_u_1k.sym} 1000 -160 0 0 {name=RB4 W=1u L=12u model=ppolyf_u_1k spiceprefix=X m=1}
N 1000 -130 1000 -110 {lab=rb4}
C {devices/lab_pin.sym} 1000 -110 1 0 {name=l17 sig_type=std_logic lab=rb4}
N 1000 -190 1000 -210 {lab=rb5}
C {devices/lab_pin.sym} 1000 -210 3 0 {name=l18 sig_type=std_logic lab=rb5}
N 980 -160 960 -160 {lab=vdd}
C {devices/lab_pin.sym} 960 -160 0 0 {name=l19 sig_type=std_logic lab=vdd}
C {symbols/ppolyf_u_1k.sym} 1200 -160 0 0 {name=RB5 W=1u L=12u model=ppolyf_u_1k spiceprefix=X m=1}
N 1200 -130 1200 -110 {lab=rb5}
C {devices/lab_pin.sym} 1200 -110 1 0 {name=l20 sig_type=std_logic lab=rb5}
N 1200 -190 1200 -210 {lab=rb6}
C {devices/lab_pin.sym} 1200 -210 3 0 {name=l21 sig_type=std_logic lab=rb6}
N 1180 -160 1160 -160 {lab=vdd}
C {devices/lab_pin.sym} 1160 -160 0 0 {name=l22 sig_type=std_logic lab=vdd}
C {symbols/ppolyf_u_1k.sym} 1400 -160 0 0 {name=RB6 W=1u L=12u model=ppolyf_u_1k spiceprefix=X m=1}
N 1400 -130 1400 -110 {lab=rb6}
C {devices/lab_pin.sym} 1400 -110 1 0 {name=l23 sig_type=std_logic lab=rb6}
N 1400 -190 1400 -210 {lab=rb7}
C {devices/lab_pin.sym} 1400 -210 3 0 {name=l24 sig_type=std_logic lab=rb7}
N 1380 -160 1360 -160 {lab=vdd}
C {devices/lab_pin.sym} 1360 -160 0 0 {name=l25 sig_type=std_logic lab=vdd}
C {symbols/ppolyf_u_1k.sym} 0 20 0 0 {name=RB7 W=1u L=12u model=ppolyf_u_1k spiceprefix=X m=1}
N 0 50 0 70 {lab=rb7}
C {devices/lab_pin.sym} 0 70 1 0 {name=l26 sig_type=std_logic lab=rb7}
N 0 -10 0 -30 {lab=nr}
C {devices/lab_pin.sym} 0 -30 3 0 {name=l27 sig_type=std_logic lab=nr}
N -20 20 -40 20 {lab=vdd}
C {devices/lab_pin.sym} -40 20 0 0 {name=l28 sig_type=std_logic lab=vdd}
C {symbols/nfet_03v3.sym} 200 20 0 0 {name=MNR L=2u W=4u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 220 -10 220 -30 {lab=nr}
C {devices/lab_pin.sym} 220 -30 3 0 {name=l29 sig_type=std_logic lab=nr}
N 180 20 160 20 {lab=nr}
C {devices/lab_pin.sym} 160 20 0 0 {name=l30 sig_type=std_logic lab=nr}
N 220 50 220 70 {lab=vss}
C {devices/lab_pin.sym} 220 70 1 0 {name=l31 sig_type=std_logic lab=vss}
N 220 20 240 20 {lab=vss}
C {devices/lab_pin.sym} 240 20 0 1 {name=l32 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 400 20 0 0 {name=MNM L=2u W=0.5u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.09p as=0.09p pd=1.36u ps=1.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 420 -10 420 -30 {lab=pb0}
C {devices/lab_pin.sym} 420 -30 3 0 {name=l33 sig_type=std_logic lab=pb0}
N 380 20 360 20 {lab=nr}
C {devices/lab_pin.sym} 360 20 0 0 {name=l34 sig_type=std_logic lab=nr}
N 420 50 420 70 {lab=vss}
C {devices/lab_pin.sym} 420 70 1 0 {name=l35 sig_type=std_logic lab=vss}
N 420 20 440 20 {lab=vss}
C {devices/lab_pin.sym} 440 20 0 1 {name=l36 sig_type=std_logic lab=vss}
C {symbols/pfet_03v3.sym} 600 20 0 0 {name=MP0 L=2u W=2u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.36p as=0.36p pd=4.36u ps=4.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 620 -10 620 -30 {lab=vdd}
C {devices/lab_pin.sym} 620 -30 3 0 {name=l37 sig_type=std_logic lab=vdd}
N 580 20 560 20 {lab=pb0}
C {devices/lab_pin.sym} 560 20 0 0 {name=l38 sig_type=std_logic lab=pb0}
N 620 50 620 70 {lab=pb0}
C {devices/lab_pin.sym} 620 70 1 0 {name=l39 sig_type=std_logic lab=pb0}
N 620 20 640 20 {lab=vdd}
C {devices/lab_pin.sym} 640 20 0 1 {name=l40 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 800 20 0 0 {name=MPU0 L=2u W=2u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.36p as=0.36p pd=4.36u ps=4.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 820 -10 820 -30 {lab=vdd}
C {devices/lab_pin.sym} 820 -30 3 0 {name=l41 sig_type=std_logic lab=vdd}
N 780 20 760 20 {lab=pb0}
C {devices/lab_pin.sym} 760 20 0 0 {name=l42 sig_type=std_logic lab=pb0}
N 820 50 820 70 {lab=vbncp}
C {devices/lab_pin.sym} 820 70 1 0 {name=l43 sig_type=std_logic lab=vbncp}
N 820 20 840 20 {lab=vdd}
C {devices/lab_pin.sym} 840 20 0 1 {name=l44 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 1000 20 0 0 {name=MPU1 L=2u W=2u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.36p as=0.36p pd=4.36u ps=4.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1020 -10 1020 -30 {lab=vdd}
C {devices/lab_pin.sym} 1020 -30 3 0 {name=l45 sig_type=std_logic lab=vdd}
N 980 20 960 20 {lab=pb0}
C {devices/lab_pin.sym} 960 20 0 0 {name=l46 sig_type=std_logic lab=pb0}
N 1020 50 1020 70 {lab=i1}
C {devices/lab_pin.sym} 1020 70 1 0 {name=l47 sig_type=std_logic lab=i1}
N 1020 20 1040 20 {lab=vdd}
C {devices/lab_pin.sym} 1040 20 0 1 {name=l48 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 1200 20 0 0 {name=MPS1 L=0.28u W=1u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.18p as=0.18p pd=2.36u ps=2.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1220 -10 1220 -30 {lab=i1}
C {devices/lab_pin.sym} 1220 -30 3 0 {name=l49 sig_type=std_logic lab=i1}
N 1180 20 1160 20 {lab=icpb0}
C {devices/lab_pin.sym} 1160 20 0 0 {name=l50 sig_type=std_logic lab=icpb0}
N 1220 50 1220 70 {lab=vbncp}
C {devices/lab_pin.sym} 1220 70 1 0 {name=l51 sig_type=std_logic lab=vbncp}
N 1220 20 1240 20 {lab=vdd}
C {devices/lab_pin.sym} 1240 20 0 1 {name=l52 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 1400 20 0 0 {name=MPU2 L=2u W=4u nf=2 m=1 model=pfet_03v3 spiceprefix=X ad=0.36p as=0.72p pd=4.36u ps=8.72u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1420 -10 1420 -30 {lab=vdd}
C {devices/lab_pin.sym} 1420 -30 3 0 {name=l53 sig_type=std_logic lab=vdd}
N 1380 20 1360 20 {lab=pb0}
C {devices/lab_pin.sym} 1360 20 0 0 {name=l54 sig_type=std_logic lab=pb0}
N 1420 50 1420 70 {lab=i2}
C {devices/lab_pin.sym} 1420 70 1 0 {name=l55 sig_type=std_logic lab=i2}
N 1420 20 1440 20 {lab=vdd}
C {devices/lab_pin.sym} 1440 20 0 1 {name=l56 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 0 200 0 0 {name=MPS2 L=0.28u W=1u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.18p as=0.18p pd=2.36u ps=2.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 20 170 20 150 {lab=i2}
C {devices/lab_pin.sym} 20 150 3 0 {name=l57 sig_type=std_logic lab=i2}
N -20 200 -40 200 {lab=icpb1}
C {devices/lab_pin.sym} -40 200 0 0 {name=l58 sig_type=std_logic lab=icpb1}
N 20 230 20 250 {lab=vbncp}
C {devices/lab_pin.sym} 20 250 1 0 {name=l59 sig_type=std_logic lab=vbncp}
N 20 200 40 200 {lab=vdd}
C {devices/lab_pin.sym} 40 200 0 1 {name=l60 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 200 200 0 0 {name=MPU4 L=2u W=8u nf=4 m=1 model=pfet_03v3 spiceprefix=X ad=0.72p as=1.08p pd=8.72u ps=13.08u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 220 170 220 150 {lab=vdd}
C {devices/lab_pin.sym} 220 150 3 0 {name=l61 sig_type=std_logic lab=vdd}
N 180 200 160 200 {lab=pb0}
C {devices/lab_pin.sym} 160 200 0 0 {name=l62 sig_type=std_logic lab=pb0}
N 220 230 220 250 {lab=i4}
C {devices/lab_pin.sym} 220 250 1 0 {name=l63 sig_type=std_logic lab=i4}
N 220 200 240 200 {lab=vdd}
C {devices/lab_pin.sym} 240 200 0 1 {name=l64 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 400 200 0 0 {name=MPS4 L=0.28u W=1u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.18p as=0.18p pd=2.36u ps=2.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 420 170 420 150 {lab=i4}
C {devices/lab_pin.sym} 420 150 3 0 {name=l65 sig_type=std_logic lab=i4}
N 380 200 360 200 {lab=icpb2}
C {devices/lab_pin.sym} 360 200 0 0 {name=l66 sig_type=std_logic lab=icpb2}
N 420 230 420 250 {lab=vbncp}
C {devices/lab_pin.sym} 420 250 1 0 {name=l67 sig_type=std_logic lab=vbncp}
N 420 200 440 200 {lab=vdd}
C {devices/lab_pin.sym} 440 200 0 1 {name=l68 sig_type=std_logic lab=vdd}
C {symbols/nfet_03v3.sym} 600 200 0 0 {name=MNCP L=2u W=4u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 620 170 620 150 {lab=vbncp}
C {devices/lab_pin.sym} 620 150 3 0 {name=l69 sig_type=std_logic lab=vbncp}
N 580 200 560 200 {lab=vbncp}
C {devices/lab_pin.sym} 560 200 0 0 {name=l70 sig_type=std_logic lab=vbncp}
N 620 230 620 250 {lab=vss}
C {devices/lab_pin.sym} 620 250 1 0 {name=l71 sig_type=std_logic lab=vss}
N 620 200 640 200 {lab=vss}
C {devices/lab_pin.sym} 640 200 0 1 {name=l72 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 800 200 0 0 {name=MNP L=2u W=4u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 820 170 820 150 {lab=vbpcp}
C {devices/lab_pin.sym} 820 150 3 0 {name=l73 sig_type=std_logic lab=vbpcp}
N 780 200 760 200 {lab=vbncp}
C {devices/lab_pin.sym} 760 200 0 0 {name=l74 sig_type=std_logic lab=vbncp}
N 820 230 820 250 {lab=vss}
C {devices/lab_pin.sym} 820 250 1 0 {name=l75 sig_type=std_logic lab=vss}
N 820 200 840 200 {lab=vss}
C {devices/lab_pin.sym} 840 200 0 1 {name=l76 sig_type=std_logic lab=vss}
C {symbols/pfet_03v3.sym} 1000 200 0 0 {name=MPP L=2u W=8u nf=2 m=1 model=pfet_03v3 spiceprefix=X ad=0.72p as=1.44p pd=8.36u ps=16.72u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1020 170 1020 150 {lab=vdd}
C {devices/lab_pin.sym} 1020 150 3 0 {name=l77 sig_type=std_logic lab=vdd}
N 980 200 960 200 {lab=vbpcp}
C {devices/lab_pin.sym} 960 200 0 0 {name=l78 sig_type=std_logic lab=vbpcp}
N 1020 230 1020 250 {lab=vbpcp}
C {devices/lab_pin.sym} 1020 250 1 0 {name=l79 sig_type=std_logic lab=vbpcp}
N 1020 200 1040 200 {lab=vdd}
C {devices/lab_pin.sym} 1040 200 0 1 {name=l80 sig_type=std_logic lab=vdd}
C {symbols/nfet_03v3.sym} 1200 200 0 0 {name=MOFF1 L=0.28u W=0.5u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.09p as=0.09p pd=1.36u ps=1.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1220 170 1220 150 {lab=vbncp}
C {devices/lab_pin.sym} 1220 150 3 0 {name=l81 sig_type=std_logic lab=vbncp}
N 1180 200 1160 200 {lab=enb}
C {devices/lab_pin.sym} 1160 200 0 0 {name=l82 sig_type=std_logic lab=enb}
N 1220 230 1220 250 {lab=vss}
C {devices/lab_pin.sym} 1220 250 1 0 {name=l83 sig_type=std_logic lab=vss}
N 1220 200 1240 200 {lab=vss}
C {devices/lab_pin.sym} 1240 200 0 1 {name=l84 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 1400 200 0 0 {name=MOFF2 L=0.28u W=0.5u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.09p as=0.09p pd=1.36u ps=1.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1420 170 1420 150 {lab=nr}
C {devices/lab_pin.sym} 1420 150 3 0 {name=l85 sig_type=std_logic lab=nr}
N 1380 200 1360 200 {lab=enb}
C {devices/lab_pin.sym} 1360 200 0 0 {name=l86 sig_type=std_logic lab=enb}
N 1420 230 1420 250 {lab=vss}
C {devices/lab_pin.sym} 1420 250 1 0 {name=l87 sig_type=std_logic lab=vss}
N 1420 200 1440 200 {lab=vss}
C {devices/lab_pin.sym} 1440 200 0 1 {name=l88 sig_type=std_logic lab=vss}
C {symbols/pfet_03v3.sym} 0 380 0 0 {name=MOFF3 L=0.28u W=0.5u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.09p as=0.09p pd=1.36u ps=1.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 20 350 20 330 {lab=vdd}
C {devices/lab_pin.sym} 20 330 3 0 {name=l89 sig_type=std_logic lab=vdd}
N -20 380 -40 380 {lab=en}
C {devices/lab_pin.sym} -40 380 0 0 {name=l90 sig_type=std_logic lab=en}
N 20 410 20 430 {lab=vbpcp}
C {devices/lab_pin.sym} 20 430 1 0 {name=l91 sig_type=std_logic lab=vbpcp}
N 20 380 40 380 {lab=vdd}
C {devices/lab_pin.sym} 40 380 0 1 {name=l92 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 200 380 0 0 {name=MOFF4 L=0.28u W=0.5u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.09p as=0.09p pd=1.36u ps=1.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 220 350 220 330 {lab=vdd}
C {devices/lab_pin.sym} 220 330 3 0 {name=l93 sig_type=std_logic lab=vdd}
N 180 380 160 380 {lab=en}
C {devices/lab_pin.sym} 160 380 0 0 {name=l94 sig_type=std_logic lab=en}
N 220 410 220 430 {lab=pb0}
C {devices/lab_pin.sym} 220 430 1 0 {name=l95 sig_type=std_logic lab=pb0}
N 220 380 240 380 {lab=vdd}
C {devices/lab_pin.sym} 240 380 0 1 {name=l96 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 400 380 0 0 {name=MPCL L=2u W=2u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.36p as=0.36p pd=4.36u ps=4.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 420 350 420 330 {lab=vdd}
C {devices/lab_pin.sym} 420 330 3 0 {name=l97 sig_type=std_logic lab=vdd}
N 380 380 360 380 {lab=pb0}
C {devices/lab_pin.sym} 360 380 0 0 {name=l98 sig_type=std_logic lab=pb0}
N 420 410 420 430 {lab=vclg}
C {devices/lab_pin.sym} 420 430 1 0 {name=l99 sig_type=std_logic lab=vclg}
N 420 380 440 380 {lab=vdd}
C {devices/lab_pin.sym} 440 380 0 1 {name=l100 sig_type=std_logic lab=vdd}
C {symbols/nfet_03v3.sym} 600 380 0 0 {name=MD1 L=2u W=1u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.18p as=0.18p pd=2.36u ps=2.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 620 350 620 330 {lab=vclg}
C {devices/lab_pin.sym} 620 330 3 0 {name=l101 sig_type=std_logic lab=vclg}
N 580 380 560 380 {lab=vclg}
C {devices/lab_pin.sym} 560 380 0 0 {name=l102 sig_type=std_logic lab=vclg}
N 620 410 620 430 {lab=m1}
C {devices/lab_pin.sym} 620 430 1 0 {name=l103 sig_type=std_logic lab=m1}
N 620 380 640 380 {lab=vss}
C {devices/lab_pin.sym} 640 380 0 1 {name=l104 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 800 380 0 0 {name=MD2 L=2u W=1u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.18p as=0.18p pd=2.36u ps=2.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 820 350 820 330 {lab=m1}
C {devices/lab_pin.sym} 820 330 3 0 {name=l105 sig_type=std_logic lab=m1}
N 780 380 760 380 {lab=m1}
C {devices/lab_pin.sym} 760 380 0 0 {name=l106 sig_type=std_logic lab=m1}
N 820 410 820 430 {lab=vss}
C {devices/lab_pin.sym} 820 430 1 0 {name=l107 sig_type=std_logic lab=vss}
N 820 380 840 380 {lab=vss}
C {devices/lab_pin.sym} 840 380 0 1 {name=l108 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 1000 380 0 0 {name=MCD L=0.28u W=1u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.18p as=0.18p pd=2.36u ps=2.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1020 350 1020 330 {lab=vclg}
C {devices/lab_pin.sym} 1020 330 3 0 {name=l109 sig_type=std_logic lab=vclg}
N 980 380 960 380 {lab=clamp_dis}
C {devices/lab_pin.sym} 960 380 0 0 {name=l110 sig_type=std_logic lab=clamp_dis}
N 1020 410 1020 430 {lab=vss}
C {devices/lab_pin.sym} 1020 430 1 0 {name=l111 sig_type=std_logic lab=vss}
N 1020 380 1040 380 {lab=vss}
C {devices/lab_pin.sym} 1040 380 0 1 {name=l112 sig_type=std_logic lab=vss}
C {symbols/pfet_03v3.sym} 1200 380 0 0 {name=XI0p L=0.28u W=1u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.18p as=0.18p pd=2.36u ps=2.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1220 350 1220 330 {lab=vdd}
C {devices/lab_pin.sym} 1220 330 3 0 {name=l113 sig_type=std_logic lab=vdd}
N 1180 380 1160 380 {lab=icp0}
C {devices/lab_pin.sym} 1160 380 0 0 {name=l114 sig_type=std_logic lab=icp0}
N 1220 410 1220 430 {lab=icpb0}
C {devices/lab_pin.sym} 1220 430 1 0 {name=l115 sig_type=std_logic lab=icpb0}
N 1220 380 1240 380 {lab=vdd}
C {devices/lab_pin.sym} 1240 380 0 1 {name=l116 sig_type=std_logic lab=vdd}
C {symbols/nfet_03v3.sym} 1400 380 0 0 {name=XI0n L=0.28u W=0.5u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.09p as=0.09p pd=1.36u ps=1.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1420 350 1420 330 {lab=icpb0}
C {devices/lab_pin.sym} 1420 330 3 0 {name=l117 sig_type=std_logic lab=icpb0}
N 1380 380 1360 380 {lab=icp0}
C {devices/lab_pin.sym} 1360 380 0 0 {name=l118 sig_type=std_logic lab=icp0}
N 1420 410 1420 430 {lab=vss}
C {devices/lab_pin.sym} 1420 430 1 0 {name=l119 sig_type=std_logic lab=vss}
N 1420 380 1440 380 {lab=vss}
C {devices/lab_pin.sym} 1440 380 0 1 {name=l120 sig_type=std_logic lab=vss}
C {symbols/pfet_03v3.sym} 0 560 0 0 {name=XI1p L=0.28u W=1u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.18p as=0.18p pd=2.36u ps=2.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 20 530 20 510 {lab=vdd}
C {devices/lab_pin.sym} 20 510 3 0 {name=l121 sig_type=std_logic lab=vdd}
N -20 560 -40 560 {lab=icp1}
C {devices/lab_pin.sym} -40 560 0 0 {name=l122 sig_type=std_logic lab=icp1}
N 20 590 20 610 {lab=icpb1}
C {devices/lab_pin.sym} 20 610 1 0 {name=l123 sig_type=std_logic lab=icpb1}
N 20 560 40 560 {lab=vdd}
C {devices/lab_pin.sym} 40 560 0 1 {name=l124 sig_type=std_logic lab=vdd}
C {symbols/nfet_03v3.sym} 200 560 0 0 {name=XI1n L=0.28u W=0.5u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.09p as=0.09p pd=1.36u ps=1.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 220 530 220 510 {lab=icpb1}
C {devices/lab_pin.sym} 220 510 3 0 {name=l125 sig_type=std_logic lab=icpb1}
N 180 560 160 560 {lab=icp1}
C {devices/lab_pin.sym} 160 560 0 0 {name=l126 sig_type=std_logic lab=icp1}
N 220 590 220 610 {lab=vss}
C {devices/lab_pin.sym} 220 610 1 0 {name=l127 sig_type=std_logic lab=vss}
N 220 560 240 560 {lab=vss}
C {devices/lab_pin.sym} 240 560 0 1 {name=l128 sig_type=std_logic lab=vss}
C {symbols/pfet_03v3.sym} 400 560 0 0 {name=XI2p L=0.28u W=1u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.18p as=0.18p pd=2.36u ps=2.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 420 530 420 510 {lab=vdd}
C {devices/lab_pin.sym} 420 510 3 0 {name=l129 sig_type=std_logic lab=vdd}
N 380 560 360 560 {lab=icp2}
C {devices/lab_pin.sym} 360 560 0 0 {name=l130 sig_type=std_logic lab=icp2}
N 420 590 420 610 {lab=icpb2}
C {devices/lab_pin.sym} 420 610 1 0 {name=l131 sig_type=std_logic lab=icpb2}
N 420 560 440 560 {lab=vdd}
C {devices/lab_pin.sym} 440 560 0 1 {name=l132 sig_type=std_logic lab=vdd}
C {symbols/nfet_03v3.sym} 600 560 0 0 {name=XI2n L=0.28u W=0.5u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.09p as=0.09p pd=1.36u ps=1.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 620 530 620 510 {lab=icpb2}
C {devices/lab_pin.sym} 620 510 3 0 {name=l133 sig_type=std_logic lab=icpb2}
N 580 560 560 560 {lab=icp2}
C {devices/lab_pin.sym} 560 560 0 0 {name=l134 sig_type=std_logic lab=icp2}
N 620 590 620 610 {lab=vss}
C {devices/lab_pin.sym} 620 610 1 0 {name=l135 sig_type=std_logic lab=vss}
N 620 560 640 560 {lab=vss}
C {devices/lab_pin.sym} 640 560 0 1 {name=l136 sig_type=std_logic lab=vss}
