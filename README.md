# IMU–UWB Wearable Sensor Node

**Open-source research hardware • Original July 2025 design and an improved wearable prototype.**

A compact wearable sensor node integrating inertial sensing and inter-node UWB ranging for motion research. The original July 2025 design combines the Seeed Studio XIAO ESP32-S3 Plus microcontroller, CEVA BNO086 IMU and Qorvo DWM3000 radio module on a compact stepped carrier board. The two sensors use separate SPI interfaces.

## Original hardware · July 2025

The historical design is the reference release. The editable EasyEDA Pro project is preserved as exported on **2025-07-22**. The archive is provided for design inspection and reproduction planning; the archived component-library defaults, assembly files, and hardware operation must be validated before manufacturing. No claim is made that the board reproduces the performance of any published system. **Known issue:** the original battery-path slide switch is rated 10 mA; this historical board is not an order-ready design. See the [original revision notes](hardware/2025-07/README.md) and the improved power circuit.

| Resource | Link |
|---|---|
| Original native EasyEDA Pro design | [2025-07 hardware](hardware/2025-07/) |
| Pin map | [Legacy pin map](hardware/2025-07/legacy_pinmap.csv) |
| Parts audit | [BOM audit](hardware/2025-07/legacy_bom_audit.csv) (not an orderable BOM) |
| Original enclosure design (separate August 2025 revision) | [STEP source](enclosure/2025-08/) |

## Improved prototype (December 2026)

![External antenna and band rail](assets/improved_FPC_case_hero.png)

The improved design retains the 40 × 30 mm stepped PCB envelope and the processor, IMU and UWB module placement. It adds a battery isolation circuit, improved IMU/UWB support circuits, a side-entry JST PH battery connector, local rerouting, and a five-sheet functional schematic (overview, power, host, UWB, IMU). Open the [Editable hardware and manufacturing candidate](hardware/improved/) or [schematic PDF](hardware/improved/R2_schematic.pdf). The enclosure uses the actual GooseBumpsEdgeV2 v13 slide-rail geometry and accommodates the exterior adhesive FPC antenna, protected side cable loop and internal protected 350 mAh LiPo. See the [enclosure source, assembly guide and printable parts](enclosure/improved/).

![Improved PCB layout](assets/improved_top_view.png)

The improved design is a CAD-validated prototype candidate: native PCB DRC reported zero violations, zero unconnected pads and zero footprint errors; 133 connected reference/pad keys match its exported schematic netlist. The enclosure's dimensional checks use the final board layout and inherited rail channel; actual band latch/fit, real cable routing, battery, antenna coexistence, charging and operation remain untested. Keep the improved board and case paired. The FPC-to-DWM3000 nominal box separation is about 8.4 mm with only 6.5 mm lateral spacing, so free-space and body-worn RF tests remain important. The design intentionally preserves a slim profile rather than claiming ideal isolation.

## Reproducing and validating

1. Choose a hardware revision and use only its matching manufacturing files and pin map. Open native source in the stated CAD version; run ERC/DRC and inspect exported fabrication files independently before ordering.
2. Confirm the module variants, exact part values, assembly polarity and compatible protected single-cell LiPo. Do not substitute a similarly labelled XIAO or UWB module without checking pinout and footprint.
3. Select the matching enclosure revision. Validate battery clearance, USB and switch access, strap retention and RF keep-out with the actual assembly.
4. Start with the [board-specific USB diagnostic firmware](firmware/bringup/). The historical public UMotion ranging code is for Makerfabs hardware and is not a tested binary for this board.
5. Record the actual board and firmware revision, acquisition rate, data validity, coordinate/unit convention and measurement conditions. See [validation plan](docs/validation_plan.md).

The current project is a research hardware design, not a certified commercial wearable. Radio operating authorization and battery safety must be verified for the actual assembly and region; do not assume modular approval covers the final device.

## Related research

[UMotion (CVPR 2025)](https://openaccess.thecvf.com/content/CVPR2025/html/Liu_UMotion_Uncertainty-driven_Human_Motion_Estimation_from_Inertial_and_Ultra-wideband_Units_CVPR_2025_paper.html) concerns motion estimation using IMU and UWB constraints. Its [pose-estimation code](https://github.com/kk9six/umotion) and [Makerfabs-based ranging code](https://github.com/kk9six/dw3000) are separate resources. This July 2025 PCB archive and its follow-up revision are not claimed to have been used in that paper. Please cite the related paper where relevant using [the BibTeX citation](CITATION.bib).

## License and attribution

Project-authored hardware and mechanical CAD are licensed under [CERN-OHL-P-2.0](LICENSE), the diagnostic firmware under [MIT](LICENSES/MIT.txt), and original documentation under [CC BY 4.0](LICENSES/CC-BY-4.0.txt). See the [license mapping and attribution](LICENSING.md) and [third-party notices](THIRD_PARTY_NOTICES.md). Third-party content retains its applicable rights and licenses.
