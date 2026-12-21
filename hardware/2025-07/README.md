# July 2025 hardware archive

Native EasyEDA Pro project exported 2025-07-22, project file format version stored as editor 2.2.40.3. The project includes schematic, PCB, symbol and footprint definitions. The file itself has not been altered. A separately recovered July 16 archive contains 20 components; the July 22 archive contains 27 and adds the IMU external crystal, CAP bypass, BOOTN and environmental-I2C pull-ups. Use the later design as the historical release candidate. Historical single-PCB outline is approximately 40 × 30 mm, with a notch; historical stackup settings include four copper layers. Most routing was on the outer layers. Verify native stackup and manufacturing exports before use.

The CSVs are derived from the actual PCB and symbol records. `legacy_bom_audit.csv` is an audit **not an assembly BOM**; instance overrides override several generic library defaults. Supplier IDs are historical and not proof of current stock. `legacy_pad_nets.csv` preserves physical pad record duplicates for footprint audit. `legacy_pinmap.csv` maps symbol pad names to vendor GPIOs and should be checked against actual hardware.

**Electrical caution:** The archived SSAJ120100 slide switch is directly in the battery positive path. The [manufacturer rating](https://tech.alpsalpine.com/e/products/detail/SSAJ120100/) is 10 mA maximum at 5 V DC for resistive loads, below normal sensor-node current. Do not use the historical circuit as an order-ready LiPo-powered design; use the revised power path after verification. Other limitations include SPI boot-state control, local supply bypassing and ambiguous passive values.

No native DRC/physical test passed for this archived export is claimed. New improvements are maintained separately in [the improved design](../improved/).

Archive SHA-256: `265518698741f63556dfde56c3a9ad005613fbd577c1b196cde99f610fbdc96c`.
