# Method notes

I chose NDWI because open water reflects green light and absorbs
near-infrared, so the normalised difference separates water from land
with one simple, explainable rule. The threshold of 0 is the standard
starting point, but I now report how the area changes at other
thresholds instead of treating 0 as exact — near Sukkur the floodplain
has a lot of wet soil and shallow, muddy water, and those pixels sit
close to the threshold, which is why the area moves so much between
-0.1 and +0.1.

MNDWI replaces near-infrared with short-wave infrared. It usually
separates water from built-up land better, but here it gives a much
larger area than NDWI. My reading is that MNDWI is counting wet soil
and damp fields as water in this landscape, while NDWI is stricter.
I keep NDWI as the headline and show MNDWI as a comparison, not a
replacement.

Cloud masking uses the SCL band that ships with Sentinel-2 Level-2A.
Both scenes were almost cloud-free, so masking changed the dry-season
area only slightly (12.1 to 11.9 km²) and left the newly inundated
figure at 270.7 km². The step matters more for any future dates I add,
especially in monsoon weeks.

Both scenes come from the same tile (T42RVR), and the script now checks
that their coordinate systems and grid origins match before comparing
pixels, so a silent misalignment would fail loudly instead of producing
a wrong map.

What I would do next: a June–October 2022 time series to see onset,
peak and recession; validation against a UNOSAT or Copernicus EMS flood
product for the same area; and an ESA WorldCover overlay to say how
much of the inundated area was cropland versus built-up land.
