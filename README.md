# Indus Flood Extent Mapping near Sukkur with Sentinel-2

![Flood extent map](outputs/flood_extent.png)

**Question:** How much new surface water appeared near Sukkur, Sindh between
7 June 2022 and 5 September 2022 in the 2022 Pakistan floods?

**Result:** 270.7 km² newly inundated inside the study area
(AOI [68.75, 27.55, 69.05, 27.85]; NDWI > 0).
Water area grew from 12.1 km² (dry season) to 278.1 km² (flood season).

**Data:** Copernicus Sentinel-2 Level-2A (bands B03 green, B08 near-infrared,
10 m) via the Microsoft Planetary Computer STAC catalogue.
Scenes: dry S2B_MSIL2A_20220607T055639_R091_T42RVR_20220607T134850
(7 June 2022, 0.1% cloud), flood
S2B_MSIL2A_20220905T055639_R091_T42RVR_20220905T164457
(5 September 2022, 0.0% cloud).

**Method:** NDWI = (B03 − B08) / (B03 + B08); water = NDWI > 0;
new water = flood-season water and not dry-season water;
area from 10 m pixels (0.0001 km² each).

**How to run:**

```bash
pip install -r requirements.txt
python flood_mapping.py
```

Or run `flood_mapping.py` in Google Colab (run the install line in the file
header first). Outputs: `ndwi_dry.png`, `ndwi_flood.png`, `flood_extent.png`.

**Limitations:** Optical imagery cannot see through monsoon cloud, so the
actual scene dates above matter and may not capture peak water. The result
depends on the NDWI > 0 threshold; muddy water and wet soil can be
misclassified. This maps surface-water extent only — not flood depth or
damage. See `run_log.md` and `docs/method_notes.md`.

*Data credit: Copernicus Sentinel-2; catalogue: Microsoft Planetary Computer.*
