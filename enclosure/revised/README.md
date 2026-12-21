# IMU / UWB R1 wearable enclosure — prototype review

**Status:** mechanical CAD checked against the actual August 2025 PCB assembly STEP and the final R1 component bounding-envelope data. Not printed, fitted, worn, electrically tested or RF-qualified. The mating rail is a removable screw-capture adapter intended for the 38/40/41 mm Apple Watch band family, not an exact reproduction of Apple's slide-and-click latch. Physical fit and retention are unverified.

## Editable and printable design data

- `design_enclosure.py`: parameterized OpenCascade (OCP) B-rep generator; no original STEP required for case-only export. Install Python 3.12 and `pip install -r requirements.txt` (OCP 7.8.1.1.post1, tested CAD environment). Run `python design_enclosure.py` in this directory. Geometry generation and optional checks deliberately overwrite only generated output files here. Independent regeneration without the vendor STEP produced matching binary STL mesh payloads for all 16 parts; see [reproduction check](reproduction_check.json).
- `base_tray`, `battery_divider`, `cover_legacy_header`, `rail_base_L/R`, `rail_cap_L/R`: STEP and STL pairs, designed for PA12 (SLS preferred) or prototype PETG. `case_assembly_only.step`: these assembled solids with TPU grommet, no third-party PCB models.
- `antenna_sleeve_TPU`, `coax_grommet_TPU`: flexible material, separate print.
- `coupon_1.8/2.1/2.4_base/cap`: mouth-opening fit gauges for the actual band lug. Print before manufacturing the full enclosure.
- `cover_side_entry_header`: future option only; **does not fit R1 vertical JST header**.
- `stl_mesh_checks.json` checks watertight triangle edges and zero degenerate triangles. The internal source-assembly collision audit is not included.
- The original vendor-containing full-assembly STEP, its rendered images and private report are intentionally not included. Case geometry can be generated independently.

For optional verification, provide your own authorized reference STEP and use the supplied placement metadata:
```sh
python design_enclosure.py --reference-step "path/to/Liu_IMU_UWB_20250819 v3.step" --board-data "../../hardware/revised/mechanical_placement.json"
```

![Independent CAD case with illustrative band and external FPC envelope](../../assets/R1_case_concept.png)

The CAD case render uses simplified band and antenna envelopes; it contains no vendor assembly model. [Case-only render](../../assets/R1_case_only.png).

## Assembly and parts

1. Fit the coupons against the real small-family band lug. The lower and top rails form a generic clamp channel; target 33.3 mm internal length, 3.70 mm height, nominal 4.05 mm depth, 2.1 mm mouth. Apple published mating width 32.22 +0/-0.2 mm and height 3.21 +/-0.03 mm; additional geometry, retention, and compatibility need direct measurement. Use only after pull/twist/cyclic checks. 
2. Prefer PA12; nylon M2 screws and compatible captive nuts at the rail ends. Nominal M2x8 screw with ~1.2 mm washer/spacer; measure engagement and ensure no protruding tips. Use matching fastening hardware at cover. Avoid metallic fasteners or metal watch bands near UWB antenna; silicone/textile band with small centered latch only pending RF test. 
3. Cell candidate is PKCELL LP552035 (Adafruit #2750), protected 350 mAh, 37 x 20.3 x 5.8 mm maximum envelope per cell datasheet. Confirm actual SKU, dimensions, lead exit, plug polarity with meter before connection. JST-PH polarity is not universal. Use soft 0.3 mm spacer and removable pull-tab tape; avoid pressure, puncture and pinch. Install divider, route battery wiring through forward channel, place PCB and connect vertical plug. Cover has local extra volume for cable bend. Check against actual mated connector.
4. Attach the Seeed 6440 2.4 GHz FPC antenna (37.4 x 17.5 mm, 65 mm coax) to the non-metal external sleeve with cable exiting through split TPU grommet (nominal 1.6 mm channel). Route gentle slack loop, target minimum bend radius 5 mm pending actual cable spec, strain relief outside the enclosure, no tug on U.FL. Verify sleeve fit over strap and isolation from skin/metal. 
5. Close cover after checking cable clearance. Test USB access, switch, LEDs, battery maximum load and charging on bench before any body wear. Charge off-body under supervision; XIAO Plus official 100mA, V1.1 schematic 110mA; battery specifies 350mA charging limit and 525mA continuous discharge. Actual current/temperature not yet tested. Do not use as waterproof or safety-certified design.
6. Compare RF range/measurement quality with uncovered board, closed enclosure, and on-body under same geometry. Qorvo ideal lateral antenna clearance 10 mm, no metal above/below; body tissue likely affects UWB and Wi-Fi/BT. Confirm actual strap latch does not impair RF performance.

## Reference documents

- [Apple accessory design guidelines, mating interface](https://developer.apple.com/cn/accessories/Accessory-Design-Guidelines-ZH.pdf#page=112)
- [Qorvo DWM3000 data sheet §6.1](https://www.mouser.com/datasheet/3/1081/1/DWM3000_Data_Sheet.pdf)
- [JST PH connector](https://www.jst.com/products/crimp-style-connectors-wire-to-board-type/ph-connector/)
- [Adafruit #2750](https://www.adafruit.com/product/2750), [PKCELL data sheet](https://cdn-shop.adafruit.com/product-files/2750/LP552035_350MAH_3.7V_20150906.pdf)
- [Seeed XIAO ESP32S3 Plus schematic](https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32S3/res/XIAO_ESP32S3_Plus_V1.1_SCH_260115.pdf), [6440 external antenna](https://www.seeedstudio.com/2-4GHz-FPC-Antenna-1-16dBi-for-XIAO-ESP32S3-p-6440.html)

No license is assigned by this prototype review; author approval and dependency rights review required before open-source publication.