# Third-party components and sources

This file records provenance, not blanket redistribution permission.

- **EasyEDA Pro and its embedded library records:** the historical native archive includes user/system/vendor symbols and footprints. The original native project is distributed as a design archive under its project-authored design license; embedded library records retain their applicable rights. This repository does not grant new rights to standalone library records. See https://prodocs.easyeda.com/en/schematic/side-panel-bottom-library/.
- **KiCad:** revised hardware uses KiCad native editable files. The improved board side-entry JST footprint (hardware/improved/imu_uwb.pretty/JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal.kicad_mod) derives from the KiCad 7 Connector_JST library; the mechanical pad identifiers are modified to 3/4. Copyright KiCad library contributors; [CC BY-SA 4.0 license text](LICENSES/CC-BY-SA-4.0.txt) and [KiCad exception](https://www.kicad.org/libraries/license/). All reused libraries retain their applicable library terms. Any footprints converted from historical libraries have separate provenance from project-authored routing.
- **SparkFun BNO08x Arduino Library 1.0.6:** declared as a dependency in PlatformIO, not vendored here, https://github.com/sparkfun/SparkFun_BNO08x_Arduino_Library/blob/main/LICENSE.md. The hardware breakout design has a separate CC BY-SA 4.0 license; no SparkFun PCB source included knowingly.
- **Espressif Arduino core 2.0.17:** build dependency; https://github.com/espressif/arduino-esp32 under its own licenses. Do not redistribute compiled images unless constituent notices and source availability obligations are addressed.
- **Qorvo/CEVA/Seeed/JST and other manufacturers:** datasheet links, part numbers, pins and mechanical dimensions are used for engineering verification. Supplier 3D models are not assumed to be freely relicensable. Related trademarks belong to their owners.
- **UMotion and kk9six/dw3000:** external reference repos, not included as board firmware. Their own rights and third-party notices apply.
- **GooseBumpsEdgeV2 v13 rail CAD:** The improved enclosure includes two user-project-derived STEP profiles extracted via Goosebumps Aurora. Only rigid transforms and attachment geometry are applied. The project-authorized derived geometry is included under CERN-OHL-P-2.0; original authorship and source attribution remain with the GooseBumpsEdge project.
- **Apple Watch band compatibility:** describe physical compatibility with the tested size/interface without suggesting Apple endorsement, official connector certification or blanket compatibility; do not use Apple logos.

The project licenses do not relicense third-party files or imply endorsement.
