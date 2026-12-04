v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
T {Power stage - pass array, discharge and fast line rejection} -480 -190 0 0 0.45 0.45 {}
T {MPASS: W=50 um, L=0.28 um, m=400 -> 20,000 um total width.
Multiplicity is not a finished finger/contact/metal layout. No reverse blocking or current limit.
OFF: MPOFF (40 um) pulls GATE to VIN, MNDIS (20 um) + RDIS (500 ohm) discharge VOUT.
RDIS does not actively clamp RUN overshoot and is inactive whenever EN is high.} -330 270 0 0 0.3 0.3 {}
N -110 -80 -110 -40 {lab=ENB}
N -180 0 -140 0 {lab=VSS}
N 240 0 240 60 {lab=VOUT}
N 240 60 240 120 {lab=VOUT}
N 140 0 240 0 {lab=VOUT}
N -80 0 80 0 {lab=DIS}
N -140 0 -110 0 {lab=VSS}
N 80 120 110 120 {lab=VIN}
N 140 120 240 120 {lab=VOUT}
N -80 120 -80 150 {lab=VIN}
N -80 120 80 120 {lab=VIN}
N 110 160 110 200 {lab=PG}
C {lab_pin.sym} 110 200 0 0 {name=lpg lab=PG}
N -80 180 0 180 {lab=GATE}
N -180 150 -120 150 {lab=EN}
C {iopin.sym} 0 120 3 0 {name=p0 lab=VIN}
C {iopin.sym} -180 0 0 1 {name=p1 lab=VSS}
C {iopin.sym} -180 150 0 1 {name=p2 lab=EN}
C {iopin.sym} -110 -80 3 0 {name=p3 lab=ENB}
C {iopin.sym} 0 180 1 0 {name=p4 lab=GATE}
C {iopin.sym} 240 60 0 0 {name=p5 lab=VOUT}
C {gf180mcu_fd_pr/pfet_03v3.sym} 110 140 3 0 {name=MPASS model=pfet_03v3 spiceprefix=X W=50u L=0.28u nf=1 m=400 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
C {gf180mcu_fd_pr/pfet_03v3.sym} -100 150 0 0 {name=MPOFF model=pfet_03v3 spiceprefix=X W=40u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
C {gf180mcu_fd_pr/ppolyf_u.sym} 110 0 1 1 {name=RDIS W=10u L=14.114u model=ppolyf_u spiceprefix=X m=1}
C {lab_pin.sym} 110 20 0 0 {name=lrb14 lab=VSS}
C {gf180mcu_fd_pr/nfet_03v3.sym} -110 -20 1 0 {name=MNDIS model=nfet_03v3 spiceprefix=X W=20u L=0.5u nf=1 m=1 ad="'int((nf+1)/2)*W/nf*0.18u'" as="'int((nf+2)/2)*W/nf*0.18u'" pd="'2*int((nf+1)/2)*(W/nf+0.18u)'" ps="'2*int((nf+2)/2)*(W/nf+0.18u)'" nrd="'0.18u/W'" nrs="'0.18u/W'" sa=0 sb=0 sd=0}
C {lab_wire.sym} 0 0 1 0 {name=l4 lab=DIS}
C {iopin.sym} -350 410 0 0 {name=p6 lab=PB}
C {iopin.sym} -220 410 0 0 {name=p7 lab=STBY}
C {iopin.sym} -90 410 0 0 {name=p8 lab=PGOOD}
T {Line sensing: balanced AC coupling into BP and BM} -480 505 0 0 0.42 0.42 {}
C {gf180mcu_fd_pr/cap_mim_analog.sym} -390 620 0 0 {name=ffCbp model=cap_mim_2f0_m4m5_noshield spiceprefix=X W=35.255u L=35.255u m=1}
N -390 590 -390 555 {lab=GATE}
C {lab_pin.sym} -390 555 0 0 {name=lffCbp0 lab=GATE}
N -390 650 -390 685 {lab=BP}
C {lab_pin.sym} -390 685 0 0 {name=lffCbp1 lab=BP}
C {gf180mcu_fd_pr/cap_mim_analog.sym} -100 620 0 0 {name=ffCbm model=cap_mim_2f0_m4m5_noshield spiceprefix=X W=35.255u L=35.255u m=1}
N -100 590 -100 555 {lab=PG}
C {lab_pin.sym} -100 555 0 0 {name=lffCbm0 lab=PG}
N -100 650 -100 685 {lab=BM}
C {lab_pin.sym} -100 685 0 0 {name=lffCbm1 lab=BM}
C {gf180mcu_fd_pr/cap_mim_analog.sym} 190 620 0 0 {name=ffCsp model=cap_mim_2f0_m4m5_noshield spiceprefix=X W=28.404u L=28.404u m=1}
N 190 590 190 555 {lab=VIN}
C {lab_pin.sym} 190 555 0 0 {name=lffCsp0 lab=VIN}
N 190 650 190 685 {lab=BP}
C {lab_pin.sym} 190 685 0 0 {name=lffCsp1 lab=BP}
C {gf180mcu_fd_pr/cap_mim_analog.sym} 480 620 0 0 {name=ffCsm model=cap_mim_2f0_m4m5_noshield spiceprefix=X W=28.404u L=28.404u m=1}
N 480 590 480 555 {lab=VSS}
C {lab_pin.sym} 480 555 0 0 {name=lffCsm0 lab=VSS}
N 480 650 480 685 {lab=BM}
C {lab_pin.sym} 480 685 0 0 {name=lffCsm1 lab=BM}
C {gf180mcu_fd_pr/ppolyf_u_1k.sym} 770 620 0 0 {name=ffRbp model=ppolyf_u_1k spiceprefix=X W=1u L=1192.800u m=1}
N 770 650 770 690 {lab=GATE}
C {lab_pin.sym} 770 690 0 0 {name=lffRbp0 lab=GATE}
N 770 590 770 550 {lab=BP}
C {lab_pin.sym} 770 550 0 0 {name=lffRbp1 lab=BP}
N 750 620 710 620 {lab=VSS}
C {lab_pin.sym} 710 620 0 0 {name=lffRbp2 lab=VSS}
C {gf180mcu_fd_pr/ppolyf_u_1k.sym} 1060 620 0 0 {name=ffRbm model=ppolyf_u_1k spiceprefix=X W=1u L=1192.800u m=1}
N 1060 650 1060 690 {lab=PG}
C {lab_pin.sym} 1060 690 0 0 {name=lffRbm0 lab=PG}
N 1060 590 1060 550 {lab=BM}
C {lab_pin.sym} 1060 550 0 0 {name=lffRbm1 lab=BM}
N 1040 620 1000 620 {lab=VSS}
C {lab_pin.sym} 1000 620 0 0 {name=lffRbm2 lab=VSS}
T {Fast gate driver: differential pair, mirror load and gate isolation} -480 765 0 0 0.42 0.42 {}
C {gf180mcu_fd_pr/nfet_03v3.sym} -390 880 0 0 {name=ffdi model=nfet_03v3 spiceprefix=X W=20u L=0.5u nf=1 m=16 ad=3.6p as=3.6p pd=40.36u ps=40.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N -370 850 -370 820 {lab=UP}
C {lab_pin.sym} -370 820 0 0 {name=lffdi0 lab=UP}
N -410 880 -450 880 {lab=BP}
C {lab_pin.sym} -450 880 0 0 {name=lffdi1 lab=BP}
N -370 910 -370 940 {lab=T}
C {lab_pin.sym} -370 940 0 0 {name=lffdi2 lab=T}
N -370 880 -330 880 {lab=VSS}
C {lab_pin.sym} -330 880 0 1 {name=lffdi3 lab=VSS}
C {gf180mcu_fd_pr/nfet_03v3.sym} -100 880 0 0 {name=ffdo model=nfet_03v3 spiceprefix=X W=20u L=0.5u nf=1 m=16 ad=3.6p as=3.6p pd=40.36u ps=40.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N -80 850 -80 820 {lab=PG}
C {lab_pin.sym} -80 820 0 0 {name=lffdo0 lab=PG}
N -120 880 -160 880 {lab=BM}
C {lab_pin.sym} -160 880 0 0 {name=lffdo1 lab=BM}
N -80 910 -80 940 {lab=T}
C {lab_pin.sym} -80 940 0 0 {name=lffdo2 lab=T}
N -80 880 -40 880 {lab=VSS}
C {lab_pin.sym} -40 880 0 1 {name=lffdo3 lab=VSS}
C {gf180mcu_fd_pr/pfet_03v3.sym} 190 880 0 0 {name=ffmr model=pfet_03v3 spiceprefix=X W=40u L=0.5u nf=1 m=16 ad=7.2p as=7.2p pd=80.36u ps=80.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 210 910 210 940 {lab=UP}
C {lab_pin.sym} 210 940 0 0 {name=lffmr0 lab=UP}
N 170 880 130 880 {lab=UP}
C {lab_pin.sym} 130 880 0 0 {name=lffmr1 lab=UP}
N 210 850 210 820 {lab=VIN}
C {lab_pin.sym} 210 820 0 0 {name=lffmr2 lab=VIN}
N 210 880 250 880 {lab=VIN}
C {lab_pin.sym} 250 880 0 1 {name=lffmr3 lab=VIN}
C {gf180mcu_fd_pr/pfet_03v3.sym} 480 880 0 0 {name=ffmo model=pfet_03v3 spiceprefix=X W=40u L=0.5u nf=1 m=16 ad=7.2p as=7.2p pd=80.36u ps=80.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 500 910 500 940 {lab=PG}
C {lab_pin.sym} 500 940 0 0 {name=lffmo0 lab=PG}
N 460 880 420 880 {lab=UP}
C {lab_pin.sym} 420 880 0 0 {name=lffmo1 lab=UP}
N 500 850 500 820 {lab=VIN}
C {lab_pin.sym} 500 820 0 0 {name=lffmo2 lab=VIN}
N 500 880 540 880 {lab=VIN}
C {lab_pin.sym} 540 880 0 1 {name=lffmo3 lab=VIN}
C {gf180mcu_fd_pr/ppolyf_u.sym} 770 880 0 0 {name=ffRroute model=ppolyf_u spiceprefix=X W=2u L=8.475u m=1}
N 770 910 770 950 {lab=GATE}
C {lab_pin.sym} 770 950 0 0 {name=lffRroute0 lab=GATE}
N 770 850 770 810 {lab=PG}
C {lab_pin.sym} 770 810 0 0 {name=lffRroute1 lab=PG}
N 750 880 710 880 {lab=VSS}
C {lab_pin.sym} 710 880 0 0 {name=lffRroute2 lab=VSS}
T {Driver bias and tail mirror} -480 1025 0 0 0.42 0.42 {}
C {gf180mcu_fd_pr/pfet_03v3.sym} -390 1140 0 0 {name=ffbias model=pfet_03v3 spiceprefix=X W=50u L=2u nf=1 m=16 ad=9p as=9p pd=100.36u ps=100.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N -370 1170 -370 1200 {lab=NBI}
C {lab_pin.sym} -370 1200 0 0 {name=lffbias0 lab=NBI}
N -410 1140 -450 1140 {lab=PB}
C {lab_pin.sym} -450 1140 0 0 {name=lffbias1 lab=PB}
N -370 1110 -370 1080 {lab=BS}
C {lab_pin.sym} -370 1080 0 0 {name=lffbias2 lab=BS}
N -370 1140 -330 1140 {lab=VIN}
C {lab_pin.sym} -330 1140 0 1 {name=lffbias3 lab=VIN}
C {gf180mcu_fd_pr/pfet_03v3.sym} -100 1140 0 0 {name=ffmode model=pfet_03v3 spiceprefix=X W=50u L=0.5u nf=1 m=16 ad=9p as=9p pd=100.36u ps=100.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N -80 1170 -80 1200 {lab=BS}
C {lab_pin.sym} -80 1200 0 0 {name=lffmode0 lab=BS}
N -120 1140 -160 1140 {lab=SD}
C {lab_pin.sym} -160 1140 0 0 {name=lffmode1 lab=SD}
N -80 1110 -80 1080 {lab=VPFF}
C {lab_pin.sym} -80 1080 0 0 {name=lffmode2 lab=VPFF}
N -80 1140 -40 1140 {lab=VIN}
C {lab_pin.sym} -40 1140 0 1 {name=lffmode3 lab=VIN}
C {gf180mcu_fd_pr/nfet_03v3.sym} 190 1140 0 0 {name=ffref model=nfet_03v3 spiceprefix=X W=10u L=1u nf=1 m=1 ad=1.8p as=1.8p pd=20.36u ps=20.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 210 1110 210 1080 {lab=NBI}
C {lab_pin.sym} 210 1080 0 0 {name=lffref0 lab=NBI}
N 170 1140 130 1140 {lab=NBI}
C {lab_pin.sym} 130 1140 0 0 {name=lffref1 lab=NBI}
N 210 1170 210 1200 {lab=VSS}
C {lab_pin.sym} 210 1200 0 0 {name=lffref2 lab=VSS}
N 210 1140 250 1140 {lab=VSS}
C {lab_pin.sym} 250 1140 0 1 {name=lffref3 lab=VSS}
C {gf180mcu_fd_pr/nfet_03v3.sym} 480 1140 0 0 {name=fftail model=nfet_03v3 spiceprefix=X W=10u L=1u nf=1 m=4 ad=1.8p as=1.8p pd=20.36u ps=20.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 500 1110 500 1080 {lab=T}
C {lab_pin.sym} 500 1080 0 0 {name=lfftail0 lab=T}
N 460 1140 420 1140 {lab=NBI}
C {lab_pin.sym} 420 1140 0 0 {name=lfftail1 lab=NBI}
N 500 1170 500 1200 {lab=VSS}
C {lab_pin.sym} 500 1200 0 0 {name=lfftail2 lab=VSS}
N 500 1140 540 1140 {lab=VSS}
C {lab_pin.sym} 540 1140 0 1 {name=lfftail3 lab=VSS}
T {Delayed PGOOD enables the driver after startup} -480 1285 0 0 0.42 0.42 {}
C {gf180mcu_fd_pr/ppolyf_u_1k.sym} -390 1400 0 0 {name=seqRG model=ppolyf_u_1k spiceprefix=X W=1u L=995u m=1}
N -390 1430 -390 1470 {lab=PGOOD}
C {lab_pin.sym} -390 1470 0 0 {name=lseqRG0 lab=PGOOD}
N -390 1370 -390 1330 {lab=GD}
C {lab_pin.sym} -390 1330 0 0 {name=lseqRG1 lab=GD}
N -410 1400 -450 1400 {lab=VSS}
C {lab_pin.sym} -450 1400 0 0 {name=lseqRG2 lab=VSS}
C {gf180mcu_fd_pr/cap_mim_analog.sym} -100 1400 0 0 {name=seqCG model=cap_mim_2f0_m4m5_noshield spiceprefix=X W=100u L=100u m=1}
N -100 1370 -100 1335 {lab=GD}
C {lab_pin.sym} -100 1335 0 0 {name=lseqCG0 lab=GD}
N -100 1430 -100 1465 {lab=VSS}
C {lab_pin.sym} -100 1465 0 0 {name=lseqCG1 lab=VSS}
C {gf180mcu_fd_pr/pfet_03v3.sym} 190 1400 0 0 {name=seqpgp model=pfet_03v3 spiceprefix=X W=4u L=0.5u nf=1 m=1 ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 210 1430 210 1460 {lab=GN}
C {lab_pin.sym} 210 1460 0 0 {name=lseqpgp0 lab=GN}
N 170 1400 130 1400 {lab=GD}
C {lab_pin.sym} 130 1400 0 0 {name=lseqpgp1 lab=GD}
N 210 1370 210 1340 {lab=VIN}
C {lab_pin.sym} 210 1340 0 0 {name=lseqpgp2 lab=VIN}
N 210 1400 250 1400 {lab=VIN}
C {lab_pin.sym} 250 1400 0 1 {name=lseqpgp3 lab=VIN}
C {gf180mcu_fd_pr/nfet_03v3.sym} 480 1400 0 0 {name=seqpgn model=nfet_03v3 spiceprefix=X W=2u L=0.5u nf=1 m=1 ad=0.36p as=0.36p pd=4.36u ps=4.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 500 1370 500 1340 {lab=GN}
C {lab_pin.sym} 500 1340 0 0 {name=lseqpgn0 lab=GN}
N 460 1400 420 1400 {lab=GD}
C {lab_pin.sym} 420 1400 0 0 {name=lseqpgn1 lab=GD}
N 500 1430 500 1460 {lab=VSS}
C {lab_pin.sym} 500 1460 0 0 {name=lseqpgn2 lab=VSS}
N 500 1400 540 1400 {lab=VSS}
C {lab_pin.sym} 540 1400 0 1 {name=lseqpgn3 lab=VSS}
C {gf180mcu_fd_pr/pfet_03v3.sym} 770 1400 0 0 {name=seqen model=pfet_03v3 spiceprefix=X W=100u L=0.28u nf=1 m=1 ad=18p as=18p pd=200.36u ps=200.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 790 1430 790 1460 {lab=VPFF}
C {lab_pin.sym} 790 1460 0 0 {name=lseqen0 lab=VPFF}
N 750 1400 710 1400 {lab=GN}
C {lab_pin.sym} 710 1400 0 0 {name=lseqen1 lab=GN}
N 790 1370 790 1340 {lab=VIN}
C {lab_pin.sym} 790 1340 0 0 {name=lseqen2 lab=VIN}
N 790 1400 830 1400 {lab=VIN}
C {lab_pin.sym} 830 1400 0 1 {name=lseqen3 lab=VIN}
C {gf180mcu_fd_pr/pfet_03v3.sym} 1060 1400 0 0 {name=seqbp model=pfet_03v3 spiceprefix=X W=10.0u L=0.28u nf=1 m=1 ad=1.8p as=1.8p pd=20.36u ps=20.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1080 1430 1080 1460 {lab=PG}
C {lab_pin.sym} 1080 1460 0 0 {name=lseqbp0 lab=PG}
N 1040 1400 1000 1400 {lab=GD}
C {lab_pin.sym} 1000 1400 0 0 {name=lseqbp1 lab=GD}
N 1080 1370 1080 1340 {lab=GATE}
C {lab_pin.sym} 1080 1340 0 0 {name=lseqbp2 lab=GATE}
N 1080 1400 1120 1400 {lab=VIN}
C {lab_pin.sym} 1120 1400 0 1 {name=lseqbp3 lab=VIN}
T {Standby: ramp bias and bypass the driver} -480 1545 0 0 0.42 0.42 {}
C {gf180mcu_fd_pr/pfet_03v3.sym} -390 1660 0 0 {name=seqip model=pfet_03v3 spiceprefix=X W=4u L=0.5u nf=1 m=1 ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N -370 1690 -370 1720 {lab=SBR}
C {lab_pin.sym} -370 1720 0 0 {name=lseqip0 lab=SBR}
N -410 1660 -450 1660 {lab=STBY}
C {lab_pin.sym} -450 1660 0 0 {name=lseqip1 lab=STBY}
N -370 1630 -370 1600 {lab=VIN}
C {lab_pin.sym} -370 1600 0 0 {name=lseqip2 lab=VIN}
N -370 1660 -330 1660 {lab=VIN}
C {lab_pin.sym} -330 1660 0 1 {name=lseqip3 lab=VIN}
C {gf180mcu_fd_pr/nfet_03v3.sym} -100 1660 0 0 {name=seqin model=nfet_03v3 spiceprefix=X W=2u L=0.5u nf=1 m=1 ad=0.36p as=0.36p pd=4.36u ps=4.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N -80 1630 -80 1600 {lab=SB}
C {lab_pin.sym} -80 1600 0 0 {name=lseqin0 lab=SB}
N -120 1660 -160 1660 {lab=STBY}
C {lab_pin.sym} -160 1660 0 0 {name=lseqin1 lab=STBY}
N -80 1690 -80 1720 {lab=VSS}
C {lab_pin.sym} -80 1720 0 0 {name=lseqin2 lab=VSS}
N -80 1660 -40 1660 {lab=VSS}
C {lab_pin.sym} -40 1660 0 1 {name=lseqin3 lab=VSS}
C {gf180mcu_fd_pr/pfet_03v3.sym} 190 1660 0 0 {name=seqbs model=pfet_03v3 spiceprefix=X W=10.0u L=0.28u nf=1 m=1 ad=1.8p as=1.8p pd=20.36u ps=20.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 210 1690 210 1720 {lab=PG}
C {lab_pin.sym} 210 1720 0 0 {name=lseqbs0 lab=PG}
N 170 1660 130 1660 {lab=SB}
C {lab_pin.sym} 130 1660 0 0 {name=lseqbs1 lab=SB}
N 210 1630 210 1600 {lab=GATE}
C {lab_pin.sym} 210 1600 0 0 {name=lseqbs2 lab=GATE}
N 210 1660 250 1660 {lab=VIN}
C {lab_pin.sym} 250 1660 0 1 {name=lseqbs3 lab=VIN}
C {gf180mcu_fd_pr/ppolyf_u_1k.sym} 480 1660 0 0 {name=seqRsb model=ppolyf_u_1k spiceprefix=X W=1u L=995u m=1}
N 480 1690 480 1730 {lab=SBR}
C {lab_pin.sym} 480 1730 0 0 {name=lseqRsb0 lab=SBR}
N 480 1630 480 1590 {lab=SB}
C {lab_pin.sym} 480 1590 0 0 {name=lseqRsb1 lab=SB}
N 460 1660 420 1660 {lab=VSS}
C {lab_pin.sym} 420 1660 0 0 {name=lseqRsb2 lab=VSS}
C {gf180mcu_fd_pr/cap_mim_analog.sym} 770 1660 0 0 {name=seqCsb model=cap_mim_2f0_m4m5_noshield spiceprefix=X W=31.623u L=31.623u m=1}
N 770 1630 770 1595 {lab=SB}
C {lab_pin.sym} 770 1595 0 0 {name=lseqCsb0 lab=SB}
N 770 1690 770 1725 {lab=VSS}
C {lab_pin.sym} 770 1725 0 0 {name=lseqCsb1 lab=VSS}
T {Standby bias ramp} -480 1805 0 0 0.42 0.42 {}
C {gf180mcu_fd_pr/ppolyf_u_1k.sym} -390 1920 0 0 {name=seqRst model=ppolyf_u_1k spiceprefix=X W=1u L=995u m=1}
N -390 1950 -390 1990 {lab=STBY}
C {lab_pin.sym} -390 1990 0 0 {name=lseqRst0 lab=STBY}
N -390 1890 -390 1850 {lab=SD}
C {lab_pin.sym} -390 1850 0 0 {name=lseqRst1 lab=SD}
N -410 1920 -450 1920 {lab=VSS}
C {lab_pin.sym} -450 1920 0 0 {name=lseqRst2 lab=VSS}
C {gf180mcu_fd_pr/cap_mim_analog.sym} -100 1920 0 0 {name=seqCst model=cap_mim_2f0_m4m5_noshield spiceprefix=X W=44.721u L=44.721u m=1}
N -100 1890 -100 1855 {lab=SD}
C {lab_pin.sym} -100 1855 0 0 {name=lseqCst0 lab=SD}
N -100 1950 -100 1985 {lab=VSS}
C {lab_pin.sym} -100 1985 0 0 {name=lseqCst1 lab=VSS}
C {gf180mcu_fd_pr/pfet_03v3.sym} 190 1920 0 0 {name=seqasym model=pfet_03v3 spiceprefix=X W=4u L=0.5u nf=1 m=1 ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 170 1920 150 1920 {lab=SD}
N 150 1920 150 1970 {lab=SD}
N 150 1970 210 1970 {lab=SD}
N 210 1950 210 1970 {lab=SD}
C {lab_pin.sym} 150 1970 0 0 {name=lseqasym0 lab=SD}
N 210 1890 210 1860 {lab=STBY}
C {lab_pin.sym} 210 1860 0 0 {name=lseqasym2 lab=STBY}
N 210 1920 250 1920 {lab=VIN}
C {lab_pin.sym} 250 1920 0 1 {name=lseqasym3 lab=VIN}
