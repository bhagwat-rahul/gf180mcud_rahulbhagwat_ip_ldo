v {xschem version=3.4.8RC file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {On-die 0-100 mA load - NMOS mirror, 210:1. NAND3(PGOOD,STBYB,LDENB_B) drives LOAD_DIS: on only in RUN after PGOOD with LDENB low.} 0 -170 0 0 0.45 0.45 {}
C {iopin.sym} 0 -90 0 0 {name=p0 lab=VIN}
C {iopin.sym} 140 -90 0 0 {name=p1 lab=VSS}
C {iopin.sym} 280 -90 0 0 {name=p2 lab=IBIAS}
C {iopin.sym} 420 -90 0 0 {name=p3 lab=LDENB}
C {iopin.sym} 560 -90 0 0 {name=p4 lab=VOUT}
C {iopin.sym} 700 -90 0 0 {name=p5 lab=PGOOD}
C {iopin.sym} 840 -90 0 0 {name=p6 lab=STBY}
C {opin.sym} 980 -90 0 0 {name=p7 lab=LOAD_DIS}
C {gf180mcu_fd_pr/pfet_03v3.sym} 200 150 0 0 {name=MPINV model=pfet_03v3 spiceprefix=X W=2u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 220 120 220 150 {lab=VIN}
C {lab_pin.sym} 220 120 0 0 {name=lp1 lab=VIN}
N 180 150 160 150 {lab=LOAD_DIS}
C {lab_pin.sym} 160 150 0 0 {name=lp2 lab=LOAD_DIS}
N 220 180 220 270 {lab=LDB}
N 220 210 250 210 {lab=LDB}
C {lab_pin.sym} 250 210 0 0 {name=lp3 lab=LDB}
C {gf180mcu_fd_pr/nfet_03v3.sym} 200 300 0 0 {name=MNINV model=nfet_03v3 spiceprefix=X W=1u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 180 300 160 300 {lab=LOAD_DIS}
C {lab_pin.sym} 160 300 0 0 {name=lp4 lab=LOAD_DIS}
N 220 330 220 360 {lab=VSS}
C {lab_pin.sym} 220 360 0 0 {name=lp5 lab=VSS}
C {gf180mcu_fd_pr/nfet_03v3.sym} 450 220 0 0 {name=MNSW model=nfet_03v3 spiceprefix=X W=50u L=0.5u nf=1 m=8 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 470 160 470 190 {lab=VSS}
C {lab_pin.sym} 470 160 0 0 {name=lp6 lab=VSS}
N 430 220 410 220 {lab=LDB}
C {lab_pin.sym} 410 220 0 0 {name=lp7 lab=LDB}
N 470 250 470 280 {lab=ISET}
N 470 280 450 280 {lab=ISET}
N 520 280 520 250 {lab=PP}
C {lab_pin.sym} 520 250 0 1 {name=lsetpp lab=PP}
C {lab_pin.sym} 450 280 0 0 {name=lp8 lab=ISET}
C {gf180mcu_fd_pr/ppolyf_u.sym} 550 280 3 0 {name=RSET W=10u L=7.5u model=ppolyf_u spiceprefix=X m=1}
N 550 300 550 320 {lab=VSS}
C {lab_pin.sym} 550 320 0 0 {name=lp9 lab=VSS}
N 580 280 580 340 {lab=IREF}
N 580 340 930 340 {lab=IREF}
C {lab_pin.sym} 760 340 0 0 {name=lp10 lab=IREF}
C {gf180mcu_fd_pr/nfet_03v3.sym} 700 400 0 0 {name=MREF model=nfet_03v3 spiceprefix=X W=50u L=1u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 720 370 720 340 {lab=IREF}
N 680 400 640 400 {lab=IREF}
N 640 400 640 355 {lab=IREF}
N 640 355 720 355 {lab=IREF}
N 720 355 720 370 {lab=IREF}
N 720 430 720 460 {lab=VSS}
C {lab_pin.sym} 720 460 0 0 {name=lp11 lab=VSS}
C {gf180mcu_fd_pr/nfet_03v3.sym} 950 400 0 0 {name=MIR model=nfet_03v3 spiceprefix=X W=50u L=1u nf=1 m=210 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 930 340 930 400 {lab=IREF}
N 970 330 970 370 {lab=VOUT}
N 970 330 1000 330 {lab=VOUT}
C {lab_pin.sym} 1000 330 0 0 {name=lp12 lab=VOUT}
N 970 430 970 460 {lab=VSS}
C {lab_pin.sym} 970 460 0 0 {name=lp13 lab=VSS}
C {gf180mcu_fd_pr/nfet_03v3.sym} 600 520 0 0 {name=MNCL model=nfet_03v3 spiceprefix=X W=2u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 600 340 600 490 {lab=IREF}
N 600 490 620 490 {lab=IREF}
N 580 520 550 520 {lab=LOAD_DIS}
C {lab_pin.sym} 550 520 0 0 {name=lp14 lab=LOAD_DIS}
N 620 550 620 580 {lab=VSS}
C {lab_pin.sym} 620 580 0 0 {name=lp15 lab=VSS}
T {IBIAS drives a 16x NMOS copy. The PMOS mirror selects 2 base units plus 2/4/8/16 units with LSEL0/1/2/3.
RSET feeds the diode-connected reference for the 210x output bank. MNCL discharges IREF when disabled.} 0 700 0 0 0.3 0.3 {}
N 220 300 220 330 {lab=VSS}
N 470 220 500 220 {lab=VSS}
C {lab_pin.sym} 500 220 0 0 {name=lmnswb lab=VSS}
N 720 400 720 430 {lab=VSS}
N 970 400 970 430 {lab=VSS}
N 620 520 620 550 {lab=VSS}
C {gf180mcu_fd_pr/cap_mim_analog.sym} 850 500 0 0 {name=CIREF W=92.498u L=92.498u model=cap_mim_2f0_m4m5_noshield spiceprefix=X m=1}
N 850 470 850 440 {lab=IREF}
C {lab_pin.sym} 850 440 0 0 {name=lc1 lab=IREF}
N 850 530 850 560 {lab=VSS}
C {lab_pin.sym} 850 560 0 0 {name=lc2 lab=VSS}

C {gf180mcu_fd_pr/pfet_03v3.sym} 1500 150 0 0 {name=MPSTB model=pfet_03v3 spiceprefix=X W=2u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
C {gf180mcu_fd_pr/nfet_03v3.sym} 1500 300 0 0 {name=MNSTB model=nfet_03v3 spiceprefix=X W=1u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 1520 120 1520 150 {lab=VIN}
C {lab_pin.sym} 1520 120 0 0 {name=ls1 lab=VIN}
N 1520 330 1520 360 {lab=VSS}
C {lab_pin.sym} 1520 360 0 0 {name=ls2 lab=VSS}
N 1480 150 1440 150 {lab=STBY}
C {lab_pin.sym} 1440 150 0 0 {name=ls3 lab=STBY}
N 1480 300 1440 300 {lab=STBY}
C {lab_pin.sym} 1440 300 0 0 {name=ls4 lab=STBY}
N 1520 180 1520 270 {lab=STBYB}
C {lab_pin.sym} 1520 210 0 0 {name=ls5 lab=STBYB}
C {gf180mcu_fd_pr/pfet_03v3.sym} 1800 150 0 0 {name=MPLDB model=pfet_03v3 spiceprefix=X W=2u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
C {gf180mcu_fd_pr/nfet_03v3.sym} 1800 300 0 0 {name=MNLDB model=nfet_03v3 spiceprefix=X W=1u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 1820 120 1820 150 {lab=VIN}
C {lab_pin.sym} 1820 120 0 0 {name=ls6 lab=VIN}
N 1820 330 1820 360 {lab=VSS}
C {lab_pin.sym} 1820 360 0 0 {name=ls7 lab=VSS}
N 1780 150 1740 150 {lab=LDENB}
C {lab_pin.sym} 1740 150 0 0 {name=ls8 lab=LDENB}
N 1780 300 1740 300 {lab=LDENB}
C {lab_pin.sym} 1740 300 0 0 {name=ls9 lab=LDENB}
N 1820 180 1820 270 {lab=LDENB_B}
C {lab_pin.sym} 1820 210 0 0 {name=ls10 lab=LDENB_B}
C {gf180mcu_fd_pr/pfet_03v3.sym} 2100 150 0 0 {name=MP1 model=pfet_03v3 spiceprefix=X W=4u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 2120 120 2120 150 {lab=VIN}
C {lab_pin.sym} 2120 120 0 0 {name=lMP1vin lab=VIN}
N 2120 180 2120 210 {lab=LOAD_DIS}
C {lab_pin.sym} 2120 210 0 0 {name=lMP1d lab=LOAD_DIS}
N 2080 150 2040 150 {lab=PGOOD}
C {lab_pin.sym} 2040 150 0 0 {name=lMP1g lab=PGOOD}
C {gf180mcu_fd_pr/pfet_03v3.sym} 2300 150 0 0 {name=MP2 model=pfet_03v3 spiceprefix=X W=4u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 2320 120 2320 150 {lab=VIN}
C {lab_pin.sym} 2320 120 0 0 {name=lMP2vin lab=VIN}
N 2320 180 2320 210 {lab=LOAD_DIS}
C {lab_pin.sym} 2320 210 0 0 {name=lMP2d lab=LOAD_DIS}
N 2280 150 2240 150 {lab=STBYB}
C {lab_pin.sym} 2240 150 0 0 {name=lMP2g lab=STBYB}
C {gf180mcu_fd_pr/pfet_03v3.sym} 2500 150 0 0 {name=MP3 model=pfet_03v3 spiceprefix=X W=4u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 2520 120 2520 150 {lab=VIN}
C {lab_pin.sym} 2520 120 0 0 {name=lMP3vin lab=VIN}
N 2520 180 2520 210 {lab=LOAD_DIS}
C {lab_pin.sym} 2520 210 0 0 {name=lMP3d lab=LOAD_DIS}
N 2480 150 2440 150 {lab=LDENB_B}
C {lab_pin.sym} 2440 150 0 0 {name=lMP3g lab=LDENB_B}
N 1520 300 1520 330 {lab=VSS}
N 1820 300 1820 330 {lab=VSS}

C {gf180mcu_fd_pr/nfet_03v3.sym} 2900 150 0 0 {name=MN1 model=nfet_03v3 spiceprefix=X W=4u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 2920 120 2920 90 {lab=LOAD_DIS}
C {lab_pin.sym} 2920 90 0 0 {name=lsd1 lab=LOAD_DIS}
N 2880 150 2840 150 {lab=PGOOD}
C {lab_pin.sym} 2840 150 0 0 {name=lsg1 lab=PGOOD}
N 2920 150 2950 150 {lab=VSS}
C {lab_pin.sym} 2950 150 0 0 {name=lmn1b lab=VSS}
C {gf180mcu_fd_pr/nfet_03v3.sym} 2900 210 0 0 {name=MN2 model=nfet_03v3 spiceprefix=X W=4u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 2880 210 2840 210 {lab=STBYB}
C {lab_pin.sym} 2840 210 0 0 {name=lsg2 lab=STBYB}
N 2920 210 2950 210 {lab=VSS}
C {lab_pin.sym} 2950 210 0 0 {name=lmn2b lab=VSS}
C {gf180mcu_fd_pr/nfet_03v3.sym} 2900 270 0 0 {name=MN3 model=nfet_03v3 spiceprefix=X W=4u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 2880 270 2840 270 {lab=LDENB_B}
C {lab_pin.sym} 2840 270 0 0 {name=lsg3 lab=LDENB_B}
N 2920 270 2920 330 {lab=VSS}
C {lab_pin.sym} 2920 330 0 0 {name=lss3 lab=VSS}
C {gf180mcu_fd_pr/nfet_03v3.sym} 450 -450 0 0 {name=MNECO model=nfet_03v3 spiceprefix=X W=2u L=2u nf=1 m=16 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 430 -450 390 -450 {lab=IBIAS}
C {lab_pin.sym} 390 -450 0 0 {name=lMNECOg lab=IBIAS}
N 470 -450 530 -450 {lab=VSS}
C {lab_pin.sym} 530 -450 0 1 {name=lMNECOb lab=VSS}
N 470 -480 470 -520 {lab=PM}
C {lab_pin.sym} 470 -520 0 0 {name=lMNECOup lab=PM}
N 470 -420 470 -380 {lab=ISET}
C {lab_pin.sym} 470 -380 0 0 {name=lMNECOlo lab=ISET}
C {gf180mcu_fd_pr/pfet_03v3.sym} 700 -450 0 0 {name=MPEREF model=pfet_03v3 spiceprefix=X W=8u L=2u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 680 -450 640 -450 {lab=PM}
C {lab_pin.sym} 640 -450 0 0 {name=lMPEREFg lab=PM}
N 720 -450 780 -450 {lab=VIN}
C {lab_pin.sym} 780 -450 0 1 {name=lMPEREFb lab=VIN}
N 720 -480 720 -520 {lab=VIN}
C {lab_pin.sym} 720 -520 0 0 {name=lMPEREFup lab=VIN}
N 720 -420 720 -380 {lab=PM}
C {lab_pin.sym} 720 -380 0 0 {name=lMPEREFlo lab=PM}
C {gf180mcu_fd_pr/pfet_03v3.sym} 950 -450 0 0 {name=MPECOPY model=pfet_03v3 spiceprefix=X W=8u L=2u nf=1 m=2 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 930 -450 890 -450 {lab=PM}
C {lab_pin.sym} 890 -450 0 0 {name=lMPECOPYg lab=PM}
N 970 -450 1030 -450 {lab=VIN}
C {lab_pin.sym} 1030 -450 0 1 {name=lMPECOPYb lab=VIN}
N 970 -480 970 -520 {lab=VIN}
C {lab_pin.sym} 970 -520 0 0 {name=lMPECOPYup lab=VIN}
N 970 -420 970 -380 {lab=PP}
C {lab_pin.sym} 970 -380 0 0 {name=lMPECOPYlo lab=PP}
C {ipin.sym} 750 -800 0 0 {name=pSel0 lab=LSEL0}
C {gf180mcu_fd_pr/pfet_03v3.sym} 1000 -800 0 0 {name=PI0 model=pfet_03v3 spiceprefix=X W=2u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 980 -800 940 -800 {lab=LSEL0}
C {lab_pin.sym} 940 -800 0 0 {name=lPI00 lab=LSEL0}
N 1020 -800 1060 -800 {lab=VIN}
C {lab_pin.sym} 1060 -800 0 0 {name=lPI01 lab=VIN}
N 1020 -830 1020 -860 {lab=VIN}
C {lab_pin.sym} 1020 -860 0 0 {name=lPI02 lab=VIN}
N 1020 -770 1020 -740 {lab=LSEL0B}
C {lab_pin.sym} 1020 -740 0 0 {name=lPI03 lab=LSEL0B}
C {gf180mcu_fd_pr/nfet_03v3.sym} 1250 -800 0 0 {name=NI0 model=nfet_03v3 spiceprefix=X W=1u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 1230 -800 1190 -800 {lab=LSEL0}
C {lab_pin.sym} 1190 -800 0 0 {name=lNI00 lab=LSEL0}
N 1270 -800 1310 -800 {lab=VSS}
C {lab_pin.sym} 1310 -800 0 0 {name=lNI01 lab=VSS}
N 1270 -830 1270 -860 {lab=LSEL0B}
C {lab_pin.sym} 1270 -860 0 0 {name=lNI02 lab=LSEL0B}
N 1270 -770 1270 -740 {lab=VSS}
C {lab_pin.sym} 1270 -740 0 0 {name=lNI03 lab=VSS}
C {gf180mcu_fd_pr/pfet_03v3.sym} 1500 -800 0 0 {name=PASS0 model=pfet_03v3 spiceprefix=X W=2u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 1480 -800 1440 -800 {lab=LSEL0B}
C {lab_pin.sym} 1440 -800 0 0 {name=lPASS00 lab=LSEL0B}
N 1520 -800 1560 -800 {lab=VIN}
C {lab_pin.sym} 1560 -800 0 0 {name=lPASS01 lab=VIN}
N 1520 -830 1520 -860 {lab=PM}
C {lab_pin.sym} 1520 -860 0 0 {name=lPASS02 lab=PM}
N 1520 -770 1520 -740 {lab=PG0}
C {lab_pin.sym} 1520 -740 0 0 {name=lPASS03 lab=PG0}
C {gf180mcu_fd_pr/pfet_03v3.sym} 1750 -800 0 0 {name=CLAMP0 model=pfet_03v3 spiceprefix=X W=2u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 1730 -800 1690 -800 {lab=LSEL0}
C {lab_pin.sym} 1690 -800 0 0 {name=lCLAMP00 lab=LSEL0}
N 1770 -800 1810 -800 {lab=VIN}
C {lab_pin.sym} 1810 -800 0 0 {name=lCLAMP01 lab=VIN}
N 1770 -830 1770 -860 {lab=VIN}
C {lab_pin.sym} 1770 -860 0 0 {name=lCLAMP02 lab=VIN}
N 1770 -770 1770 -740 {lab=PG0}
C {lab_pin.sym} 1770 -740 0 0 {name=lCLAMP03 lab=PG0}
C {gf180mcu_fd_pr/pfet_03v3.sym} 2000 -800 0 0 {name=COPY0 model=pfet_03v3 spiceprefix=X W=8u L=2u nf=1 m=2 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 1980 -800 1940 -800 {lab=PG0}
C {lab_pin.sym} 1940 -800 0 0 {name=lCOPY00 lab=PG0}
N 2020 -800 2060 -800 {lab=VIN}
C {lab_pin.sym} 2060 -800 0 0 {name=lCOPY01 lab=VIN}
N 2020 -830 2020 -860 {lab=VIN}
C {lab_pin.sym} 2020 -860 0 0 {name=lCOPY02 lab=VIN}
N 2020 -770 2020 -740 {lab=PP}
C {lab_pin.sym} 2020 -740 0 0 {name=lCOPY03 lab=PP}
C {ipin.sym} 750 -1000 0 0 {name=pSel1 lab=LSEL1}
C {gf180mcu_fd_pr/pfet_03v3.sym} 1000 -1000 0 0 {name=PI1 model=pfet_03v3 spiceprefix=X W=2u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 980 -1000 940 -1000 {lab=LSEL1}
C {lab_pin.sym} 940 -1000 0 0 {name=lPI10 lab=LSEL1}
N 1020 -1000 1060 -1000 {lab=VIN}
C {lab_pin.sym} 1060 -1000 0 0 {name=lPI11 lab=VIN}
N 1020 -1030 1020 -1060 {lab=VIN}
C {lab_pin.sym} 1020 -1060 0 0 {name=lPI12 lab=VIN}
N 1020 -970 1020 -940 {lab=LSEL1B}
C {lab_pin.sym} 1020 -940 0 0 {name=lPI13 lab=LSEL1B}
C {gf180mcu_fd_pr/nfet_03v3.sym} 1250 -1000 0 0 {name=NI1 model=nfet_03v3 spiceprefix=X W=1u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 1230 -1000 1190 -1000 {lab=LSEL1}
C {lab_pin.sym} 1190 -1000 0 0 {name=lNI10 lab=LSEL1}
N 1270 -1000 1310 -1000 {lab=VSS}
C {lab_pin.sym} 1310 -1000 0 0 {name=lNI11 lab=VSS}
N 1270 -1030 1270 -1060 {lab=LSEL1B}
C {lab_pin.sym} 1270 -1060 0 0 {name=lNI12 lab=LSEL1B}
N 1270 -970 1270 -940 {lab=VSS}
C {lab_pin.sym} 1270 -940 0 0 {name=lNI13 lab=VSS}
C {gf180mcu_fd_pr/pfet_03v3.sym} 1500 -1000 0 0 {name=PASS1 model=pfet_03v3 spiceprefix=X W=2u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 1480 -1000 1440 -1000 {lab=LSEL1B}
C {lab_pin.sym} 1440 -1000 0 0 {name=lPASS10 lab=LSEL1B}
N 1520 -1000 1560 -1000 {lab=VIN}
C {lab_pin.sym} 1560 -1000 0 0 {name=lPASS11 lab=VIN}
N 1520 -1030 1520 -1060 {lab=PM}
C {lab_pin.sym} 1520 -1060 0 0 {name=lPASS12 lab=PM}
N 1520 -970 1520 -940 {lab=PG1}
C {lab_pin.sym} 1520 -940 0 0 {name=lPASS13 lab=PG1}
C {gf180mcu_fd_pr/pfet_03v3.sym} 1750 -1000 0 0 {name=CLAMP1 model=pfet_03v3 spiceprefix=X W=2u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 1730 -1000 1690 -1000 {lab=LSEL1}
C {lab_pin.sym} 1690 -1000 0 0 {name=lCLAMP10 lab=LSEL1}
N 1770 -1000 1810 -1000 {lab=VIN}
C {lab_pin.sym} 1810 -1000 0 0 {name=lCLAMP11 lab=VIN}
N 1770 -1030 1770 -1060 {lab=VIN}
C {lab_pin.sym} 1770 -1060 0 0 {name=lCLAMP12 lab=VIN}
N 1770 -970 1770 -940 {lab=PG1}
C {lab_pin.sym} 1770 -940 0 0 {name=lCLAMP13 lab=PG1}
C {gf180mcu_fd_pr/pfet_03v3.sym} 2000 -1000 0 0 {name=COPY1 model=pfet_03v3 spiceprefix=X W=8u L=2u nf=1 m=4 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 1980 -1000 1940 -1000 {lab=PG1}
C {lab_pin.sym} 1940 -1000 0 0 {name=lCOPY10 lab=PG1}
N 2020 -1000 2060 -1000 {lab=VIN}
C {lab_pin.sym} 2060 -1000 0 0 {name=lCOPY11 lab=VIN}
N 2020 -1030 2020 -1060 {lab=VIN}
C {lab_pin.sym} 2020 -1060 0 0 {name=lCOPY12 lab=VIN}
N 2020 -970 2020 -940 {lab=PP}
C {lab_pin.sym} 2020 -940 0 0 {name=lCOPY13 lab=PP}
C {ipin.sym} 750 -1200 0 0 {name=pSel2 lab=LSEL2}
C {gf180mcu_fd_pr/pfet_03v3.sym} 1000 -1200 0 0 {name=PI2 model=pfet_03v3 spiceprefix=X W=2u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 980 -1200 940 -1200 {lab=LSEL2}
C {lab_pin.sym} 940 -1200 0 0 {name=lPI20 lab=LSEL2}
N 1020 -1200 1060 -1200 {lab=VIN}
C {lab_pin.sym} 1060 -1200 0 0 {name=lPI21 lab=VIN}
N 1020 -1230 1020 -1260 {lab=VIN}
C {lab_pin.sym} 1020 -1260 0 0 {name=lPI22 lab=VIN}
N 1020 -1170 1020 -1140 {lab=LSEL2B}
C {lab_pin.sym} 1020 -1140 0 0 {name=lPI23 lab=LSEL2B}
C {gf180mcu_fd_pr/nfet_03v3.sym} 1250 -1200 0 0 {name=NI2 model=nfet_03v3 spiceprefix=X W=1u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 1230 -1200 1190 -1200 {lab=LSEL2}
C {lab_pin.sym} 1190 -1200 0 0 {name=lNI20 lab=LSEL2}
N 1270 -1200 1310 -1200 {lab=VSS}
C {lab_pin.sym} 1310 -1200 0 0 {name=lNI21 lab=VSS}
N 1270 -1230 1270 -1260 {lab=LSEL2B}
C {lab_pin.sym} 1270 -1260 0 0 {name=lNI22 lab=LSEL2B}
N 1270 -1170 1270 -1140 {lab=VSS}
C {lab_pin.sym} 1270 -1140 0 0 {name=lNI23 lab=VSS}
C {gf180mcu_fd_pr/pfet_03v3.sym} 1500 -1200 0 0 {name=PASS2 model=pfet_03v3 spiceprefix=X W=2u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 1480 -1200 1440 -1200 {lab=LSEL2B}
C {lab_pin.sym} 1440 -1200 0 0 {name=lPASS20 lab=LSEL2B}
N 1520 -1200 1560 -1200 {lab=VIN}
C {lab_pin.sym} 1560 -1200 0 0 {name=lPASS21 lab=VIN}
N 1520 -1230 1520 -1260 {lab=PM}
C {lab_pin.sym} 1520 -1260 0 0 {name=lPASS22 lab=PM}
N 1520 -1170 1520 -1140 {lab=PG2}
C {lab_pin.sym} 1520 -1140 0 0 {name=lPASS23 lab=PG2}
C {gf180mcu_fd_pr/pfet_03v3.sym} 1750 -1200 0 0 {name=CLAMP2 model=pfet_03v3 spiceprefix=X W=2u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 1730 -1200 1690 -1200 {lab=LSEL2}
C {lab_pin.sym} 1690 -1200 0 0 {name=lCLAMP20 lab=LSEL2}
N 1770 -1200 1810 -1200 {lab=VIN}
C {lab_pin.sym} 1810 -1200 0 0 {name=lCLAMP21 lab=VIN}
N 1770 -1230 1770 -1260 {lab=VIN}
C {lab_pin.sym} 1770 -1260 0 0 {name=lCLAMP22 lab=VIN}
N 1770 -1170 1770 -1140 {lab=PG2}
C {lab_pin.sym} 1770 -1140 0 0 {name=lCLAMP23 lab=PG2}
C {gf180mcu_fd_pr/pfet_03v3.sym} 2000 -1200 0 0 {name=COPY2 model=pfet_03v3 spiceprefix=X W=8u L=2u nf=1 m=8 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 1980 -1200 1940 -1200 {lab=PG2}
C {lab_pin.sym} 1940 -1200 0 0 {name=lCOPY20 lab=PG2}
N 2020 -1200 2060 -1200 {lab=VIN}
C {lab_pin.sym} 2060 -1200 0 0 {name=lCOPY21 lab=VIN}
N 2020 -1230 2020 -1260 {lab=VIN}
C {lab_pin.sym} 2020 -1260 0 0 {name=lCOPY22 lab=VIN}
N 2020 -1170 2020 -1140 {lab=PP}
C {lab_pin.sym} 2020 -1140 0 0 {name=lCOPY23 lab=PP}
C {ipin.sym} 750 -1400 0 0 {name=pSel3 lab=LSEL3}
C {gf180mcu_fd_pr/pfet_03v3.sym} 1000 -1400 0 0 {name=PI3 model=pfet_03v3 spiceprefix=X W=2u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 980 -1400 940 -1400 {lab=LSEL3}
C {lab_pin.sym} 940 -1400 0 0 {name=lPI30 lab=LSEL3}
N 1020 -1400 1060 -1400 {lab=VIN}
C {lab_pin.sym} 1060 -1400 0 0 {name=lPI31 lab=VIN}
N 1020 -1430 1020 -1460 {lab=VIN}
C {lab_pin.sym} 1020 -1460 0 0 {name=lPI32 lab=VIN}
N 1020 -1370 1020 -1340 {lab=LSEL3B}
C {lab_pin.sym} 1020 -1340 0 0 {name=lPI33 lab=LSEL3B}
C {gf180mcu_fd_pr/nfet_03v3.sym} 1250 -1400 0 0 {name=NI3 model=nfet_03v3 spiceprefix=X W=1u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 1230 -1400 1190 -1400 {lab=LSEL3}
C {lab_pin.sym} 1190 -1400 0 0 {name=lNI30 lab=LSEL3}
N 1270 -1400 1310 -1400 {lab=VSS}
C {lab_pin.sym} 1310 -1400 0 0 {name=lNI31 lab=VSS}
N 1270 -1430 1270 -1460 {lab=LSEL3B}
C {lab_pin.sym} 1270 -1460 0 0 {name=lNI32 lab=LSEL3B}
N 1270 -1370 1270 -1340 {lab=VSS}
C {lab_pin.sym} 1270 -1340 0 0 {name=lNI33 lab=VSS}
C {gf180mcu_fd_pr/pfet_03v3.sym} 1500 -1400 0 0 {name=PASS3 model=pfet_03v3 spiceprefix=X W=2u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 1480 -1400 1440 -1400 {lab=LSEL3B}
C {lab_pin.sym} 1440 -1400 0 0 {name=lPASS30 lab=LSEL3B}
N 1520 -1400 1560 -1400 {lab=VIN}
C {lab_pin.sym} 1560 -1400 0 0 {name=lPASS31 lab=VIN}
N 1520 -1430 1520 -1460 {lab=PM}
C {lab_pin.sym} 1520 -1460 0 0 {name=lPASS32 lab=PM}
N 1520 -1370 1520 -1340 {lab=PG3}
C {lab_pin.sym} 1520 -1340 0 0 {name=lPASS33 lab=PG3}
C {gf180mcu_fd_pr/pfet_03v3.sym} 1750 -1400 0 0 {name=CLAMP3 model=pfet_03v3 spiceprefix=X W=2u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 1730 -1400 1690 -1400 {lab=LSEL3}
C {lab_pin.sym} 1690 -1400 0 0 {name=lCLAMP30 lab=LSEL3}
N 1770 -1400 1810 -1400 {lab=VIN}
C {lab_pin.sym} 1810 -1400 0 0 {name=lCLAMP31 lab=VIN}
N 1770 -1430 1770 -1460 {lab=VIN}
C {lab_pin.sym} 1770 -1460 0 0 {name=lCLAMP32 lab=VIN}
N 1770 -1370 1770 -1340 {lab=PG3}
C {lab_pin.sym} 1770 -1340 0 0 {name=lCLAMP33 lab=PG3}
C {gf180mcu_fd_pr/pfet_03v3.sym} 2000 -1400 0 0 {name=COPY3 model=pfet_03v3 spiceprefix=X W=8u L=2u nf=1 m=16 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
N 1980 -1400 1940 -1400 {lab=PG3}
C {lab_pin.sym} 1940 -1400 0 0 {name=lCOPY30 lab=PG3}
N 2020 -1400 2060 -1400 {lab=VIN}
C {lab_pin.sym} 2060 -1400 0 0 {name=lCOPY31 lab=VIN}
N 2020 -1430 2020 -1460 {lab=VIN}
C {lab_pin.sym} 2020 -1460 0 0 {name=lCOPY32 lab=VIN}
N 2020 -1370 2020 -1340 {lab=PP}
C {lab_pin.sym} 2020 -1340 0 0 {name=lCOPY33 lab=PP}
