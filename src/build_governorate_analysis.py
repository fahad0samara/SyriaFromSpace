"""Compute governorate-level winter NDVI and CHIRPS statistics using a coherent COD-AB boundary set.

The national release remains unchanged. This is a separate ADM1 analysis track using
HDX/OCHA COD-AB v02 (ADM0/ADM1) so the zones and country mask share one source.
"""
from __future__ import annotations

import json
import pathlib
import io
import zipfile
import warnings
import time

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
from rasterio.features import geometry_mask
from rasterio.mask import mask
from rasterio.merge import merge
from rasterio.warp import transform_geom
from rasterio.io import MemoryFile
from shapely.geometry import mapping

ROOT = pathlib.Path(__file__).resolve().parents[1]
BOUNDARY_DIR = ROOT / "data/external/hdx_cod_ab_syr"
MODIS_DIR = ROOT / "data/processed/modis_codab_winter"
CHIRPS_CACHE = ROOT / "data/processed/chirps_codab_winter"
REPORT_DIR = ROOT / "outputs/reports"
FIGURE_DIR = ROOT / "outputs/figures"
CHIRPS_BASE = "https://data.chc.ucsb.edu/products/CHIRPS/v3.0/monthly/global/cogs/"
SEASONS = [f"{year}-{year + 1}" for year in range(2001, 2025)]
NODATA = -9999.0


def load_boundaries():
    adm0 = gpd.read_file(BOUNDARY_DIR / "syr_admin0.geojson").to_crs("EPSG:4326")
    adm1 = gpd.read_file(BOUNDARY_DIR / "syr_admin1.geojson").to_crs("EPSG:4326")
    with zipfile.ZipFile(BOUNDARY_DIR / "syr_admin_boundaries.geojson.zip") as archive:
        adm2 = gpd.read_file(io.BytesIO(archive.read("syr_admin2.geojson"))).to_crs("EPSG:4326")
        adm3 = gpd.read_file(io.BytesIO(archive.read("syr_admin3.geojson"))).to_crs("EPSG:4326")
    if (len(adm0), len(adm1), len(adm2), len(adm3)) != (1, 14, 62, 272):
        raise RuntimeError(f"Unexpected COD-AB feature counts: {(len(adm0), len(adm1), len(adm2), len(adm3))}")
    if adm1["adm1_pcode"].nunique() != 14:
        raise RuntimeError("ADM1 P-codes are not unique")
    if adm0.geometry.is_empty.any() or adm1.geometry.is_empty.any():
        raise RuntimeError("Empty administrative geometry found")
    if any((~layer.geometry.is_valid).any() or layer.geometry.is_empty.any() for layer in (adm0, adm1, adm2, adm3)):
        raise RuntimeError("Invalid or empty administrative geometry found")

    country = adm0.geometry.union_all()
    governorates = adm1.geometry.union_all()
    country_area = float(adm0.to_crs("EPSG:6933").geometry.area.sum() / 1e6)
    governorate_area = float(adm1.to_crs("EPSG:6933").geometry.area.sum() / 1e6)
    outside = float(governorates.difference(country).area)  # measured below in equal-area CRS
    adm0_ea = adm0.to_crs("EPSG:6933").geometry.union_all()
    adm1_ea = adm1.to_crs("EPSG:6933").geometry.union_all()
    adm2_ea = adm2.to_crs("EPSG:6933").geometry.union_all()
    adm3_ea = adm3.to_crs("EPSG:6933").geometry.union_all()
    outside_km2 = float(adm1_ea.difference(adm0_ea).area / 1e6)
    uncovered_km2 = float(adm0_ea.difference(adm1_ea).area / 1e6)
    overlap_excess_km2 = float((adm1.to_crs("EPSG:6933").geometry.area.sum() - adm1_ea.area) / 1e6)
    adm2_outside_adm1_km2 = float(adm2_ea.difference(adm1_ea).area / 1e6)
    adm1_uncovered_by_adm2_km2 = float(adm1_ea.difference(adm2_ea).area / 1e6)
    adm3_outside_adm2_km2 = float(adm3_ea.difference(adm2_ea).area / 1e6)
    adm2_uncovered_by_adm3_km2 = float(adm2_ea.difference(adm3_ea).area / 1e6)
    adm2_overlap_excess_km2 = float((adm2.to_crs("EPSG:6933").geometry.area.sum() - adm2_ea.area) / 1e6)
    adm3_overlap_excess_km2 = float((adm3.to_crs("EPSG:6933").geometry.area.sum() - adm3_ea.area) / 1e6)
    natural_earth = gpd.read_file(ROOT / "data/external/syria_boundary.geojson").to_crs("EPSG:6933").geometry.union_all()
    comparison_to_natural_earth = {
        "natural_earth_area_km2": round(float(natural_earth.area / 1e6), 3),
        "codab_adm0_area_km2": round(float(adm0_ea.area / 1e6), 3),
        "codab_outside_natural_earth_km2": round(float(adm0_ea.difference(natural_earth).area / 1e6), 3),
        "natural_earth_outside_codab_km2": round(float(natural_earth.difference(adm0_ea).area / 1e6), 3),
        "symmetric_difference_km2": round(float(adm0_ea.symmetric_difference(natural_earth).area / 1e6), 3),
        "note": "Different boundary sources; not a raster coverage statistic or legal boundary comparison.",
    }
    topology_errors = [outside_km2, uncovered_km2, abs(overlap_excess_km2),
        adm2_outside_adm1_km2, adm1_uncovered_by_adm2_km2,
        adm3_outside_adm2_km2, adm2_uncovered_by_adm3_km2,
        abs(adm2_overlap_excess_km2), abs(adm3_overlap_excess_km2)]
    if max(topology_errors) > 1e-5:
        raise RuntimeError(f"COD-AB parent-child topology failed: {topology_errors}")

    adm1 = adm1.copy()
    adm1["area_km2"] = adm1.to_crs("EPSG:6933").geometry.area.to_numpy() / 1e6
    qa = {
        "source": "Humanitarian Data Exchange (HDX), COD-AB Syria, OCHA/UNCS source",
        "dataset_id": "cod-ab-syr",
        "dataset_version": "v02",
        "valid_on": str(adm1["valid_on"].iloc[0])[:10],
        "license": "Creative Commons Attribution 3.0 IGO (CC BY 3.0 IGO)",
        "adm0_features": int(len(adm0)),
        "adm1_features": int(len(adm1)),
        "adm1_names": sorted(adm1["adm1_name"].tolist()),
        "adm0_equal_area_km2": round(country_area, 3),
        "adm1_feature_area_sum_km2": round(governorate_area, 3),
        "adm1_outside_adm0_km2": round(outside_km2, 8),
        "adm0_uncovered_by_adm1_km2": round(uncovered_km2, 8),
        "adm1_overlap_excess_km2": round(overlap_excess_km2, 8),
        "adm2_features": int(len(adm2)),
        "adm2_outside_adm1_km2": round(adm2_outside_adm1_km2, 8),
        "adm1_uncovered_by_adm2_km2": round(adm1_uncovered_by_adm2_km2, 8),
        "adm2_overlap_excess_km2": round(adm2_overlap_excess_km2, 8),
        "adm3_features": int(len(adm3)),
        "adm3_outside_adm2_km2": round(adm3_outside_adm2_km2, 8),
        "adm2_uncovered_by_adm3_km2": round(adm2_uncovered_by_adm3_km2, 8),
        "adm3_overlap_excess_km2": round(adm3_overlap_excess_km2, 8),
        "topology": "PASS: ADM1 partitions ADM0; ADM2 partitions ADM1; ADM3 partitions ADM2",
        "area_method": "EPSG:6933 equal-area projected geometry",
        "comparison_to_original_natural_earth_aoi": comparison_to_natural_earth,
    }
    (REPORT_DIR / "governorate_boundary_qa.json").write_text(
        json.dumps(qa, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return adm0.geometry.iloc[0], adm1, qa


def modis_governorate_stats(season: str, adm1: gpd.GeoDataFrame) -> list[dict]:
    paths = [MODIS_DIR / f"NDVI_{season}_{tile}.tif" for tile in ("h20v5", "h21v5")]
    missing = [str(p) for p in paths if not p.exists()]
    if missing:
        raise FileNotFoundError(f"Missing MODIS source tile(s): {missing}")

    with rasterio.open(paths[0]) as left, rasterio.open(paths[1]) as right:
        mosaic, transform = merge([left, right], nodata=NODATA)
        profile = left.profile.copy()
        crs = left.crs
        nodata = left.nodata if left.nodata is not None else NODATA
    profile.update(
        driver="GTiff", height=mosaic.shape[1], width=mosaic.shape[2],
        transform=transform, count=1, nodata=nodata
    )

    records = []
    with MemoryFile() as memory:
        with memory.open(**profile) as dataset:
            dataset.write(mosaic[0], 1)
            for _, row in adm1.iterrows():
                geom = transform_geom("EPSG:4326", crs, mapping(row.geometry), precision=6)
                clipped, clipped_transform = mask(
                    dataset, [geom], crop=True, filled=False, all_touched=False
                )
                data = clipped[0].data.astype("float32", copy=False)
                inside = geometry_mask(
                    [geom], out_shape=data.shape, transform=clipped_transform,
                    invert=True, all_touched=False
                )
                valid = (
                    inside & np.isfinite(data) & (data != nodata)
                    & (data >= -0.2) & (data <= 1.0)
                )
                values = data[valid]
                records.append({
                    "season": season,
                    "adm1_name": row["adm1_name"],
                    "adm1_name_ar": row["adm1_name1"],
                    "adm1_pcode": row["adm1_pcode"],
                    "governorate_area_km2": float(row["area_km2"]),
                    "ndvi_mean": float(values.mean()) if values.size else None,
                    "ndvi_median": float(np.median(values)) if values.size else None,
                    "ndvi_p10": float(np.percentile(values, 10)) if values.size else None,
                    "ndvi_p90": float(np.percentile(values, 90)) if values.size else None,
                    "modis_inside_pixel_count": int(inside.sum()),
                    "modis_valid_pixel_count": int(valid.sum()),
                    "modis_valid_pixel_share_pct": (
                        float(valid.sum() / inside.sum() * 100) if inside.any() else None
                    ),
                })
    return records


def load_or_build_chirps_season(start_year: int, adm0_geometry):
    season = f"{start_year}-{start_year + 1}"
    CHIRPS_CACHE.mkdir(parents=True, exist_ok=True)
    ppt_path = CHIRPS_CACHE / f"CHIRPSv3_PPT_OctApr_{season}.tif"
    valid_path = CHIRPS_CACHE / f"VALID_MONTHS_{season}.tif"

    if ppt_path.exists() and valid_path.exists():
        with rasterio.open(ppt_path) as ds:
            total = ds.read(1)
            transform = ds.transform
            crs = ds.crs
        with rasterio.open(valid_path) as ds:
            valid_months = ds.read(1)
        return total, valid_months, transform, crs

    total = None
    valid_months = None
    transform = None
    crs = None
    for month in (10, 11, 12, 1, 2, 3, 4):
        year = start_year if month >= 10 else start_year + 1
        url = f"{CHIRPS_BASE}chirps-v3.0.{year}.{month:02d}.cog"
        for attempt in range(4):
            try:
                with rasterio.Env(
                    GDAL_HTTP_USERAGENT="SyriaFromSpace/1.0",
                    GDAL_HTTP_MAX_RETRY="5",
                    GDAL_HTTP_RETRY_DELAY="3",
                    GDAL_HTTP_TIMEOUT="60",
                ):
                    with rasterio.open(url) as source:
                        clipped, month_transform = mask(
                            source, [mapping(adm0_geometry)], crop=True,
                            filled=False, all_touched=False
                        )
                        values = clipped[0].data.astype("float32", copy=False)
                        valid = (
                            ~np.ma.getmaskarray(clipped[0])
                            & np.isfinite(values) & (values >= 0)
                        )
                        if total is None:
                            total = np.zeros(values.shape, dtype="float32")
                            valid_months = np.zeros(values.shape, dtype="uint8")
                            transform = month_transform
                            crs = source.crs
                        elif values.shape != total.shape or month_transform != transform:
                            raise RuntimeError(f"CHIRPS grid mismatch for {season}, {year}-{month:02d}")
                        total[valid] += values[valid]
                        valid_months[valid] += 1
                break
            except rasterio.errors.RasterioIOError:
                if attempt == 3:
                    raise
                delay = 5 * (attempt + 1)
                print(f"CHIRPS_RETRY {season} {year}-{month:02d} wait={delay}s", flush=True)
                time.sleep(delay)

    profile = {
        "driver": "GTiff", "height": total.shape[0], "width": total.shape[1],
        "count": 1, "dtype": "float32", "crs": crs, "transform": transform,
        "nodata": NODATA, "compress": "deflate", "predictor": 3,
    }
    with rasterio.open(ppt_path, "w", **profile) as dst:
        dst.write(np.where(valid_months == 7, total, NODATA).astype("float32"), 1)
        dst.update_tags(
            product="CHIRPS v3.0 monthly", season=season,
            units="mm/season", months_used=7,
            boundary="HDX COD-AB Syria ADM0 v02"
        )
    valid_profile = profile.copy()
    valid_profile.update(dtype="uint8", nodata=0, predictor=2)
    with rasterio.open(valid_path, "w", **valid_profile) as dst:
        dst.write(valid_months, 1)
    return total, valid_months, transform, crs


def chirps_governorate_stats(
    start_year: int, adm0_geometry, adm1: gpd.GeoDataFrame
) -> list[dict]:
    season = f"{start_year}-{start_year + 1}"
    total, valid_months, transform, crs = load_or_build_chirps_season(
        start_year, adm0_geometry
    )
    latitudes = transform.f + (np.arange(total.shape[0]) + 0.5) * transform.e
    weights = np.cos(np.deg2rad(latitudes))[:, None] * np.ones((1, total.shape[1]))
    records = []
    for _, row in adm1.iterrows():
        geom = mapping(row.geometry)
        inside = geometry_mask(
            [geom], out_shape=total.shape, transform=transform,
            invert=True, all_touched=False
        )
        valid = inside & (valid_months == 7) & np.isfinite(total) & (total >= 0)
        values = total[valid]
        cell_weights = weights[valid]
        weighted_mean = (
            float(np.sum(values * cell_weights) / np.sum(cell_weights))
            if values.size and np.sum(cell_weights) > 0 else None
        )
        records.append({
            "season": season,
            "adm1_name": row["adm1_name"],
            "adm1_pcode": row["adm1_pcode"],
            "chirps_area_weighted_mean_mm": weighted_mean,
            "chirps_valid_cell_count": int(valid.sum()),
            "chirps_inside_cell_count": int(inside.sum()),
            "chirps_valid_cell_share_pct": (
                float(valid.sum() / inside.sum() * 100) if inside.any() else None
            ),
        })
    return records


def write_figures(adm1: gpd.GeoDataFrame, metrics: pd.DataFrame, trends: pd.DataFrame):
    latest = metrics.loc[metrics["season"] == SEASONS[-1]].copy()
    map_data = adm1.merge(latest, on=["adm1_name", "adm1_pcode"], how="left").to_crs("EPSG:6933")
    fig, axes = plt.subplots(1, 2, figsize=(15, 8))
    panels = [
        ("ndvi_mean", "YlGn", "Mean winter NDVI", "NDVI"),
        ("chirps_area_weighted_mean_mm", "Blues", "CHIRPS Oct–Apr rainfall", "Rainfall (mm)"),
    ]
    for ax, (column, cmap, heading, legend_label) in zip(axes, panels):
        map_data.plot(
            column=column, cmap=cmap, linewidth=0.65, edgecolor="#35434a",
            legend=True, ax=ax, legend_kwds={"label": legend_label, "shrink": 0.68},
            missing_kwds={"color": "#e5e7eb", "edgecolor": "#35434a", "hatch": "///"},
        )
        for _, row in map_data.iterrows():
            point = row.geometry.representative_point()
            name = row["adm1_name"]
            # Keep narrow coastal and compact southern labels readable and inside the map frame.
            offsets = {
                "Lattakia": (22, 1), "Tartous": (22, -2),
                "Damascus": (0, 11), "Quneitra": (-8, 8),
                "Dar'a": (9, -8), "As-Sweida": (3, -10),
            }
            offset = offsets.get(name, (0, 0))
            ax.annotate(
                name, (point.x, point.y), xytext=offset, textcoords="offset points",
                ha="center", va="center", fontsize=5.8, color="#18242b",
                bbox={"boxstyle": "round,pad=0.16", "facecolor": "white", "edgecolor": "none", "alpha": 0.72},
                arrowprops=(
                    {"arrowstyle": "-", "color": "#35434a", "lw": 0.45}
                    if offset != (0, 0) else None
                ),
                annotation_clip=False,
            )
        ax.set_title(heading, fontsize=12, fontweight="bold", pad=10)
        ax.set_axis_off()
    fig.suptitle(
        f"Syria governorates | Winter {SEASONS[-1]}",
        fontsize=16, fontweight="bold", y=0.97
    )
    fig.text(
        0.5, 0.035,
        "Administrative zones: HDX/OCHA COD-AB v02 (valid_on 2020-12-17). "
        "NDVI is a spectral indicator; CHIRPS is gridded rainfall.",
        ha="center", fontsize=8
    )
    fig.tight_layout(rect=[0, 0.06, 1, 0.93])
    fig.savefig(FIGURE_DIR / "syria_governorate_ndvi_rainfall_2024_2025.png", dpi=240, bbox_inches="tight")
    plt.close(fig)

    ordered = trends.sort_values("ndvi_trend_per_decade")
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.barh(ordered["adm1_name"], ordered["ndvi_trend_per_decade"])
    ax.axvline(0, linewidth=0.8, color="#333333")
    ax.set_xlabel("Linear NDVI trend (change per decade)")
    ax.set_title("Governorate-level winter NDVI trends, 2001–2025", fontweight="bold")
    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)
    fig.text(
        0.5, 0.01,
        "Descriptive OLS slopes from 24 seasonal governorate means; not causal and not a crop-yield measure.",
        ha="center", fontsize=8
    )
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    fig.savefig(FIGURE_DIR / "syria_governorate_ndvi_trends.png", dpi=240, bbox_inches="tight")
    plt.close(fig)



def write_results_markdown(metrics: pd.DataFrame, trends: pd.DataFrame, boundary_qa: dict):
    latest = metrics.loc[metrics["season"] == SEASONS[-1]].sort_values("ndvi_mean", ascending=False)
    lines = [
        "# Syria Green Watch - Governorate results",
        "",
        "## Scope and completeness",
        "",
        f"- Seasons: {len(SEASONS)} (2001-2002 through 2024-2025).",
        f"- Governorates: {metrics['adm1_pcode'].nunique()} COD-AB ADM1 units.",
        f"- Seasonal records: {len(metrics)}; missing NDVI means: {int(metrics['ndvi_mean'].isna().sum())}; missing CHIRPS means: {int(metrics['chirps_area_weighted_mean_mm'].isna().sum())}.",
        f"- MODIS valid-pixel share range: {metrics['modis_valid_pixel_share_pct'].min():.1f}% to {metrics['modis_valid_pixel_share_pct'].max():.1f}% of pixel centres inside governorate masks.",
        f"- CHIRPS 7/7 valid-cell share range: {metrics['chirps_valid_cell_share_pct'].min():.1f}% to {metrics['chirps_valid_cell_share_pct'].max():.1f}% of grid-cell centres inside governorate masks.",
        "- These shares are raster-cell completeness measures, not percentages of geographic land area.",
        "",
        "## Latest winter (2024-2025)",
        "",
        "| Rank by NDVI | Governorate | Mean NDVI | CHIRPS Oct-Apr (mm) | MODIS valid pixels (%) | CHIRPS 7/7 cells (%) |",
        "|---:|---|---:|---:|---:|---:|",
    ]
    for rank, (_, row) in enumerate(latest.iterrows(), start=1):
        lines.append(
            f"| {rank} | {row['adm1_name']} | {row['ndvi_mean']:.3f} | "
            f"{row['chirps_area_weighted_mean_mm']:.1f} | "
            f"{row['modis_valid_pixel_share_pct']:.1f} | {row['chirps_valid_cell_share_pct']:.1f} |"
        )
    lines += [
        "",
        "## Long-term descriptive trends and associations",
        "",
        "| Governorate | NDVI trend (per decade) | CHIRPS trend (mm/decade) | Pearson r | Spearman rho |",
        "|---|---:|---:|---:|---:|",
    ]
    for _, row in trends.sort_values("ndvi_trend_per_decade").iterrows():
        lines.append(
            f"| {row['adm1_name']} | {row['ndvi_trend_per_decade']:.4f} | "
            f"{row['chirps_trend_mm_per_decade']:.1f} | "
            f"{row['pearson_r_ndvi_chirps']:.3f} | {row['spearman_rho_ndvi_chirps']:.3f} |"
        )
    comparison = boundary_qa["comparison_to_original_natural_earth_aoi"]
    lines += [
        "",
        "## Boundary provenance and QA",
        "",
        f"- Source: HDX / OCHA Syria / UNCS COD-AB {boundary_qa['dataset_version']}; valid on {boundary_qa['valid_on']}; licence CC BY 3.0 IGO.",
        f"- Topology: {boundary_qa['topology']}; {boundary_qa['adm1_features']} ADM1, {boundary_qa['adm2_features']} ADM2, and {boundary_qa['adm3_features']} ADM3 features checked.",
        f"- COD-AB ADM0 area: {boundary_qa['adm0_equal_area_km2']:.1f} km2; Natural Earth AOI symmetric difference: {comparison['symmetric_difference_km2']:.1f} km2.",
        "- The COD-AB governorate results are a separate analysis track and must not be directly compared with the original Natural Earth-based national summaries without harmonizing the area of interest.",
        "",
        "## Interpretation limits",
        "",
        "- NDVI is a spectral vegetation indicator, not crop yield, biomass, or a direct measure of ecosystem health.",
        "- Governorate means conceal within-governorate spatial variation. NDVI responds to crop calendars, irrigation, soil background, terrain, land cover, and other influences.",
        "- CHIRPS is a blended gridded rainfall product; it is not a substitute for local gauge observations.",
        "- Governorate-level Pearson/Spearman correlations and OLS trends are descriptive and ecological. They do not establish rainfall causality; no significance or temporal-autocorrelation correction is claimed.",
        "",
        "Methods and reproducibility: [GOVERNORATE_ANALYSIS.md](GOVERNORATE_ANALYSIS.md). Interactive explorer: [Syria From Space Pages](https://fahad0samara.github.io/SyriaFromSpace/governorates.html).",
        "",
    ]
    (ROOT / "docs/GOVERNORATE_RESULTS.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    adm0_geometry, adm1, boundary_qa = load_boundaries()
    print("BOUNDARY_QA", json.dumps(boundary_qa, ensure_ascii=True), flush=True)

    rows = []
    for index, season in enumerate(SEASONS, start=1):
        start_year = int(season.split("-")[0])
        ndvi = modis_governorate_stats(season, adm1)
        rain = chirps_governorate_stats(start_year, adm0_geometry, adm1)
        rain_by_pcode = {r["adm1_pcode"]: r for r in rain}
        for row in ndvi:
            row.update({
                key: value for key, value in rain_by_pcode[row["adm1_pcode"]].items()
                if key not in ("season", "adm1_name", "adm1_pcode")
            })
            rows.append(row)
        frame = pd.DataFrame(rows).sort_values(["season", "adm1_name"])
        frame.to_csv(REPORT_DIR / "governorate_winter_metrics.csv", index=False)
        print(
            f"SEASON_COMPLETE {index}/{len(SEASONS)} {season} "
            f"governorates={len(ndvi)}",
            flush=True
        )

    metrics = pd.DataFrame(rows).sort_values(["season", "adm1_name"]).reset_index(drop=True)
    metrics.to_json(
        REPORT_DIR / "governorate_winter_metrics.json",
        orient="records", force_ascii=False, indent=2
    )

    trend_rows = []
    for (name, pcode), group in metrics.groupby(["adm1_name", "adm1_pcode"]):
        group = group.sort_values("season")
        years = group["season"].str[:4].astype(float).to_numpy()
        ndvi = group["ndvi_mean"].to_numpy(dtype=float)
        rain = group["chirps_area_weighted_mean_mm"].to_numpy(dtype=float)
        good_ndvi = np.isfinite(ndvi)
        good_rain = np.isfinite(rain)
        ndvi_slope = float(np.polyfit(years[good_ndvi], ndvi[good_ndvi], 1)[0] * 10) if good_ndvi.sum() >= 3 else None
        rain_slope = float(np.polyfit(years[good_rain], rain[good_rain], 1)[0] * 10) if good_rain.sum() >= 3 else None
        paired = group[["ndvi_mean", "chirps_area_weighted_mean_mm"]].dropna()
        trend_rows.append({
            "adm1_name": name,
            "adm1_pcode": pcode,
            "seasons": int(len(group)),
            "mean_ndvi_24_seasons": float(np.nanmean(ndvi)),
            "mean_chirps_mm_24_seasons": float(np.nanmean(rain)),
            "ndvi_trend_per_decade": ndvi_slope,
            "chirps_trend_mm_per_decade": rain_slope,
            "pearson_r_ndvi_chirps": float(paired.corr(method="pearson").iloc[0, 1]) if len(paired) >= 3 else None,
            "spearman_rho_ndvi_chirps": float(paired.corr(method="spearman").iloc[0, 1]) if len(paired) >= 3 else None,
            "paired_seasons": int(len(paired)),
            "interpretation": "Descriptive association/trend only; not causal.",
        })
    trends = pd.DataFrame(trend_rows).sort_values("adm1_name")
    trends.to_csv(REPORT_DIR / "governorate_trends.csv", index=False)
    trends.to_json(
        REPORT_DIR / "governorate_trends.json",
        orient="records", force_ascii=False, indent=2
    )

    write_figures(adm1, metrics, trends)
    write_results_markdown(metrics, trends, boundary_qa)
    summary = {
        "seasons": len(SEASONS),
        "governorates": int(adm1.shape[0]),
        "metric_rows": int(metrics.shape[0]),
        "latest_season": SEASONS[-1],
        "boundary_qa": boundary_qa,
        "ndvi_valid_share_definition": "Valid MODIS pixel centres divided by MODIS pixel centres inside each governorate polygon; not geographic area coverage.",
        "chirps_valid_share_definition": "Cells with all seven monthly values divided by CHIRPS grid-cell centres inside each governorate polygon; not geographic area coverage.",
        "modis_zonal_rule": "MOD13Q1.061 QA-screened seasonal tile composites; pixel-centre inclusion; valid NDVI range [-0.2, 1.0].",
        "chirps_zonal_rule": "CHIRPS v3 monthly COGs summed October-April; only cells with 7/7 valid months; cosine-latitude area weighting.",
        "association_caveat": "Governorate-level seasonal association is descriptive and ecological; it does not establish rainfall causality.",
        "comparison_caveat": "This COD-AB ADM0/ADM1 analysis uses a different boundary source/version from the earlier Natural Earth national analysis; do not compare or combine area-based summaries without harmonizing the AOI.",
    }
    (REPORT_DIR / "governorate_analysis_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("GOVERNORATE_ANALYSIS_COMPLETE", json.dumps(summary, ensure_ascii=True), flush=True)


if __name__ == "__main__":
    warnings.filterwarnings("ignore", message="The 'unary_union' attribute is deprecated")
    main()
