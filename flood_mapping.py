"""
Flood extent mapping near Sukkur with Sentinel-2 NDWI and MNDWI.

Compares dry-season (7 June 2022) and flood-season (5 September 2022)
Sentinel-2 Level-2A scenes, pinned by scene ID for reproducibility.
NDWI = (B03 - B08) / (B03 + B08); MNDWI = (B03 - B11) / (B03 + B11).
Cloud/shadow pixels are masked with the SCL band. Water = index > 0;
new water = flood water and not dry-season water. A threshold
sensitivity table reports how the area changes with the threshold.

AOI: the box covers Sukkur city, the Sukkur Barrage and the Indus
floodplain around them, so urban and agricultural flooding are both
inside the study area.

Run: pip install -r requirements.txt && python flood_mapping.py
"""
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
import rasterio
from rasterio.enums import Resampling
from rasterio.windows import from_bounds
from rasterio.warp import transform_bounds
import pystac_client
import planetary_computer

BBOX = [68.75, 27.55, 69.05, 27.85]  # Sukkur, Sindh: [west, south, east, north]
DRY_SCENE = "S2B_MSIL2A_20220607T055639_R091_T42RVR_20220607T134850"
FLOOD_SCENE = "S2B_MSIL2A_20220905T055639_R091_T42RVR_20220905T164457"
DRY_WINDOW = "2022-06-01/2022-06-30"
FLOOD_WINDOW = "2022-08-20/2022-09-10"
MAX_CLOUD = 20
THRESHOLDS = [-0.1, 0.0, 0.1, 0.2, 0.3]
# SCL classes masked out: 0 no-data, 1 saturated, 3 cloud shadow,
# 8 cloud medium probability, 9 cloud high probability, 10 thin cirrus, 11 snow/ice
SCL_MASK = [0, 1, 3, 8, 9, 10, 11]
CATALOG_URL = "https://planetarycomputer.microsoft.com/api/stac/v1"
PIXEL_KM2 = 0.0001  # 10 m x 10 m


def get_scene(scene_id, bbox, date_range):
    """Fetch the pinned scene by ID; fall back to clearest in window."""
    catalog = pystac_client.Client.open(CATALOG_URL, modifier=planetary_computer.sign_inplace)
    search = catalog.search(collections=["sentinel-2-l2a"], ids=[scene_id])
    items = list(search.items())
    if items:
        item = items[0]
    else:
        print(f"Pinned scene {scene_id} not found; searching {date_range}")
        search = catalog.search(collections=["sentinel-2-l2a"], bbox=bbox,
                                datetime=date_range,
                                query={"eo:cloud_cover": {"lt": MAX_CLOUD}})
        items = [it for it in search.items()
                 if it.bbox[0] <= bbox[0] and it.bbox[1] <= bbox[1]
                 and it.bbox[2] >= bbox[2] and it.bbox[3] >= bbox[3]]
        if not items:
            raise ValueError(f"No scene for {date_range} with cloud < {MAX_CLOUD}%")
        items.sort(key=lambda it: it.properties["eo:cloud_cover"])
        item = items[0]
    print(f"{item.id} | date {item.datetime.date()} | cloud {item.properties['eo:cloud_cover']:.1f}%")
    return item


def read_band(item, asset, bbox, out_shape=None):
    """Read one band window for the bbox; optionally resample to out_shape."""
    href = planetary_computer.sign(item.assets[asset].href)
    with rasterio.open(href) as src:
        left, bottom, right, top = transform_bounds("EPSG:4326", src.crs, *bbox)
        window = from_bounds(left, bottom, right, top, src.transform)
        kwargs = dict(window=window, masked=False)
        if out_shape is not None:
            kwargs.update(out_shape=out_shape, resampling=Resampling.nearest)
        data = src.read(1, **kwargs)
        profile = src.profile.copy()
        win_transform = rasterio.windows.transform(window, src.transform)
        profile.update(width=data.shape[1], height=data.shape[0], transform=win_transform)
        return data, profile, src.crs, win_transform


def normalised_difference(a, b):
    a, b = a.astype("float32"), b.astype("float32")
    valid = (a > 0) & (b > 0)
    out = np.full(a.shape, np.nan, dtype="float32")
    out[valid] = (a[valid] - b[valid]) / (a[valid] + b[valid])
    return out


def read_indices(item, bbox):
    """Return NDWI, MNDWI, masked %, profile for one scene."""
    green, profile, crs, transform = read_band(item, "B03", bbox)
    nir, _, _, _ = read_band(item, "B08", bbox)
    swir, _, _, _ = read_band(item, "B11", bbox, out_shape=green.shape)   # 20 m -> 10 m
    scl, _, _, _ = read_band(item, "SCL", bbox, out_shape=green.shape)    # 20 m -> 10 m
    ndwi = normalised_difference(green, nir)
    mndwi = normalised_difference(green, swir)
    bad = np.isin(scl, SCL_MASK)
    ndwi[bad] = np.nan
    mndwi[bad] = np.nan
    masked_pct = 100.0 * bad.mean()
    return ndwi, mndwi, masked_pct, profile, crs, transform


def save_map(array, path, title):
    plt.figure(figsize=(8, 8))
    plt.imshow(array, cmap="RdYlBu", vmin=-0.5, vmax=0.5)
    plt.colorbar(label="Index value (positive = water)", shrink=0.8)
    plt.title(title); plt.axis("off"); plt.tight_layout()
    plt.savefig(path, dpi=150, bbox_inches="tight"); plt.close()
    print(f"saved {path}")


def save_extent_map(water_dry, water_flood, path, title):
    """Categorical map: land / permanent water / newly inundated."""
    cat = np.zeros(water_dry.shape, dtype="uint8")
    cat[water_dry] = 1
    cat[water_flood & ~water_dry] = 2
    cmap = ListedColormap(["#e8e3d5", "#7fb3d5", "#08306b"])
    plt.figure(figsize=(8, 8))
    plt.imshow(cat, cmap=cmap, vmin=0, vmax=2)
    plt.legend(handles=[Patch(color="#e8e3d5", label="Land"),
                        Patch(color="#7fb3d5", label="Water in dry season"),
                        Patch(color="#08306b", label="Newly inundated")],
               loc="lower right", fontsize=10)
    plt.title(title); plt.axis("off"); plt.tight_layout()
    plt.savefig(path, dpi=150, bbox_inches="tight"); plt.close()
    print(f"saved {path}")
    return cat


def save_geotiff(array, profile, path, dtype="float32", nodata=np.nan):
    p = profile.copy()
    p.update(driver="GTiff", dtype=dtype, count=1, nodata=nodata, compress="deflate")
    with rasterio.open(path, "w", **p) as dst:
        dst.write(array.astype(dtype), 1)
    print(f"saved {path}")


def main():
    dry_item = get_scene(DRY_SCENE, BBOX, DRY_WINDOW)
    flood_item = get_scene(FLOOD_SCENE, BBOX, FLOOD_WINDOW)
    ndwi_dry, mndwi_dry, mask_dry, prof_dry, crs_dry, tr_dry = read_indices(dry_item, BBOX)
    ndwi_flood, mndwi_flood, mask_flood, prof_flood, crs_flood, tr_flood = read_indices(flood_item, BBOX)

    # Alignment guarantee: same CRS and grid origin, or fail loudly
    assert crs_dry == crs_flood, f"CRS mismatch: {crs_dry} vs {crs_flood}"
    assert abs(tr_dry.c - tr_flood.c) < 1e-6 and abs(tr_dry.f - tr_flood.f) < 1e-6, \
        "Grid origins differ; scenes are not aligned"
    h = min(ndwi_dry.shape[0], ndwi_flood.shape[0])
    w = min(ndwi_dry.shape[1], ndwi_flood.shape[1])
    ndwi_dry, ndwi_flood = ndwi_dry[:h, :w], ndwi_flood[:h, :w]
    mndwi_dry, mndwi_flood = mndwi_dry[:h, :w], mndwi_flood[:h, :w]

    print(f"SCL-masked pixels: dry {mask_dry:.2f}%, flood {mask_flood:.2f}%")
    rows = []
    for name, dry, flood in [("NDWI", ndwi_dry, ndwi_flood), ("MNDWI", mndwi_dry, mndwi_flood)]:
        for t in THRESHOLDS:
            new = (flood > t) & ~(dry > t)
            area = new.sum() * PIXEL_KM2
            rows.append([name, t, round(float(area), 1)])
            print(f"{name} > {t:+.1f}: newly inundated {area:,.1f} km2")
    water_dry, water_flood = ndwi_dry > 0, ndwi_flood > 0
    print(f"\nNDWI water area, dry:   {water_dry.sum() * PIXEL_KM2:,.1f} km2")
    print(f"NDWI water area, flood: {water_flood.sum() * PIXEL_KM2:,.1f} km2")
    print(f"Newly inundated (NDWI>0): {(water_flood & ~water_dry).sum() * PIXEL_KM2:,.1f} km2")
    disagree = ((ndwi_flood > 0) != (mndwi_flood > 0))
    print(f"NDWI/MNDWI disagreement in flood scene: {disagree.sum() * PIXEL_KM2:,.1f} km2")

    save_map(ndwi_dry, "ndwi_dry.png", f"NDWI - dry season ({dry_item.datetime.date()})")
    save_map(ndwi_flood, "ndwi_flood.png", f"NDWI - 2022 floods ({flood_item.datetime.date()})")
    cat = save_extent_map(water_dry, water_flood, "flood_extent.png",
                          "Newly inundated area, Sukkur - 2022 floods")
    save_geotiff(ndwi_dry, prof_dry, "ndwi_dry.tif")
    save_geotiff(ndwi_flood, prof_flood, "ndwi_flood.tif")
    save_geotiff(cat, prof_flood, "flood_extent.tif", dtype="uint8", nodata=255)
    with open("results.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["index", "threshold", "newly_inundated_km2"])
        writer.writerows(rows)
    print("saved results.csv")
    print("\nDone.")


if __name__ == "__main__":
    main()
