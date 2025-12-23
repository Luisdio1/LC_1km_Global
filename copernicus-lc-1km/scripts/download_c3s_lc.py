"""
Utilities to download Copernicus C3S Global Land Cover data
from the Copernicus Data Space Ecosystem (CDSE) S3 endpoint.


Authentication is handled via an AWS-style profile named `cdse`.
"""

from pathlib import Path
import boto3
from tqdm import tqdm


CDSE_ENDPOINT = "https://eodata.dataspace.copernicus.eu"
BUCKET = "eodata"
PROFILE = "cdse"

def get_s3_client():
    session = boto3.Session(profile_name=PROFILE)
    return session.client("s3", endpoint_url=CDSE_ENDPOINT)


def list_nc_files(prefix):
    """List all NetCDF files under a given S3 prefix."""
    s3 = get_s3_client()
    paginator = s3.get_paginator("list_objects_v2")

    keys = []
    for page in paginator.paginate(Bucket=BUCKET, Prefix=prefix):
        for obj in page.get("Contents", []):
            if obj["Key"].endswith(".nc"):
                keys.append(obj["Key"])
    return keys

def download_files(keys, out_dir):
    """Download a list of S3 object keys to a local directory."""
    s3 = get_s3_client()
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    for key in tqdm(keys, desc=f"Downloading to {out_dir}"):
        out_path = out_dir / Path(key).name
        if out_path.exists():
            continue
        s3.download_file(
            Bucket=BUCKET,
            Key=key,
            Filename=str(out_path)
        )