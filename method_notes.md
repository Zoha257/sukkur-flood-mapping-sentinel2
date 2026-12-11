# Method notes

<!-- Rewrite these in your own words after your first run (SRS plan: 12 Dec).
     You should be able to explain each point without reading. -->

## Why NDWI?
Water reflects green light and absorbs near-infrared, so
NDWI = (B03 − B08) / (B03 + B08) is positive over water and usually negative
over land and vegetation. I classified water as NDWI > 0.

## Data
Copernicus Sentinel-2 Level-2A, bands B03 and B08 at 10 m, searched through
the Microsoft Planetary Computer STAC catalogue. Study area: bounding box
[68.75, 27.55, 69.05, 27.85] around Sukkur on the Indus. Dry window
1–30 June 2022; flood window 20 August–10 September 2022; clearest scene
under 20% cloud in each window. Actual scenes used: see `run_log.md`.

## Change detection
New water = pixels classified as water in the flood scene and not water in
the dry scene. Area = pixel count × 0.0001 km² (10 m × 10 m pixels).

## Limitations
- Monsoon cloud: optical imagery cannot see through cloud; scene dates may
  miss peak water, and cloud shadow can look like water.
- Threshold: NDWI > 0 is a fixed, transparent choice, but muddy floodwater
  and wet soil sit near the boundary, so the km² moves with the threshold.
- Resolution: 10 m pixels blur narrow channels and mixed pixels.
- Extent only: this says nothing about flood depth, damage or impact.
- No ground-truth survey was available, so no accuracy percentage is claimed;
  validation was visual inspection plus arithmetic and provenance checks.
