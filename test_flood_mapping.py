import numpy as np
from flood_mapping import normalised_difference, PIXEL_KM2

def test_ndwi_known_values():
    green = np.array([[8000, 2000]], dtype="float32")
    nir = np.array([[2000, 8000]], dtype="float32")
    ndwi = normalised_difference(green, nir)
    assert abs(ndwi[0, 0] - 0.6) < 1e-6   # water-like
    assert abs(ndwi[0, 1] + 0.6) < 1e-6   # land-like

def test_nodata_stays_nan():
    ndwi = normalised_difference(np.array([[0]]), np.array([[5000]]))
    assert np.isnan(ndwi[0, 0])

def test_area_arithmetic():
    assert PIXEL_KM2 == 0.0001
    assert 2_707_000 * PIXEL_KM2 == 270.7
