# Copernicus Global Land Cover → 1 km Fractional Cover

This repository provides a **reproducible, end-to-end pipeline** to download **Copernicus Climate Change Service (C3S) Global Land Cover** data from the **Copernicus Data Space Ecosystem (CDSE)** via S3, aggregate it to **~1 km fractional land-cover variables**, and save the result as **NetCDF**.

The workflow is designed for **Earth Observation / climate / wildfire applications** and integrates cleanly with **xarray-based datacubes**.

---

## 1. What this repository does

For each requested year (e.g. **2021–2023**), the pipeline:

1. Downloads annual **C3S Global Land Cover (~300 m)** data from CDSE S3
2. Extracts the `lccs_class` variable
3. Converts LCCS classes into **binary masks** for predefined land-cover groups
4. Aggregates masks to **~1 km resolution** using spatial coarsening
5. Produces **fractional cover** per land-cover class (values in `[0, 1]`)
6. Saves the final dataset as a **compressed NetCDF file**

---

## 2. Land-cover classes

The following land-cover groups are produced (based on LCCS codes):

| Variable               | LCCS codes            |
| ---------------------- | --------------------- |
| `lc_agriculture`       | 10–40                 |
| `lc_forest`            | 50–100                |
| `lc_grassland`         | 110, 130              |
| `lc_shrubland`         | 120–122               |
| `lc_sparse_vegetation` | 140–153, 200–202, 220 |
| `lc_wetland`           | 160–180               |
| `lc_settlement`        | 190                   |
| `lc_water_bodies`      | 210                   |

Each variable represents the **fraction of a 1 km pixel** covered by that class.

---

## 3. Repository structure

```text
copernicus-lc-1km/
│
├── README.md                  # This file
│
├── scripts/
│   ├── download_c3s_lc.py     # S3 download utilities
│   ├── process_lc.py          # Aggregation to 1 km fractions
│   └── run_pipeline.py        # End-to-end yearly processing
│
└── data/
    ├── raw/                   # Downloaded C3S NetCDF files
    └── processed/             # Final 1 km fractional products
```

---

## 4. Requirements

### Python packages

```bash
pip install xarray numpy boto3 s3fs netcdf4 tqdm
```

### Copernicus Data Space account

You need a **Copernicus Data Space Ecosystem (CDSE)** account:

[https://dataspace.copernicus.eu](https://dataspace.copernicus.eu)

Create an **Access Token** and store it as AWS-style credentials:

```ini
# ~/.aws/credentials
[cdse]
aws_access_key_id = YOUR_ACCESS_KEY
aws_secret_access_key = YOUR_SECRET_KEY
```

```ini
# ~/.aws/config
[profile cdse]
region = default
```

---

## 5. Downloading C3S land-cover data (S3)

The pipeline accesses CDSE via its **S3-compatible endpoint**:

```
https://eodata.dataspace.copernicus.eu
```

All downloads are handled programmatically using `boto3`. No manual interaction with the browser is required.

---

## 6. Processing logic (overview)

### Native data

* Resolution: ~300 m
* Grid: regular lat/lon (EPSG:4326)
* Variable: `lccs_class`

### Aggregation

* Spatial coarsening: `lat=3`, `lon=3`
* Pixels per block: 9
* Fraction per class:

```
fraction = (# pixels belonging to class) / 9
```

This yields **~1 km fractional cover**.

---

## 7. Running the full pipeline

Edit `scripts/run_pipeline.py` and set:

```python
years = [2021, 2022, 2023]
```

Then run:

```bash
python scripts/run_pipeline.py
```

Final output:

```text
data/processed/lc_fractions_1km_2021_2023.nc
```

---

## 8. Notes on 2023 availability

If C3S land-cover data for **2023** is not yet available:

* The pipeline will reuse **2022** land cover for 2023
* This is a standard and acceptable practice for static land-cover covariates
