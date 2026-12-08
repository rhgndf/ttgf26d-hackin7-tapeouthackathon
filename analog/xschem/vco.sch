v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {vco -- generated from analog/scripts/pll_design.py} -100 -260 0 0 0.6 0.6 {}
C {devices/iopin.sym} -300 -160 0 0 {name=p0 lab=vdd}
C {devices/iopin.sym} -300 -130 0 0 {name=p1 lab=vss}
C {devices/ipin.sym} -300 -100 0 0 {name=p2 lab=vc}
C {devices/ipin.sym} -300 -70 0 0 {name=p3 lab=vcc}
C {devices/ipin.sym} -300 -40 0 0 {name=p4 lab=b0}
C {devices/ipin.sym} -300 -10 0 0 {name=p5 lab=b1}
C {devices/ipin.sym} -300 20 0 0 {name=p6 lab=enb}
C {devices/opin.sym} -300 50 0 1 {name=p7 lab=p0}
C {devices/opin.sym} -300 80 0 1 {name=p8 lab=n0}
C {devices/ipin.sym} -300 110 0 0 {name=p9 lab=vbn}
C {vco_bias.sym} 200 -40 0 0 {name=XB}
N 80 -90.0 60 -90.0 {lab=vdd}
C {devices/lab_pin.sym} 60 -90.0 0 0 {name=l1 sig_type=std_logic lab=vdd}
N 80 -70.0 60 -70.0 {lab=vss}
C {devices/lab_pin.sym} 60 -70.0 0 0 {name=l2 sig_type=std_logic lab=vss}
N 80 -50.0 60 -50.0 {lab=vc}
C {devices/lab_pin.sym} 60 -50.0 0 0 {name=l3 sig_type=std_logic lab=vc}
N 80 -30.0 60 -30.0 {lab=vcc}
C {devices/lab_pin.sym} 60 -30.0 0 0 {name=l4 sig_type=std_logic lab=vcc}
N 80 -10.0 60 -10.0 {lab=vbn}
C {devices/lab_pin.sym} 60 -10.0 0 0 {name=l5 sig_type=std_logic lab=vbn}
N 80 10.0 60 10.0 {lab=enb}
C {devices/lab_pin.sym} 60 10.0 0 0 {name=l6 sig_type=std_logic lab=enb}
C {vco_dcell.sym} 700 -40 0 0 {name=X0}
N 580 -120.0 560 -120.0 {lab=vdd}
C {devices/lab_pin.sym} 560 -120.0 0 0 {name=l7 sig_type=std_logic lab=vdd}
N 580 -100.0 560 -100.0 {lab=vss}
C {devices/lab_pin.sym} 560 -100.0 0 0 {name=l8 sig_type=std_logic lab=vss}
N 580 -80.0 560 -80.0 {lab=p0}
C {devices/lab_pin.sym} 560 -80.0 0 0 {name=l9 sig_type=std_logic lab=p0}
N 580 -60.0 560 -60.0 {lab=n0}
C {devices/lab_pin.sym} 560 -60.0 0 0 {name=l10 sig_type=std_logic lab=n0}
N 820 -120.0 840 -120.0 {lab=p1}
C {devices/lab_pin.sym} 840 -120.0 0 1 {name=l11 sig_type=std_logic lab=p1}
N 820 -100.0 840 -100.0 {lab=n1}
C {devices/lab_pin.sym} 840 -100.0 0 1 {name=l12 sig_type=std_logic lab=n1}
N 580 -40.0 560 -40.0 {lab=vbn}
C {devices/lab_pin.sym} 560 -40.0 0 0 {name=l13 sig_type=std_logic lab=vbn}
N 580 -20.0 560 -20.0 {lab=vc}
C {devices/lab_pin.sym} 560 -20.0 0 0 {name=l14 sig_type=std_logic lab=vc}
N 580 0.0 560 0.0 {lab=vcc}
C {devices/lab_pin.sym} 560 0.0 0 0 {name=l15 sig_type=std_logic lab=vcc}
N 580 20.0 560 20.0 {lab=b0}
C {devices/lab_pin.sym} 560 20.0 0 0 {name=l16 sig_type=std_logic lab=b0}
N 580 40.0 560 40.0 {lab=b1}
C {devices/lab_pin.sym} 560 40.0 0 0 {name=l17 sig_type=std_logic lab=b1}
C {vco_dcell.sym} 1200 -40 0 0 {name=X1}
N 1080 -120.0 1060 -120.0 {lab=vdd}
C {devices/lab_pin.sym} 1060 -120.0 0 0 {name=l18 sig_type=std_logic lab=vdd}
N 1080 -100.0 1060 -100.0 {lab=vss}
C {devices/lab_pin.sym} 1060 -100.0 0 0 {name=l19 sig_type=std_logic lab=vss}
N 1080 -80.0 1060 -80.0 {lab=p1}
C {devices/lab_pin.sym} 1060 -80.0 0 0 {name=l20 sig_type=std_logic lab=p1}
N 1080 -60.0 1060 -60.0 {lab=n1}
C {devices/lab_pin.sym} 1060 -60.0 0 0 {name=l21 sig_type=std_logic lab=n1}
N 1320 -120.0 1340 -120.0 {lab=p2}
C {devices/lab_pin.sym} 1340 -120.0 0 1 {name=l22 sig_type=std_logic lab=p2}
N 1320 -100.0 1340 -100.0 {lab=n2}
C {devices/lab_pin.sym} 1340 -100.0 0 1 {name=l23 sig_type=std_logic lab=n2}
N 1080 -40.0 1060 -40.0 {lab=vbn}
C {devices/lab_pin.sym} 1060 -40.0 0 0 {name=l24 sig_type=std_logic lab=vbn}
N 1080 -20.0 1060 -20.0 {lab=vc}
C {devices/lab_pin.sym} 1060 -20.0 0 0 {name=l25 sig_type=std_logic lab=vc}
N 1080 0.0 1060 0.0 {lab=vcc}
C {devices/lab_pin.sym} 1060 0.0 0 0 {name=l26 sig_type=std_logic lab=vcc}
N 1080 20.0 1060 20.0 {lab=b0}
C {devices/lab_pin.sym} 1060 20.0 0 0 {name=l27 sig_type=std_logic lab=b0}
N 1080 40.0 1060 40.0 {lab=b1}
C {devices/lab_pin.sym} 1060 40.0 0 0 {name=l28 sig_type=std_logic lab=b1}
C {vco_dcell.sym} 200 380 0 0 {name=X2}
N 80 300.0 60 300.0 {lab=vdd}
C {devices/lab_pin.sym} 60 300.0 0 0 {name=l29 sig_type=std_logic lab=vdd}
N 80 320.0 60 320.0 {lab=vss}
C {devices/lab_pin.sym} 60 320.0 0 0 {name=l30 sig_type=std_logic lab=vss}
N 80 340.0 60 340.0 {lab=p2}
C {devices/lab_pin.sym} 60 340.0 0 0 {name=l31 sig_type=std_logic lab=p2}
N 80 360.0 60 360.0 {lab=n2}
C {devices/lab_pin.sym} 60 360.0 0 0 {name=l32 sig_type=std_logic lab=n2}
N 320 300.0 340 300.0 {lab=p3}
C {devices/lab_pin.sym} 340 300.0 0 1 {name=l33 sig_type=std_logic lab=p3}
N 320 320.0 340 320.0 {lab=n3}
C {devices/lab_pin.sym} 340 320.0 0 1 {name=l34 sig_type=std_logic lab=n3}
N 80 380.0 60 380.0 {lab=vbn}
C {devices/lab_pin.sym} 60 380.0 0 0 {name=l35 sig_type=std_logic lab=vbn}
N 80 400.0 60 400.0 {lab=vc}
C {devices/lab_pin.sym} 60 400.0 0 0 {name=l36 sig_type=std_logic lab=vc}
N 80 420.0 60 420.0 {lab=vcc}
C {devices/lab_pin.sym} 60 420.0 0 0 {name=l37 sig_type=std_logic lab=vcc}
N 80 440.0 60 440.0 {lab=b0}
C {devices/lab_pin.sym} 60 440.0 0 0 {name=l38 sig_type=std_logic lab=b0}
N 80 460.0 60 460.0 {lab=b1}
C {devices/lab_pin.sym} 60 460.0 0 0 {name=l39 sig_type=std_logic lab=b1}
C {vco_dcell.sym} 700 380 0 0 {name=X3}
N 580 300.0 560 300.0 {lab=vdd}
C {devices/lab_pin.sym} 560 300.0 0 0 {name=l40 sig_type=std_logic lab=vdd}
N 580 320.0 560 320.0 {lab=vss}
C {devices/lab_pin.sym} 560 320.0 0 0 {name=l41 sig_type=std_logic lab=vss}
N 580 340.0 560 340.0 {lab=p3}
C {devices/lab_pin.sym} 560 340.0 0 0 {name=l42 sig_type=std_logic lab=p3}
N 580 360.0 560 360.0 {lab=n3}
C {devices/lab_pin.sym} 560 360.0 0 0 {name=l43 sig_type=std_logic lab=n3}
N 820 300.0 840 300.0 {lab=n0}
C {devices/lab_pin.sym} 840 300.0 0 1 {name=l44 sig_type=std_logic lab=n0}
N 820 320.0 840 320.0 {lab=p0}
C {devices/lab_pin.sym} 840 320.0 0 1 {name=l45 sig_type=std_logic lab=p0}
N 580 380.0 560 380.0 {lab=vbn}
C {devices/lab_pin.sym} 560 380.0 0 0 {name=l46 sig_type=std_logic lab=vbn}
N 580 400.0 560 400.0 {lab=vc}
C {devices/lab_pin.sym} 560 400.0 0 0 {name=l47 sig_type=std_logic lab=vc}
N 580 420.0 560 420.0 {lab=vcc}
C {devices/lab_pin.sym} 560 420.0 0 0 {name=l48 sig_type=std_logic lab=vcc}
N 580 440.0 560 440.0 {lab=b0}
C {devices/lab_pin.sym} 560 440.0 0 0 {name=l49 sig_type=std_logic lab=b0}
N 580 460.0 560 460.0 {lab=b1}
C {devices/lab_pin.sym} 560 460.0 0 0 {name=l50 sig_type=std_logic lab=b1}
