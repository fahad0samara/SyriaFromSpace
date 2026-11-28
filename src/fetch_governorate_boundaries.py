"""Fetch the HDX/OCHA Syria COD-AB v02 boundary package and retain ADM0/ADM1 GeoJSON."""
from __future__ import annotations

import io
import json
import pathlib
import zipfile

import requests

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "data/external/hdx_cod_ab_syr"
DATASET_ID = "cod-ab-syr"
API = "https://data.humdata.org/api/3/action/package_show"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    response = requests.get(API, params={"id": DATASET_ID}, timeout=45)
    response.raise_for_status()
    package = response.json()
    if not package.get("success"):
        raise RuntimeError(f"HDX package lookup failed: {package}")
    metadata = package["result"]
    resource = next(
        item for item in metadata["resources"]
        if item.get("format", "").lower() == "geojson"
    )
    archive_response = requests.get(resource["url"], timeout=120)
    archive_response.raise_for_status()
    archive_path = OUT / resource["name"]
    archive_path.write_bytes(archive_response.content)

    with zipfile.ZipFile(io.BytesIO(archive_response.content)) as archive:
        members = set(archive.namelist())
        for required in ("syr_admin0.geojson", "syr_admin1.geojson"):
            if required not in members:
                raise RuntimeError(f"Required layer missing from source archive: {required}")
            (OUT / required).write_bytes(archive.read(required))

    record = {
        "dataset_id": metadata.get("name"),
        "title": metadata.get("title"),
        "license_title": metadata.get("license_title"),
        "license_url": metadata.get("license_url"),
        "metadata_modified": metadata.get("metadata_modified"),
        "organization": metadata.get("organization"),
        "resource": {
            key: resource.get(key)
            for key in ("id", "name", "format", "url", "created", "last_modified", "description")
        },
        "source_archive": archive_path.name,
        "retained_layers": ["syr_admin0.geojson", "syr_admin1.geojson"],
        "source_page": "https://data.humdata.org/dataset/cod-ab-syr",
    }
    (OUT / "hdx_dataset_metadata.json").write_text(
        json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("BOUNDARIES_FETCHED", record["title"], record["license_title"])
    print("ADM0_BYTES", (OUT / "syr_admin0.geojson").stat().st_size)
    print("ADM1_BYTES", (OUT / "syr_admin1.geojson").stat().st_size)


if __name__ == "__main__":
    main()
