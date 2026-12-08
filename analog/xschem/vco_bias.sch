v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {vco_bias -- generated from analog/scripts/pll_design.py} -100 -260 0 0 0.6 0.6 {}
C {devices/iopin.sym} -300 -160 0 0 {name=p0 lab=vdd}
C {devices/iopin.sym} -300 -130 0 0 {name=p1 lab=vss}
C {devices/ipin.sym} -300 -100 0 0 {name=p2 lab=vc}
C {devices/ipin.sym} -300 -70 0 0 {name=p3 lab=vcc}
C {devices/ipin.sym} -300 -40 0 0 {name=p4 lab=vbn}
C {devices/ipin.sym} -300 -10 0 0 {name=p5 lab=enb}
C {symbols/pfet_03v3.sym} 0 -160 0 0 {name=MB1f L=0.35u W=8u nf=2 m=1 model=pfet_03v3 spiceprefix=X ad=0.72p as=1.44p pd=8.36u ps=16.72u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 20 -190 20 -210 {lab=vdd}
C {devices/lab_pin.sym} 20 -210 3 0 {name=l1 sig_type=std_logic lab=vdd}
N -20 -160 -40 -160 {lab=vc}
C {devices/lab_pin.sym} -40 -160 0 0 {name=l2 sig_type=std_logic lab=vc}
N 20 -130 20 -110 {lab=vbn}
C {devices/lab_pin.sym} 20 -110 1 0 {name=l3 sig_type=std_logic lab=vbn}
N 20 -160 40 -160 {lab=vdd}
C {devices/lab_pin.sym} 40 -160 0 1 {name=l4 sig_type=std_logic lab=vdd}
C {symbols/pfet_03v3.sym} 200 -160 0 0 {name=MB1c L=0.35u W=8u nf=2 m=1 model=pfet_03v3 spiceprefix=X ad=0.72p as=1.44p pd=8.36u ps=16.72u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 220 -190 220 -210 {lab=vdd}
C {devices/lab_pin.sym} 220 -210 3 0 {name=l5 sig_type=std_logic lab=vdd}
N 180 -160 160 -160 {lab=vcc}
C {devices/lab_pin.sym} 160 -160 0 0 {name=l6 sig_type=std_logic lab=vcc}
N 220 -130 220 -110 {lab=vbn}
C {devices/lab_pin.sym} 220 -110 1 0 {name=l7 sig_type=std_logic lab=vbn}
N 220 -160 240 -160 {lab=vdd}
C {devices/lab_pin.sym} 240 -160 0 1 {name=l8 sig_type=std_logic lab=vdd}
C {symbols/nfet_03v3.sym} 400 -160 0 0 {name=MB2 L=0.5u W=16u nf=4 m=1 model=nfet_03v3 spiceprefix=X ad=1.44p as=2.16p pd=16.72u ps=25.08u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 420 -190 420 -210 {lab=vbn}
C {devices/lab_pin.sym} 420 -210 3 0 {name=l9 sig_type=std_logic lab=vbn}
N 380 -160 360 -160 {lab=vbn}
C {devices/lab_pin.sym} 360 -160 0 0 {name=l10 sig_type=std_logic lab=vbn}
N 420 -130 420 -110 {lab=vss}
C {devices/lab_pin.sym} 420 -110 1 0 {name=l11 sig_type=std_logic lab=vss}
N 420 -160 440 -160 {lab=vss}
C {devices/lab_pin.sym} 440 -160 0 1 {name=l12 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 600 -160 0 0 {name=MBEN L=0.28u W=2u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.36p as=0.36p pd=4.36u ps=4.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 620 -190 620 -210 {lab=vbn}
C {devices/lab_pin.sym} 620 -210 3 0 {name=l13 sig_type=std_logic lab=vbn}
N 580 -160 560 -160 {lab=enb}
C {devices/lab_pin.sym} 560 -160 0 0 {name=l14 sig_type=std_logic lab=enb}
N 620 -130 620 -110 {lab=vss}
C {devices/lab_pin.sym} 620 -110 1 0 {name=l15 sig_type=std_logic lab=vss}
N 620 -160 640 -160 {lab=vss}
C {devices/lab_pin.sym} 640 -160 0 1 {name=l16 sig_type=std_logic lab=vss}
