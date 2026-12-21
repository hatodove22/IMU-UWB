# IMU-UWB R1 engineering candidate

R1 redraw based on the 2025-07-22 EasyEDA archive. It is distinct from the legacy prototype, with no physical prototype or fabrication/assembly order for R1. The XIAO ESP32-S3 Plus, BNO086, DWM3000, 40 x 30 mm notched PCB, legacy GPIO mapping and main component positions are retained. The module antenna extends beyond the front notch.

## Changes

- Dual back-to-back AO3401A P-channel FETs disconnect the battery in both directions; the original SSAJ120100 switch drives the common gate rather than carrying the load. Its rating is 10mA max at 5V, 50uA minimum at 3V. The 33k pullup and 1k series resistor produce approximately 88uA switch load at 3V; transient current bounded by 4.2mA from a 4.2V cell. At the specified Rds(on) max of 85mohm per FET at -2.5V, two devices give approximately 85mV and 42.5mW total at 0.5A; measure under actual conditions. Battery connector CN1 pin 1 GND, pin 2 VBAT_RAW: use a keyed, protected 1S LiPo with verified polarity. This is not reverse-polarity protection.
- Switch OFF isolates battery; USB may still power the board. USB charging requires switch ON. Mark this explicitly on enclosure/instructions. Inspect battery polarity and charge behavior before use.
- Supply bypass added near both sensor modules (100nF and 10uF). DWM3000 datasheet typical RX 50/55mA and TX 40/45mA for CH5/9; these are not peak limits. Validate XIAO rail headroom, transient voltage and thermal behavior with simultaneous sensor/radio operation; module current budget is not hardware-validated.
- BNO086 SPI mode PS0/PS1 pulled high with 10k; assert correct mode before reset/initial INT sequence. IMU CS is on ESP GPIO3, so it has no additional strap-affecting pullup. Firmware must initialize CS high. Existing IMU reset and boot pullups, capacitor and external crystal retained; ENV I2C pullups 2.2k.
- UWB CS pullup 10k; IRQ pulldown 100k; RSTn must be open drain (never driven high), EXTON input and WAKE output. LED resistors 3.3k limit the approximate current to 0.55mA (3.6V rail, 1.8V LED Vf), below 0.8mA typical GPIO drive; verify brightness.
- Four copper layers, two inner GND planes, top and bottom GND pours and stitching vias. All-layer copper keepout at front antenna/notch; original module overhang preserved. Ideal lateral antenna clearance is not achieved beside XIAO in this compact envelope. Actual in-case RF performance, wearable compliance and optimum antenna routing are unverified; keep metal and battery away from radiator.

## Verification and production limits

- KiCad 7 native PCB DRC: 0 violations, 0 unconnected pads, 0 footprint errors. No rule exceptions/exclusions. 0.13mm min clearance (chosen for compact LGA from initial routing constraints), 0.15mm min track, 0.5mm minimum via diameter, 0.1mm annular ring, 0.3mm drill, 0.25mm copper-to-edge, 0.2mm hole clearance, 0.25mm hole-to-hole. Actual signal traces 0.17mm, 3V3 traces 0.25mm, battery 0.4mm, vias 0.6/0.3mm. Four-layer capability to be checked in selected factory order.
- Native schematic XML netlist and native physical board net mapping: 133 unique connected ref-pad keys, exact agreement; 38 footprints, 177 physical pads, 483 traces, 35 vias (13 GND). No conflicting same-number duplicate pads. Native schematic ERC not run (installed KiCad 7 CLI lacks ERC); do not interpret connectivity comparison as ERC or electrical validation.
- Fabrication candidate consists of native Gerber layers and PTH/NPTH drill exports. Candidate BOM and CPL include 38 parts, of which 36 may be listed in JLC assembly file. XIAO and DWM modules are manual assembly; verify mechanical soldering, and JLC preview rotation/polarity on every assembled part. Check all custom footprint land patterns versus the actual parts and manufacturer dimensions before ordering. Do not infer mass assembly readiness from DRC. The DWM1000-named legacy footprint is retained for DWM3000 pin-compatible module, subject to package dimensional review.
- BNO086 JLC C5264422 listed 0 stock on 2026-12-21, Standard Only, X-ray required; preorder sourcing needed. Other candidate LCSC part codes matched to MPN but price and availability vary. Production BOM needs fresh vendor confirmation.
- R1_top_view.png is native routing with simplified component bodies/custom pad bounding boxes, not an assembled-board photo or a 3D clearance model.

## References

- Qorvo DWM3000 data sheet: https://www.mouser.com/datasheet/3/1081/1/DWM3000_Data_Sheet.pdf
- CEVA BNO080/085 family data sheet: https://www.ceva-ip.com/wp-content/uploads/BNO080_085-Datasheet.pdf
- Seeed XIAO ESP32-S3: https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/
- Seeed XIAO ESP32-S3 Plus schematic: https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32S3/res/XIAO_ESP32S3_Plus_V1.1_SCH_260115.pdf
- Alps Alpine SSAJ120100: https://tech.alpsalpine.com/j/products/detail/SSAJ120100/
- AO3401A: https://www.aosmd.com/res/datasheets/AO3401A.pdf
- JLC BNO086: https://jlcpcb.com/partdetail/CEVA_TECHNOLOGIES_INC-BNO086/C5264422
