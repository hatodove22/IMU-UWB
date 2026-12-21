# Improved IMU-UWB prototype (December 2026)

This design updates the original July 2025 board. It is a prototype design, not a fabricated or validated board. The 40 x 30 mm notched PCB, XIAO ESP32-S3 Plus, BNO086, DWM3000, legacy GPIO mapping and electrical net topology are preserved. Native CAD file names retain their original internal revision identifier for matching manufacturing exports and verification records.

## Electrical improvements

- Dual back-to-back AO3401A P-channel FETs disconnect the battery in both directions; the original SSAJ120100 switch drives the common gate rather than carrying the load. Its rating is 10mA max at 5V, 50uA minimum at 3V. The 33k pullup and 1k series resistor produce approximately 88uA switch load at 3V; transient current bounded by 4.2mA from a 4.2V cell. At the specified Rds(on) max of 85mohm per FET at -2.5V, two devices give approximately 85mV and 42.5mW total at 0.5A; measure under actual conditions. Battery connector CN1 pin 1 GND, pin 2 VBAT_RAW: use a keyed, protected 1S LiPo with verified polarity. This is not reverse-polarity protection.
- Switch OFF isolates battery; USB may still power the board. USB charging requires switch ON. Mark this explicitly on enclosure/instructions. Inspect battery polarity and charge behavior before use.
- Supply bypass added near both sensor modules (100nF and 10uF). DWM3000 datasheet typical RX 50/55mA and TX 40/45mA for CH5/9; these are not peak limits. Validate XIAO rail headroom, transient voltage and thermal behavior with simultaneous sensor/radio operation; module current budget is not hardware-validated.
- BNO086 SPI mode PS0/PS1 pulled high with 10k; assert correct mode before reset/initial INT sequence. IMU CS is on ESP GPIO3, so it has no additional strap-affecting pullup. Firmware must initialize CS high. Existing IMU reset and boot pullups, capacitor and external crystal retained; ENV I2C pullups 2.2k.
- UWB CS pullup 10k; IRQ pulldown 100k; RSTn must be open drain (never driven high), EXTON input and WAKE output. LED resistors 3.3k limit the approximate current to 0.55mA (3.6V rail, 1.8V LED Vf), below 0.8mA typical GPIO drive; verify brightness.

## Mechanical and PCB improvements
- Replaced the top-entry battery connector with the genuine JST S2B-PH-SM4-TB(LF)(SN) side-entry connector, JLCPCB C295747 (Extended, SMT Economic and Standard; 5.5 mm high above PCB, 7.9 mm wide, nominal 2 A). Pin 1 remains GND, pin 2 cell positive, now left/right respectively when viewed from top with mating opening down. Verify actual LiPo cable polarity; use protected 1S LiPo. Top-down board center x9.779, y25.0 mm, mating opening toward y=29.4 mm.
- Q1 x3.4 y21.5, Q2 x16.2 y22.0, R17 x14.8 y27.8 (90 degrees); C11 at x25.25 y19.9; the layout separates C11/R13 and Q1/switch bodies. The 38 nominal F.Fab body outlines/large-module bounding rectangles were checked pairwise; 0 overlaps; minimum nominal gap 0.239 mm (C11/R14). This is not tolerance analysis or an assembled prototype.
- Four layers; In1 remains ground reference, In2 includes short local control/power traces with surrounding ground pour, top and bottom ground pours. DWM antenna remains above front notch with all-layer keepout. XIAO external 2.4 GHz FPC antenna may attach outside polymer case, with UWB interference accepted as a design trade-off; actual RF performance and exposure/compliance remain untested.
- Case must provide a cable recess past the mating opening, cable bend radius and accessible connector insertion/removal before PCB is installed. Horizontal cable routing reduces top cover height but increases local edge projection. PCB design and case are separate candidates; confirm actual mating hardware.

## Functional schematic
Native KiCad five pages: the top-level architecture (graphical arrows), battery switching, XIAO interface, UWB support, BNO IMU support. Global labels preserve electrical inter-sheet connectivity. Explicit circuit wires for power switch/gate feedback, LED chains, capacitors, and crystal loads; direction and GPIO labels distinguish SPI buses. PWR_FLAG symbols on external power rails; ERC not run (KiCad 7 CLI lacks it).

## Design verification
- native DRC: 0 violations, 0 unconnected, 0 footprint errors; no rule exclusions. Clearance 0.13 mm (dense LGA), minimum track 0.15 mm, via diameter 0.5 mm minimum, annular ring 0.1 mm, hole 0.3 mm, hole clearance 0.2 mm, hole-to-hole 0.25 mm, copper edge 0.25 mm.
- Independent native XML connectivity and PCB mapping: 133 unique connected reference/pad entries exact, no conflicting duplicate-pad nets, all 38 footprint IDs exact; 38 footprints, 177 pads, 473 tracks, 45 vias, 14 GND vias. Body review used source-derived F.Fab and module boundaries; 3D actual part tolerance remains unverified.
- BOM and CPL are candidates only. U6/U7 manual assembly. BNO086 C5264422 was listed zero stock, Standard Only, X-ray; preorder needed. JLC actual rotation, availability, pad/land-pattern and polarity review before manufacture. Connector source: https://www.jst-mfg.com/product/pdf/eng/ePH.pdf and https://jlcpcb.com/partdetail/JST-S2B_PH_SM4_TB_LF_SN/C295747. Right-angle JST footprint derived from KiCad 7 standard Connector_JST library (KiCad library license CC BY-SA 4.0 with exception; see https://www.kicad.org/libraries/license/), mechanical-pad identifiers changed to unique 3/4.
- The improved board has not been powered or RF tested. Do not infer electrical safety, functioning firmware, battery charging, RF range or regulatory approval from DRC.
- Use the supplied `fabrication_R2_final/` outputs with this PCB.

## Power operation
Switch OFF disconnects battery in both directions; USB may still power the board. Charging requires switch ON. Battery polarity and protection, 3V3 rail headroom with simultaneous radio/sensors, gate switching, charge and thermal behavior require prototype validation. RSTn must be open drain; never drive high.

## References

- Qorvo DWM3000 data sheet: https://www.mouser.com/datasheet/3/1081/1/DWM3000_Data_Sheet.pdf
- CEVA BNO080/085 family data sheet: https://www.ceva-ip.com/wp-content/uploads/BNO080_085-Datasheet.pdf
- Seeed XIAO ESP32-S3: https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/
- Seeed XIAO ESP32-S3 Plus schematic: https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32S3/res/XIAO_ESP32S3_Plus_V1.1_SCH_260115.pdf
- Alps Alpine SSAJ120100: https://tech.alpsalpine.com/j/products/detail/SSAJ120100/
- AO3401A: https://www.aosmd.com/res/datasheets/AO3401A.pdf
- JLC BNO086: https://jlcpcb.com/partdetail/CEVA_TECHNOLOGIES_INC-BNO086/C5264422
