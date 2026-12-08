v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {pll_analog -- generated from analog/scripts/pll_design.py} -100 -260 0 0 0.6 0.6 {}
C {devices/iopin.sym} -300 -160 0 0 {name=p0 lab=vdd}
C {devices/iopin.sym} -300 -130 0 0 {name=p1 lab=vss}
C {devices/ipin.sym} -300 -100 0 0 {name=p2 lab=up}
C {devices/ipin.sym} -300 -70 0 0 {name=p3 lab=dn}
C {devices/ipin.sym} -300 -40 0 0 {name=p4 lab=pll_en}
C {devices/ipin.sym} -300 -10 0 0 {name=p5 lab=icp0}
C {devices/ipin.sym} -300 20 0 0 {name=p6 lab=icp1}
C {devices/ipin.sym} -300 50 0 0 {name=p7 lab=icp2}
C {devices/ipin.sym} -300 80 0 0 {name=p8 lab=icp3}
C {devices/ipin.sym} -300 110 0 0 {name=p9 lab=cpoff0}
C {devices/ipin.sym} -300 140 0 0 {name=p10 lab=cpoff1}
C {devices/ipin.sym} -300 170 0 0 {name=p11 lab=band0}
C {devices/ipin.sym} -300 200 0 0 {name=p12 lab=band1}
C {devices/ipin.sym} -300 230 0 0 {name=p13 lab=rs0}
C {devices/ipin.sym} -300 260 0 0 {name=p14 lab=rs1}
C {devices/ipin.sym} -300 290 0 0 {name=p15 lab=rs2}
C {devices/ipin.sym} -300 320 0 0 {name=p16 lab=rs3}
C {devices/ipin.sym} -300 350 0 0 {name=p17 lab=rs4}
C {devices/ipin.sym} -300 380 0 0 {name=p18 lab=rs5}
C {devices/ipin.sym} -300 410 0 0 {name=p19 lab=r3byp}
C {devices/ipin.sym} -300 440 0 0 {name=p20 lab=dual}
C {devices/ipin.sym} -300 470 0 0 {name=p21 lab=clamp_dis}
C {devices/opin.sym} -300 500 0 1 {name=p22 lab=ckv}
C {symbols/pfet_03v3.sym} 0 -160 0 0 {name=XEN1p L=0.28u W=2u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.36p as=0.36p pd=4.36u ps=4.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 20 -190 20 -210 {lab=vdd}
C {devices/lab_pin.sym} 20 -210 3 0 {name=l1 sig_type=std_logic lab=vdd}
N -20 -160 -40 -160 {lab=pll_en}
C {devices/lab_pin.sym} -40 -160 0 0 {name=l2 sig_type=std_logic lab=pll_en}
N 20 -130 20 -110 {lab=enb}
C {devices/lab_pin.sym} 20 -110 1 0 {name=l3 sig_type=std_logic lab=enb}
N 20 -160 40 -160 {lab=vdd}
C {devices/lab_pin.sym} 40 -160 0 1 {name=l4 sig_type=std_logic lab=vdd}
C {symbols/nfet_03v3.sym} 200 -160 0 0 {name=XEN1n L=0.28u W=1u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.18p as=0.18p pd=2.36u ps=2.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 220 -190 220 -210 {lab=enb}
C {devices/lab_pin.sym} 220 -210 3 0 {name=l5 sig_type=std_logic lab=enb}
N 180 -160 160 -160 {lab=pll_en}
C {devices/lab_pin.sym} 160 -160 0 0 {name=l6 sig_type=std_logic lab=pll_en}
N 220 -130 220 -110 {lab=vss}
C {devices/lab_pin.sym} 220 -110 1 0 {name=l7 sig_type=std_logic lab=vss}
N 220 -160 240 -160 {lab=vss}
C {devices/lab_pin.sym} 240 -160 0 1 {name=l8 sig_type=std_logic lab=vss}
C {symbols/pfet_03v3.sym} 400 -160 0 0 {name=XEN2p L=0.28u W=2u nf=1 m=1 model=pfet_03v3 spiceprefix=X ad=0.36p as=0.36p pd=4.36u ps=4.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 420 -190 420 -210 {lab=vdd}
C {devices/lab_pin.sym} 420 -210 3 0 {name=l9 sig_type=std_logic lab=vdd}
N 380 -160 360 -160 {lab=enb}
C {devices/lab_pin.sym} 360 -160 0 0 {name=l10 sig_type=std_logic lab=enb}
N 420 -130 420 -110 {lab=en}
C {devices/lab_pin.sym} 420 -110 1 0 {name=l11 sig_type=std_logic lab=en}
N 420 -160 440 -160 {lab=vdd}
C {devices/lab_pin.sym} 440 -160 0 1 {name=l12 sig_type=std_logic lab=vdd}
C {symbols/nfet_03v3.sym} 600 -160 0 0 {name=XEN2n L=0.28u W=1u nf=1 m=1 model=nfet_03v3 spiceprefix=X ad=0.18p as=0.18p pd=2.36u ps=2.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 620 -190 620 -210 {lab=en}
C {devices/lab_pin.sym} 620 -210 3 0 {name=l13 sig_type=std_logic lab=en}
N 580 -160 560 -160 {lab=enb}
C {devices/lab_pin.sym} 560 -160 0 0 {name=l14 sig_type=std_logic lab=enb}
N 620 -130 620 -110 {lab=vss}
C {devices/lab_pin.sym} 620 -110 1 0 {name=l15 sig_type=std_logic lab=vss}
N 620 -160 640 -160 {lab=vss}
C {devices/lab_pin.sym} 640 -160 0 1 {name=l16 sig_type=std_logic lab=vss}
C {symbols/nfet_03v3.sym} 800 -160 0 0 {name=DCN L=2u W=466.44u nf=104 m=1 model=nfet_03v3 spiceprefix=X ad=41.98p as=42.79p pd=485.2u ps=494.5u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 820 -190 820 -210 {lab=vss}
C {devices/lab_pin.sym} 820 -210 3 0 {name=l17 sig_type=std_logic lab=vss}
N 780 -160 760 -160 {lab=vdd}
C {devices/lab_pin.sym} 760 -160 0 0 {name=l18 sig_type=std_logic lab=vdd}
N 820 -130 820 -110 {lab=vss}
C {devices/lab_pin.sym} 820 -110 1 0 {name=l19 sig_type=std_logic lab=vss}
N 820 -160 840 -160 {lab=vss}
C {devices/lab_pin.sym} 840 -160 0 1 {name=l20 sig_type=std_logic lab=vss}
C {symbols/pfet_03v3.sym} 1000 -160 0 0 {name=DCP L=2u W=103.155u nf=23 m=1 model=pfet_03v3 spiceprefix=X ad=9.688p as=9.688p pd=112u ps=112u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1020 -190 1020 -210 {lab=vdd}
C {devices/lab_pin.sym} 1020 -210 3 0 {name=l21 sig_type=std_logic lab=vdd}
N 980 -160 960 -160 {lab=vss}
C {devices/lab_pin.sym} 960 -160 0 0 {name=l22 sig_type=std_logic lab=vss}
N 1020 -130 1020 -110 {lab=vdd}
C {devices/lab_pin.sym} 1020 -110 1 0 {name=l23 sig_type=std_logic lab=vdd}
N 1020 -160 1040 -160 {lab=vdd}
C {devices/lab_pin.sym} 1040 -160 0 1 {name=l24 sig_type=std_logic lab=vdd}
C {cp_bias.sym} 200 140 0 0 {name=XCPB}
N 80 40.0 60 40.0 {lab=vdd}
C {devices/lab_pin.sym} 60 40.0 0 0 {name=l25 sig_type=std_logic lab=vdd}
N 80 60.0 60 60.0 {lab=vss}
C {devices/lab_pin.sym} 60 60.0 0 0 {name=l26 sig_type=std_logic lab=vss}
N 80 80.0 60 80.0 {lab=en}
C {devices/lab_pin.sym} 60 80.0 0 0 {name=l27 sig_type=std_logic lab=en}
N 80 100.0 60 100.0 {lab=enb}
C {devices/lab_pin.sym} 60 100.0 0 0 {name=l28 sig_type=std_logic lab=enb}
N 80 120.0 60 120.0 {lab=icp0}
C {devices/lab_pin.sym} 60 120.0 0 0 {name=l29 sig_type=std_logic lab=icp0}
N 80 140.0 60 140.0 {lab=icp1}
C {devices/lab_pin.sym} 60 140.0 0 0 {name=l30 sig_type=std_logic lab=icp1}
N 80 160.0 60 160.0 {lab=icp2}
C {devices/lab_pin.sym} 60 160.0 0 0 {name=l31 sig_type=std_logic lab=icp2}
N 80 180.0 60 180.0 {lab=clamp_dis}
C {devices/lab_pin.sym} 60 180.0 0 0 {name=l32 sig_type=std_logic lab=clamp_dis}
N 80 200.0 60 200.0 {lab=vbncp}
C {devices/lab_pin.sym} 60 200.0 0 0 {name=l33 sig_type=std_logic lab=vbncp}
N 80 220.0 60 220.0 {lab=vbpcp}
C {devices/lab_pin.sym} 60 220.0 0 0 {name=l34 sig_type=std_logic lab=vbpcp}
N 80 240.0 60 240.0 {lab=vclg}
C {devices/lab_pin.sym} 60 240.0 0 0 {name=l35 sig_type=std_logic lab=vclg}
C {cp.sym} 700 140 0 0 {name=XCP}
N 580 60.0 560 60.0 {lab=vdd}
C {devices/lab_pin.sym} 560 60.0 0 0 {name=l36 sig_type=std_logic lab=vdd}
N 580 80.0 560 80.0 {lab=vss}
C {devices/lab_pin.sym} 560 80.0 0 0 {name=l37 sig_type=std_logic lab=vss}
N 580 100.0 560 100.0 {lab=up}
C {devices/lab_pin.sym} 560 100.0 0 0 {name=l38 sig_type=std_logic lab=up}
N 580 120.0 560 120.0 {lab=dn}
C {devices/lab_pin.sym} 560 120.0 0 0 {name=l39 sig_type=std_logic lab=dn}
N 580 140.0 560 140.0 {lab=icp3}
C {devices/lab_pin.sym} 560 140.0 0 0 {name=l40 sig_type=std_logic lab=icp3}
N 580 160.0 560 160.0 {lab=vbncp}
C {devices/lab_pin.sym} 560 160.0 0 0 {name=l41 sig_type=std_logic lab=vbncp}
N 580 180.0 560 180.0 {lab=vbpcp}
C {devices/lab_pin.sym} 560 180.0 0 0 {name=l42 sig_type=std_logic lab=vbpcp}
N 580 200.0 560 200.0 {lab=cpoff0}
C {devices/lab_pin.sym} 560 200.0 0 0 {name=l43 sig_type=std_logic lab=cpoff0}
N 580 220.0 560 220.0 {lab=cpoff1}
C {devices/lab_pin.sym} 560 220.0 0 0 {name=l44 sig_type=std_logic lab=cpoff1}
N 820 60.0 840 60.0 {lab=vcp}
C {devices/lab_pin.sym} 840 60.0 0 1 {name=l45 sig_type=std_logic lab=vcp}
C {lf.sym} 1200 140 0 0 {name=XLF}
N 1080 20.0 1060 20.0 {lab=vdd}
C {devices/lab_pin.sym} 1060 20.0 0 0 {name=l46 sig_type=std_logic lab=vdd}
N 1080 40.0 1060 40.0 {lab=vss}
C {devices/lab_pin.sym} 1060 40.0 0 0 {name=l47 sig_type=std_logic lab=vss}
N 1080 60.0 1060 60.0 {lab=en}
C {devices/lab_pin.sym} 1060 60.0 0 0 {name=l48 sig_type=std_logic lab=en}
N 1080 80.0 1060 80.0 {lab=vclg}
C {devices/lab_pin.sym} 1060 80.0 0 0 {name=l49 sig_type=std_logic lab=vclg}
N 1080 100.0 1060 100.0 {lab=rs0}
C {devices/lab_pin.sym} 1060 100.0 0 0 {name=l50 sig_type=std_logic lab=rs0}
N 1080 120.0 1060 120.0 {lab=rs1}
C {devices/lab_pin.sym} 1060 120.0 0 0 {name=l51 sig_type=std_logic lab=rs1}
N 1080 140.0 1060 140.0 {lab=rs2}
C {devices/lab_pin.sym} 1060 140.0 0 0 {name=l52 sig_type=std_logic lab=rs2}
N 1080 160.0 1060 160.0 {lab=rs3}
C {devices/lab_pin.sym} 1060 160.0 0 0 {name=l53 sig_type=std_logic lab=rs3}
N 1080 180.0 1060 180.0 {lab=rs4}
C {devices/lab_pin.sym} 1060 180.0 0 0 {name=l54 sig_type=std_logic lab=rs4}
N 1080 200.0 1060 200.0 {lab=rs5}
C {devices/lab_pin.sym} 1060 200.0 0 0 {name=l55 sig_type=std_logic lab=rs5}
N 1080 220.0 1060 220.0 {lab=r3byp}
C {devices/lab_pin.sym} 1060 220.0 0 0 {name=l56 sig_type=std_logic lab=r3byp}
N 1080 240.0 1060 240.0 {lab=dual}
C {devices/lab_pin.sym} 1060 240.0 0 0 {name=l57 sig_type=std_logic lab=dual}
N 1320 20.0 1340 20.0 {lab=vcp}
C {devices/lab_pin.sym} 1340 20.0 0 1 {name=l58 sig_type=std_logic lab=vcp}
N 1320 40.0 1340 40.0 {lab=vcv}
C {devices/lab_pin.sym} 1340 40.0 0 1 {name=l59 sig_type=std_logic lab=vcv}
N 1080 260.0 1060 260.0 {lab=vcc}
C {devices/lab_pin.sym} 1060 260.0 0 0 {name=l60 sig_type=std_logic lab=vcc}
C {vco.sym} 200 560 0 0 {name=XVCO}
N 80 490.0 60 490.0 {lab=vdd}
C {devices/lab_pin.sym} 60 490.0 0 0 {name=l61 sig_type=std_logic lab=vdd}
N 80 510.0 60 510.0 {lab=vss}
C {devices/lab_pin.sym} 60 510.0 0 0 {name=l62 sig_type=std_logic lab=vss}
N 80 530.0 60 530.0 {lab=vcv}
C {devices/lab_pin.sym} 60 530.0 0 0 {name=l63 sig_type=std_logic lab=vcv}
N 80 550.0 60 550.0 {lab=vcc}
C {devices/lab_pin.sym} 60 550.0 0 0 {name=l64 sig_type=std_logic lab=vcc}
N 80 570.0 60 570.0 {lab=band0}
C {devices/lab_pin.sym} 60 570.0 0 0 {name=l65 sig_type=std_logic lab=band0}
N 80 590.0 60 590.0 {lab=band1}
C {devices/lab_pin.sym} 60 590.0 0 0 {name=l66 sig_type=std_logic lab=band1}
N 80 610.0 60 610.0 {lab=enb}
C {devices/lab_pin.sym} 60 610.0 0 0 {name=l67 sig_type=std_logic lab=enb}
N 320 490.0 340 490.0 {lab=p0}
C {devices/lab_pin.sym} 340 490.0 0 1 {name=l68 sig_type=std_logic lab=p0}
N 320 510.0 340 510.0 {lab=n0}
C {devices/lab_pin.sym} 340 510.0 0 1 {name=l69 sig_type=std_logic lab=n0}
N 80 630.0 60 630.0 {lab=vbn}
C {devices/lab_pin.sym} 60 630.0 0 0 {name=l70 sig_type=std_logic lab=vbn}
C {d2s.sym} 700 560 0 0 {name=XD2S}
N 580 510.0 560 510.0 {lab=vdd}
C {devices/lab_pin.sym} 560 510.0 0 0 {name=l71 sig_type=std_logic lab=vdd}
N 580 530.0 560 530.0 {lab=vss}
C {devices/lab_pin.sym} 560 530.0 0 0 {name=l72 sig_type=std_logic lab=vss}
N 580 550.0 560 550.0 {lab=p0}
C {devices/lab_pin.sym} 560 550.0 0 0 {name=l73 sig_type=std_logic lab=p0}
N 580 570.0 560 570.0 {lab=n0}
C {devices/lab_pin.sym} 560 570.0 0 0 {name=l74 sig_type=std_logic lab=n0}
N 580 590.0 560 590.0 {lab=vcc}
C {devices/lab_pin.sym} 560 590.0 0 0 {name=l75 sig_type=std_logic lab=vcc}
N 580 610.0 560 610.0 {lab=enb}
C {devices/lab_pin.sym} 560 610.0 0 0 {name=l76 sig_type=std_logic lab=enb}
N 820 510.0 840 510.0 {lab=ckf}
C {devices/lab_pin.sym} 840 510.0 0 1 {name=l77 sig_type=std_logic lab=ckf}
C {div2.sym} 1200 560 0 0 {name=XDIV}
N 1080 540.0 1060 540.0 {lab=vdd}
C {devices/lab_pin.sym} 1060 540.0 0 0 {name=l78 sig_type=std_logic lab=vdd}
N 1080 560.0 1060 560.0 {lab=vss}
C {devices/lab_pin.sym} 1060 560.0 0 0 {name=l79 sig_type=std_logic lab=vss}
N 1080 580.0 1060 580.0 {lab=ckf}
C {devices/lab_pin.sym} 1060 580.0 0 0 {name=l80 sig_type=std_logic lab=ckf}
N 1320 540.0 1340 540.0 {lab=ckv}
C {devices/lab_pin.sym} 1340 540.0 0 1 {name=l81 sig_type=std_logic lab=ckv}
