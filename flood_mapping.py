"""
Flood-risk mapping with Sentinel-2 NDWI — starter for Zoha Abrar
GeoTech (deadline 7 Jan 2027) / Copernicus Digital Earth (22 Jan 2027)

What it does
------------
Compares a dry-season Sentinel-2 image of the Indus at Sukkur, Sindh,
with a flood-season image from the 2022 Pakistan floods, and maps the
newly inundated area with the Normalised Difference Water Index (NDWI).

    NDWI = (Green - NIR) / (Green + NIR)
         = (Sentinel-2 Band 3 - Band 8) / (Band 3 + Band 8)

Water reflects green and absorbs near-infrared, so water pixels have
positive NDWI; land/vegetation are usually negative. Threshold NDWI > 0
gives a water mask. New water = flood water AND NOT dry-season water.

Why Sukkur? The 2022 floods hit Sindh hardest; Sukkur (27.67 N, 68.91 E)
sits on the Indus, and published flood work uses this area — e.g. the
UNOSAT map of 27 Aug 2022 for Sindh/Balochistan, and a teaching exercise
built on the Sentinel-2 scene of 31 Aug 2022, tile T42RVR, over Sindh.

How to run (easiest: Google Colab, free, no account needed for the data)
-------------------------------------------------------------------------
1. Open https://colab.research.google.com — New notebook.
2. Upload this file, or paste it into cells.
3. Run the install cell first (only needed once per Colab session):
       !pip install -q pystac-client planetary-computer rasterio matplotlib
4. Run the rest. It searches the Microsoft Planetary Computer STAC
   catalogue (free, no account) for Sentinel-2 Level-2A scenes, reads
   only the small window over Sukkur (not the whole 110 km tile),
   and saves three files in the working folder:
       ndwi_dry.png / ndwi_flood.png  — NDWI maps, before and during
       flood_extent.png               — new water in blue, over the dry map
   It also prints the flooded area in km2 (each 10 m pixel = 0.0001 km2).

If the cloud search returns no clear scene for a date window, widen the
window or raise max_cloud a little — monsoon cloud is the usual problem,
not the code. A no-code fallback is in README.md (Copernicus Browser +
QGIS, using the exact 31 Aug 2022 Sindh scene).

Outputs to put in a portfolio / CV
-----------------------------------
- flood_extent.png (the map) + the printed flooded km2.
- A 2-line GitHub README: data source, dates, method, result.
- For GeoTech/CDE, describe it as: "Mapped 2022 Indus flood extent
  near Sukkur, Sindh, from Sentinel-2 NDWI (B03/B08); quantified newly
  inundated area by pre/post-flood change detection."
"""

# --- 0. Install (Colab only; skip if the packages are already installed) ---
# !pip install -q pystac-client planetary-computer rasterio matplotlib

import numpy as np
import matplotlib.pyplot as plt
import rasterio
from rasterio.windows import from_bounds
from rasterio.warp import transform_bounds
import pystac_client
import planetary_computer

# --- 1. Study area: Sukkur on the Indus, Sindh ---
# lon/lat bounding box [west, south, east, north] — ~30 x 33 km
BBOX = [68.75, 27.55, 69.05, 27.85]  # Sukkur is at 27.67 N, 68.91 E
DRY_WINDOW = "2022-06-01/2022-06-30"      # pre-monsoon, dry season
FLOOD_WINDOW = "2022-08-20/2022-09-10"    # peak 2022 floods in Sindh
MAX_CLOUD = 20  # percent; raise to 30 if no scene is found

CATALOG_URL = "https://planetarycomputer.microsoft.com/api/stac/v1"


def find_clearest_scene(bbox, date_range, max_cloud=MAX_CLOUD):
    """Return the least-cloudy Sentinel-2 L2A item for a bbox + date range."""
    catalog = pystac_client.Client.open(
        CATALOG_URL, modifier=planetary_computer.sign_inplace
    )
    search = catalog.search(
        collections=["sentinel-2-l2a"],
        bbox=bbox,
        datetime=date_range,
        query={"eo:cloud_cover": {"lt": max_cloud}},
    )
    items = list(search.items())
    # Keep only scenes whose tile fully covers the study area; otherwise
    # the window is clipped at the tile edge and the map/area are wrong.
    items = [it for it in items
             if it.bbox[0] <= bbox[0] and it.bbox[1] <= bbox[1]
             and it.bbox[2] >= bbox[2] and it.bbox[3] >= bbox[3]]
    if not items:
        raise ValueError(f"No Sentinel-2 scene found for {date_range} "
                         f"with cloud < {max_cloud}%. Widen the window "
                         f"or raise MAX_CLOUD.")
    items.sort(key=lambda it: it.properties["eo:cloud_cover"])
    item = items[0]
    print(f"{date_range}: {item.id} | "
          f"date {item.datetime.date()} | "
          f"cloud {item.properties['eo:cloud_cover']:.1f}%")
    return item


def read_ndwi_window(item, bbox):
    """Read B03 (green) and B08 (NIR) for the bbox only; return NDWI array."""
    green_href = planetary_computer.sign(item.assets["B03"].href)
    nir_href = planetary_computer.sign(item.assets["B08"].href)
    with rasterio.open(green_href) as green_src:
        # Convert the lon/lat bbox into this scene's CRS (UTM, metres)
        left, bottom, right, top = transform_bounds(
            "EPSG:4326", green_src.crs, *bbox
        )
        window = from_bounds(left, bottom, right, top, green_src.transform)
        green = green_src.read(1, window=window, masked=False).astype("float32")
        profile = green_src.profile.copy()
        profile.update(width=window.width, height=window.height,
                       transform=rasterio.windows.transform(window,
                                                            green_src.transform))
    with rasterio.open(nir_href) as nir_src:
        nir = nir_src.read(1, window=window, masked=False).astype("float32")
    # Sentinel-2 L2A surface reflectance is stored scaled by 10,000;
    # the scale cancels out in the normalised difference, so no rescaling
    # is needed for NDWI.
    # Nodata pixels are 0 in Sentinel-2 L2A; mask them as NaN AFTER
    # converting to float (NaN cannot exist in uint16 — that was the
    # "Cannot convert fill_value nan to dtype uint16" error).
    valid = (green > 0) & (nir > 0)
    ndwi = np.full(green.shape, np.nan, dtype="float32")
    ndwi[valid] = (green[valid] - nir[valid]) / (green[valid] + nir[valid])
    return ndwi, profile


def save_map(array, path, title, cmap="RdYlBu", vmin=-0.5, vmax=0.5):
    plt.figure(figsize=(8, 8))
    plt.imshow(array, cmap=cmap, vmin=vmin, vmax=vmax)
    plt.colorbar(label="NDWI  (positive = water)", shrink=0.8)
    plt.title(title)
    plt.axis("off")
    plt.tight_layout()
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"saved {path}")


def main():
    dry_item = find_clearest_scene(BBOX, DRY_WINDOW)
    flood_item = find_clearest_scene(BBOX, FLOOD_WINDOW)

    ndwi_dry, _ = read_ndwi_window(dry_item, BBOX)
    ndwi_flood, _ = read_ndwi_window(flood_item, BBOX)
    # Scenes can differ by a pixel at the edges; crop to common shape
    h = min(ndwi_dry.shape[0], ndwi_flood.shape[0])
    w = min(ndwi_dry.shape[1], ndwi_flood.shape[1])
    ndwi_dry, ndwi_flood = ndwi_dry[:h, :w], ndwi_flood[:h, :w]

    # Water masks (NDWI > 0) and newly inundated area
    water_dry = ndwi_dry > 0
    water_flood = ndwi_flood > 0
    new_water = water_flood & ~water_dry

    # Each Sentinel-2 pixel is 10 m x 10 m = 0.0001 km2
    pixel_km2 = 0.01 * 0.01
    print(f"\nWater area, dry season:   {water_dry.sum() * pixel_km2:,.1f} km2")
    print(f"Water area, flood season: {water_flood.sum() * pixel_km2:,.1f} km2")
    print(f"Newly inundated area:    {new_water.sum() * pixel_km2:,.1f} km2")

    save_map(ndwi_dry, "ndwi_dry.png",
             f"NDWI — dry season ({dry_item.datetime.date()})")
    save_map(ndwi_flood, "ndwi_flood.png",
             f"NDWI — 2022 floods ({flood_item.datetime.date()})")

    # Flood-extent map: new water in blue over the dry-season NDWI
    extent = np.where(new_water, 1.0, ndwi_dry)
    save_map(extent, "flood_extent.png",
             "Newly inundated area, Sukkur (blue) — 2022 floods",
             cmap="Blues", vmin=-0.5, vmax=1.0)
    print("\nDone. Next step: put flood_extent.png + the km2 figure in a "
          "GitHub repo, and add the 2-line description from the header "
          "to the CV / GeoTech motivation letter.")


if __name__ == "__main__":
    main()
