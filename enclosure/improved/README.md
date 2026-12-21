# IMU / UWB wearable enclosure — prototype design

![Case only](case_only.png)

The improved enclosure integrates the actual GooseBumpsEdgeV2 v13 slide-band rail geometry that was used in the earlier Goosebumps Aurora design. The antenna is adhered to the **external lid surface**, not to the wrist strap. The horizontal JST battery connector eliminates the former top protrusion.

## Reproduce and fabricate

- `design_enclosure_R2.py` is the OCP parametric CAD generator. It directly reads `reference/rail_-1.step` and `reference/rail_1.step`, extracted from the preceding GooseBumpsEdgeV2 v13 design and reused in Aurora. They undergo rigid rotation/translation only, no scaling. These project-authorized dependencies are included under CERN-OHL-P-2.0; see [license mapping](../../LICENSING.md) and [third-party notices](../../THIRD_PARTY_NOTICES.md).
- Run `python design_enclosure_R2.py` in a Python environment with OCP. It produces independent case solids without any historic PCB or vendor library geometry.
- Recommended parts: `base_tray_v13_rails`, `battery_divider`, `cover_side_entry_FPC_top` (PA12 / SLS or mechanically tested PETG) and `coax_side_guard_TPU`. All supplied as STEP + STL. `case_assembly_only.step` contains these case parts only; no vendor model.
- `cover_vertical_JST_FPC_top` and its matching raised guard are compatibility alternatives only; not the recommended side-entry version.
- `reference_rail_*_positioned` are traceable inspection pieces, not separately installed parts.
- `case_only.png`, `FPC_case_hero.png`, `cable_guard_removed.png`, `FPC_top.png`, `V13_rail_reference.png`, `rail_integration.png`: case-owned CAD and nominal antenna/cable drawing only. Other PCBA/exploded renderings and legacy reference assembly remain internal because they include old vendor component models.
- `geometry_checks.json`, `stl_mesh_checks.json`, `coax_route.json`, `coax_clearance_checks.json`: nominal CAD check results, not performance certification.
- `render_R2.py`: case-only views are reproducible without a legacy vendor model; for optional component-clearance checks, optionally supply original assembly with `--reference-step` and current PCB data with `--board-data`.
- Released as source hardware; no ordering, physical validation or RF certification has taken place.

## Assembly

1. Trial-fit the actual Apple Watch band in each inherited slide rail. CAD comparison preserves the primary connected channel and 15 mm end approach regions. The rail is fused to the case base at the back outside the channel, rather than using the earlier screw clamp. The real latch, insertion clearance, pull/twist strength and fatigue are **not yet tested**. Prefer PA12 and nylon fasteners; reject brittle prints and metal bands near the UWB antenna.
2. Fit the protected PKCELL LP552035 350 mAh cell (max 37 × 20.3 × 5.8 mm envelope). Confirm real cell size, plug polarity by meter, cable route and safe uncompressed storage. Cell limit 350 mA charge, 525 mA continuous discharge; verify actual current and temperature before wear.
3. Install divider. The improved PCB uses JST S2B-PH-SM4-TB (LF)(SN), at x9.779 y25.0 PCB top-down coordinates, mating toward board lower edge, max body height5.5 mm. Connect battery plug first, lower board+connector into the tray together. The small local front extension allows the assumed mated plug box and wire bend. Actual PHR-2 harness/overmold dimensions require confirmation. USB opening includes a roof, actual USB plug barrel fit to confirm.
4. Pass the I-PEX1 plug of the Seeed A-02 FPC through the rectangular lid-side opening before peeling its adhesive liner. Press the plug vertically onto XIAO U.FL, install small strain relief without compressing coax, and check the lid can be raised without pulling the connector. Adhere the FPC to the left half of the lid; 37.4±0.2 × 17.5±0.2mm, 65±2mm cable, Ø1.13±0.1mm, solder joint max1.8mm. Use nonconductive removable over-tape to protect cable and feed. The side-turn radius is nominally 5 mm. The cable path length is an approximate 51.2 mm, leaving about 13.8 mm service slack; final connector tail curvature and slack need real assembly verification. Place the TPU side cover over the loop (removable adhesive wings, no metal screws).
5. Before wear, test charging, switch, LEDs and USB, measure current and temperature, and verify the unpowered fit and cable slack. Remove the guard and carefully support lid to disconnect U.FL; never pull cable. No claimed waterproofing or compliance certification.
6. Assess RF performance under uncovered-board, closed-case and body-worn conditions. FPC bounding box to DWM3000 box: 6.519mm lateral,5.364mm vertical,8.442mm nearest box gap. Cell above/below separation from FPC 11.65mm. This accepts less than Qorvo's ideal 10mm lateral clearance; no implication that RF performance is maintained. Avoid metallic strap and tape.

## Source documents

- [Seeed A-02 FPC engineering drawing, SKU 318020968](https://files.seeedstudio.com/wiki/XIAO_WiFi/antenna/FPC_Antenna_2.4GHz_1.16dbi_for_XIAO_ESP32S3/res/Datasheet_2.4GHz_FPC_Antenna_1.16dbi_for_XIAO_ESP32S3.pdf)
- [Qorvo DWM3000 data sheet §6.1](https://www.mouser.com/datasheet/3/1081/1/DWM3000_Data_Sheet.pdf)
- [JST PH connector series](https://www.jst.com/products/crimp-style-connectors-wire-to-board-type/ph-connector/)
- [PKCELL LP552035 data sheet](https://cdn-shop.adafruit.com/product-files/2750/LP552035_350MAH_3.7V_20150906.pdf)
- Source geometry: user-owned GooseBumpsEdgeV2 v13 assembly, via Aurora `reference/rail_±1.step` extracted in `mech.py`. This design does not assign a license on behalf of the author.

## Antenna identity to confirm before assembly

This CAD uses the A-02 65 mm accessory drawing. Seeed's newer XIAO ESP32-S3 series datasheet instead describes an A-02 assembly with 80 mm cable and the same radiator dimensions. Verify the actual antenna supplied with the Plus module and its permitted configuration. The extra cable length changes slack and bend routing, not the selected nominal mounting area; fit must be verified with the real antenna. The XIAO FPC is for Wi-Fi/BLE, not the DWM3000 UWB radio. See [RF hardware identity and authorization gate](../../docs/validation_plan.md#rf-hardware-identity-and-authorization-gate).
