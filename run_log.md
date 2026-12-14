# Run log

One entry per run. Never edit an old entry to match a new result — add a new
entry instead, so every claimed figure can be traced to its run.

## Run 1 — 12 December 2026, ~00:45 PKT (Google Colab, by Zoha Abrar)
- Purpose: first verified run of fixed script
- Config: BBOX=[68.75, 27.55, 69.05, 27.85] DRY_WINDOW=2022-06-01/2022-06-30 FLOOD_WINDOW=2022-08-20/2022-09-10 MAX_CLOUD=20 threshold=NDWI>0
- Dry scene: S2B_MSIL2A_20220607T055639_R091_T42RVR_20220607T134850 | 2022-06-07 | cloud 0.1%
- Flood scene: S2B_MSIL2A_20220905T055639_R091_T42RVR_20220905T164457 | 2022-09-05 | cloud 0.0%
- Water area dry: 12.1 km² | flood: 278.1 km² | newly inundated: 270.7 km²
- Outputs saved: ndwi_dry.png / ndwi_flood.png / flood_extent.png
- Visual checks: river visible in dry map yes · new water plausible, not cloud shadow yes (both scenes ~0% cloud)
- Problems and changes made: first version errored with "Cannot convert fill_value nan to dtype uint16" (NaN in integer data) and picked a tile clipping the study area; fixed by float conversion before NaN masking and requiring full tile coverage. Rerun produced the figures above.
- Figure claimed in CV/video? yes — "270.7 km² newly inundated near Sukkur (Sentinel-2 NDWI, Jun vs Sep 2022)"

## Run — 2026-12-14 (SCL masking, MNDWI, sensitivity)
- Scenes pinned by ID: dry S2B_MSIL2A_20220607T055639_R091_T42RVR_20220607T134850 (7 Jun 2022, 0.1% cloud), flood S2B_MSIL2A_20220905T055639_R091_T42RVR_20220905T164457 (5 Sep 2022, 0.0% cloud).
- SCL cloud/shadow masking: dry 0.07% of AOI masked, flood 0.02%.
- NDWI > 0: dry water 11.9 km² (was 12.1 before masking), flood water 278.0 km², newly inundated 270.7 km² — headline figure unchanged.
- Threshold sensitivity (newly inundated): NDWI -0.1: 380.4, 0.0: 270.7, +0.1: 167.9, +0.2: 85.9, +0.3: 5.3 km². MNDWI 0.0: 381.4 km².
- NDWI/MNDWI disagreement in flood scene: 166.2 km².
- Outputs: categorical flood_extent.png, GeoTIFFs, results.csv.
