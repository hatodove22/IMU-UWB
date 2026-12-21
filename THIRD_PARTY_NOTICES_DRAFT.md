# Third-party components and sources (draft)

This file records provenance, not blanket redistribution permission.

- **EasyEDA Pro and its embedded library records:** the historical native archive includes user/system/vendor symbols and footprints. Only the intended revision should be shared after confirming library redistribution rights; verify origin of each embedded record and remove unrelated assets with a separate, tested export if needed. See https://prodocs.easyeda.com/en/schematic/side-panel-bottom-library/.
- **KiCad:** revised hardware uses KiCad native editable files. Any reused KiCad libraries retain their applicable library terms. Any footprints converted from historical libraries have separate provenance from project-authored routing.
- **SparkFun BNO08x Arduino Library 1.0.6:** declared as a dependency in PlatformIO, not vendored here, https://github.com/sparkfun/SparkFun_BNO08x_Arduino_Library/blob/main/LICENSE.md. The hardware breakout design has a separate CC BY-SA 4.0 license; no SparkFun PCB source included knowingly.
- **Espressif Arduino core 2.0.17:** build dependency; https://github.com/espressif/arduino-esp32 under its own licenses. Do not redistribute compiled images unless constituent notices and source availability obligations are addressed.
- **Qorvo/CEVA/Seeed/JST and other manufacturers:** datasheet links, part numbers, pins and mechanical dimensions are used for engineering verification. Supplier 3D models are not assumed to be freely relicensable. Related trademarks belong to their owners.
- **UMotion and kk9six/dw3000:** external reference repos, not included as board firmware. Their own rights and third-party notices apply.
- **GooseBumpsEdgeV2 v13 rail CAD:** The R2 enclosure includes two user-project-derived STEP profiles extracted via Goosebumps Aurora. Only rigid transforms and attachment geometry are applied; the source/author and institutional redistribution rights must be confirmed before release. This private candidate does not grant a license for that geometry.
- **Apple Watch band compatibility:** describe physical compatibility with the tested size/interface without suggesting Apple endorsement, official connector certification or blanket compatibility; do not use Apple logos.

Finalize scope and notices after project contributors and institutional IP owners approve the specific release inventory.
