# Indus Flood Extent Mapping near Sukkur with Sentinel-2

![Flood extent map](flood_extent.png)

**Question:** How much new surface water appeared near Sukkur, Sindh between
7 June 2022 and 5 September 2022 in the 2022 Pakistan floods?

**Result:** **270.7 km² newly inundated** inside the study area
(AOI [68.75, 27.55, 69.05, 27.85]; NDWI > 0). Water area grew from
11.9 km² (dry season) to 278.0 km² (flood season). The AOI covers Sukkur
city, the Sukkur Barrage and the surrounding Indus floodplain.

**Uncertainty:** the area depends on the NDWI threshold — 380.4 km² at
-0.1, 270.7 km² at 0.0, 167.9 km² at +0.1 (full table in `results.csv`).
MNDWI gives a larger estimate (381.4 km² at 0.0); the two indices
disagree on 166.2 km² of the flood scene, mostly wet soil and shallow
water. I report NDWI > 0 as the headline and the range as the honest
uncertainty.

**Data:** Copernicus Sentinel-2 Level-2A (B03 green, B08 near-infrared at
10 m; B11 SWIR and SCL at 20 m, resampled to 10 m) via the Microsoft
Planetary Computer STAC catalogue. Scenes are pinned by ID for
reproducibility: dry `S2B_MSIL2A_20220607T055639_R091_T42RVR_20220607T134850`
(7 June 2022, 0.1% cloud), flood
`S2B_MSIL2A_20220905T055639_R091_T42RVR_20220905T164457`
(5 September 2022, 0.0% cloud).

**Method:** NDWI = (B03 − B08) / (B03 + B08) and
MNDWI = (B03 − B11) / (B03 + B11); cloud, shadow, cirrus and snow pixels
are masked with the SCL band (dry 0.07% of the AOI masked, flood 0.02%);
water = index > 0; new water = flood-season water and not dry-season
water; area from 10 m pixels (0.0001 km² each). The script asserts both
scenes share CRS and grid origin before comparing them.

**How to run:**

```
pip install -r requirements.txt
python flood_mapping.py
```

Outputs: `ndwi_dry.png`, `ndwi_flood.png`, categorical `flood_extent.png`,
georeferenced `ndwi_dry.tif`, `ndwi_flood.tif`, `flood_extent.tif`
(open in QGIS), and `results.csv` with the threshold table.
Tests: `pytest test_flood_mapping.py`.

**Limitations:** Optical imagery cannot see through monsoon cloud, so the
scene dates may not capture peak water. The result is threshold-sensitive
(see Uncertainty) and muddy water or wet soil can be misclassified. This
maps surface-water extent only — not flood depth or damage. No independent
validation (e.g. UNOSAT/Copernicus EMS) has been done yet; that and a
June–October time series are the next steps. See `run_log.md` and
`method_notes.md`.

*Data credit: Copernicus Sentinel-2; catalogue: Microsoft Planetary Computer.*
