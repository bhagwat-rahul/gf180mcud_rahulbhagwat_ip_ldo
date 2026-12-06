v {xschem version=3.4.8RC file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {Slot 17: PGOOD drives dig_out[0]. Each unused output has its own M3 tie to VSS.} 0 -100 0 0 0.4 0.4 {}
C {ldo_top.sym} 250 0 0 0 {name=XCORE}
C {iopin.sym} 100 0 0 0 {name=p0 lab=VIN}
C {iopin.sym} 100 30 0 0 {name=p1 lab=VSS}
C {iopin.sym} 100 60 0 0 {name=p2 lab=VREF}
C {iopin.sym} 100 90 0 0 {name=p3 lab=IBIAS}
C {iopin.sym} 100 120 0 0 {name=p4 lab=EN}
C {iopin.sym} 100 150 0 0 {name=p5 lab=STBY}
C {iopin.sym} 100 180 0 0 {name=p6 lab=LDENB}
C {iopin.sym} 400 120 0 1 {name=p7 lab=VOUT}
C {iopin.sym} 400 150 0 1 {name=p8 lab=PGOOD}
C {opin.sym} 620 40 0 0 {name=p9 lab=dig_out[1:11]}
C {gf180mcu_fd_pr/rm3.sym} 620 70 0 0 {name=RTIE[1:11] W=0.28u L=0.50u model=rm3 spiceprefix=X m=1}
C {lab_pin.sym} 620 100 0 0 {name=l0 lab=VSS}
C {ipin.sym} 400 190 0 0 {name=pSel0 lab=LSEL0}
C {ipin.sym} 400 220 0 0 {name=pSel1 lab=LSEL1}
C {ipin.sym} 400 250 0 0 {name=pSel2 lab=LSEL2}
C {ipin.sym} 400 280 0 0 {name=pSel3 lab=LSEL3}
