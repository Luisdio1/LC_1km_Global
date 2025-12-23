"""
End-to-end pipeline to:
1. Download C3S Global Land Cover from CDSE S3
2. Aggregate to ~1 km fractional cover
3. Save a multi-year NetCDF file
"""

from pathlib import Path
import numpy as np
import xarray as xr

from download_c3s_lc import list_nc_files, download_files
from process_lc import compute_lc_fractions_1km

# Directory to save the data
RAW_DIR = Path("data/raw")
OUT_DIR = Path("data/processed")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Adjust years as needed
years = [2021, 2022, 2023]

# Update this prefix if Copernicus changes naming
BASE_PREFIX = "C3S/LAND_COVER/LC_300m"

def process_year(year):
    prefix = f"{BASE_PREFIX}/{year}/"
    keys = list_nc_files(prefix)

    if not keys:
        raise RuntimeError(f"No land-cover files found for year {year}")

    year_dir = RAW_DIR / str(year)
    download_files(keys, year_dir)

    ds = xr.open_mfdataset(
        sorted(year_dir.glob("*.nc")),
        combine="by_coords"
    )

    lc = compute_lc_fractions_1km(ds)
    lc = lc.expand_dims(time=[np.datetime64(f"{year}-01-01")])

    return lc

if __name__ == "__main__":
    datasets = []


    for y in years:
        try:
            datasets.append(process_year(y))
        except RuntimeError:
            # fallback: reuse previous year (static LC assumption)
            if datasets:
                prev = datasets[-1].copy()
                prev["time"] = [np.datetime64(f"{y}-01-01")]
                datasets.append(prev)
            else:
                raise

    lc_all = xr.concat(datasets, dim="time")

    encoding = {
        v: {"zlib": True, "complevel": 4}
        for v in lc_all.data_vars
    }

    out_file = OUT_DIR / "lc_fractions_1km_2021_2023.nc"
    lc_all.to_netcdf(out_file, encoding=encoding)

    print(f"Saved: {out_file}")