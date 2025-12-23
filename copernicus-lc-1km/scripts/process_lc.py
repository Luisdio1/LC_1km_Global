"""
Processing utilities to convert C3S LCCS land-cover classes
(~300 m) into ~1 km fractional cover variables.
"""

import xarray as xr


LC_CLASSES = {
    "lc_agriculture": lambda x: (x >= 10) & (x <= 40),
    "lc_forest": lambda x: (x >= 50) & (x <= 100),
    "lc_grassland": lambda x: (x == 110) | (x == 130),
    "lc_shrubland": lambda x: (x >= 120) & (x <= 122),
    "lc_sparse_vegetation": lambda x: (
        ((x >= 140) & (x <= 153)) |
        ((x >= 200) & (x <= 202)) |
        (x == 220)
    ),
    "lc_wetland": lambda x: (x >= 160) & (x <= 180),
    "lc_settlement": lambda x: (x == 190),
    "lc_water_bodies": lambda x: (x == 210),
}

def compute_lc_fractions_1km(ds):
    """
    Convert native ~300 m LCCS classes to ~1 km fractional cover.

    Parameters
    ----------
    ds : xarray.Dataset
    Dataset containing `lccs_class` variable.

    Returns
    -------
    xarray.Dataset
    Fractional land-cover dataset at ~1 km resolution.
    """

    fractions = []

    for name, rule in LC_CLASSES.items():
        mask = rule(ds.lccs_class).astype("uint8")

        frac = (
            mask
            .coarsen(lat=3, lon=3, boundary="trim")
            .sum()
            / 9.0
        )

    frac = frac.rename(name)
    fractions.append(frac)

    return xr.merge(fractions)