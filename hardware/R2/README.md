# IMU-UWB R2 engineering candidate

R2 is an improved derivative of the July 2025 legacy board and R1. It is not a fabricated or validated hardware revision. The 40 x 30 mm notched PCB, XIAO ESP32-S3 Plus, BNO086, DWM3000, legacy GPIO mapping and electrical net topology are preserved. See R1 engineering notes for the power-switch, decoupling, interface and LED electrical rationale.

## Mechanical and PCB improvements
- Replaced the top-entry battery connector with the genuine JST S2B-PH-SM4-TB(LF)(SN) side-entry connector, JLCPCB C295747 (Extended, SMT Economic and Standard; 5.5 mm high above PCB, 7.9 mm wide, nominal 2 A). Pin 1 remains GND, pin 2 cell positive, now left/right respectively when viewed from top with mating opening down. Verify actual LiPo cable polarity; use protected 1S LiPo. Top-down board center x9.779, y25.0 mm, mating opening toward y=29.4 mm.
- Q1 x3.4 y21.5, Q2 x16.2 y22.0, R17 x14.8 y27.8 (90 degrees); C11 shifted x25.25 y19.9 to resolve C11/R13 same-net pad/body overlap in R1. Q1 also moved to eliminate overlap with switch body. The 38 nominal F.Fab body outlines/large-module bounding rectangles were checked pairwise; 0 overlaps; minimum nominal gap 0.239 mm (C11/R14). This is not tolerance analysis or an assembled prototype.
- Four layers; In1 remains ground reference, In2 includes short local control/power traces with surrounding ground pour, top and bottom ground pours. Route widths and DRC constraints unchanged from R1. DWM antenna remains above front notch with all-layer keepout. XIAO external 2.4 GHz FPC antenna may attach outside polymer case, with UWB interference accepted as a design trade-off; actual RF performance and exposure/compliance remain untested.
- Case must provide a cable recess past the mating opening, cable bend radius and accessible connector insertion/removal before PCB is installed. Horizontal cable routing reduces top cover height but increases local edge projection. PCB design and case are separate candidates; confirm actual mating hardware.

## Functional schematic
Native KiCad five pages: the top-level architecture (graphical arrows), battery switching, XIAO interface, UWB support, BNO IMU support. Global labels preserve electrical inter-sheet connectivity. Explicit circuit wires for power switch/gate feedback, LED chains, capacitors, and crystal loads; direction and GPIO labels distinguish SPI buses. PWR_FLAG symbols on external power rails; ERC not run (KiCad 7 CLI lacks it).

## Design verification
- native DRC: 0 violations, 0 unconnected, 0 footprint errors; no rule exclusions. Same clearance 0.13 mm (dense LGA), minimum track 0.15 mm, via diameter 0.5 mm minimum, annular ring 0.1 mm, hole 0.3 mm, hole clearance 0.2 mm, hole-to-hole 0.25 mm, copper edge 0.25 mm as R1.
- Independent native XML connectivity and PCB mapping: 133 unique connected reference/pad entries exact, no conflicting duplicate-pad nets, all 38 footprint IDs exact; 38 footprints, 177 pads, 473 tracks, 45 vias, 14 GND vias. Body review used source-derived F.Fab and module boundaries; 3D actual part tolerance remains unverified.
- BOM and CPL are candidates only. U6/U7 manual assembly. BNO086 C5264422 was listed zero stock, Standard Only, X-ray; preorder needed. JLC actual rotation, availability, pad/land-pattern and polarity review before manufacture. Connector source: https://www.jst-mfg.com/product/pdf/eng/ePH.pdf and https://jlcpcb.com/partdetail/JST-S2B_PH_SM4_TB_LF_SN/C295747. Right-angle JST footprint derived from KiCad 7 standard Connector_JST library (KiCad library license CC BY-SA 4.0 with exception; see https://www.kicad.org/libraries/license/), mechanical-pad identifiers changed to unique 3/4.
- R2 has not been powered or RF tested. Do not infer electrical safety, functioning firmware, battery charging, RF range or regulatory approval from DRC.
- Use only fabrication_R2_final/; any earlier R2 fabrication_candidate/ is obsolete.

## Power operation
Switch OFF disconnects battery in both directions; USB may still power the board. Charging requires switch ON. Battery polarity and protection, 3V3 rail headroom with simultaneous radio/sensors, gate switching, charge and thermal behavior require prototype validation. RSTn must be open drain; never drive high.
