from __future__ import annotations

import json
import math
import os
import time
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.ndimage import map_coordinates
from scipy.stats import rankdata, spearmanr

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / 'web'
ASSET = WEB / 'assets' / 'modis_lst_multivariate_patterns'
REPORTS = ROOT / 'outputs' / 'reports'
INPUT = ASSET / 'raw_vs_stability_cell_assignments.csv'
NATIVE_TERRAIN = REPORTS / 'chirps_terrain_all_grid_cells.csv'
GTI_URL = 'https://digital-atlas.s3.amazonaws.com/cdh/data/copernicus-dem-2021/glo-30.gti.gpkg'
STAC_URL = 'https://earth-search.aws.element84.com/v1/search'
BBOX = (35.5, 32.2, 42.4, 37.3)
RESOLUTION_DEG = 0.0025  # 9 arc-seconds
BLOCK_WIDTHS = (0.25, 0.5, 1.0)
BOOTSTRAP_REPS = 500
SEED = 20261201


def slope_degrees(elevation: np.ndarray, transform) -> np.ndarray:
    """Central-difference slope on a geographic grid, correcting east-west distance by latitude."""
    z = np.asarray(elevation, dtype=np.float64)
    dz_drow = np.gradient(z, axis=0)
    dz_dcol = np.gradient(z, axis=1)
    rows = np.arange(z.shape[0])
    latitude = transform.f + transform.e * (rows + 0.5)
    dy_m = abs(transform.e) * 110574.0
    dx_m = abs(transform.a) * 111320.0 * np.cos(np.deg2rad(latitude))
    dz_dy = dz_drow / dy_m
    dz_dx = dz_dcol / dx_m[:, None]
    return np.degrees(np.arctan(np.hypot(dz_dx, dz_dy))).astype('float32')


def bilinear_sample(surface: np.ndarray, transform, longitude, latitude) -> np.ndarray:
    """Bilinearly sample a north-up affine raster at exact lon/lat coordinates."""
    inverse = ~transform
    pixel = [inverse * (float(x), float(y)) for x, y in zip(longitude, latitude)]
    coordinates = np.array([
        [point[1] - 0.5 for point in pixel],
        [point[0] - 0.5 for point in pixel],
    ])
    return map_coordinates(
        np.asarray(surface, dtype='float32'), coordinates,
        order=1, mode='nearest', prefilter=False,
    )


def partial_spearman(frame: pd.DataFrame, model: str, variable: str) -> float:
    """Rank correlation after residualising both ranks against macroregion and dominant land cover."""
    y = rankdata(frame[model].to_numpy(dtype=float))
    x = rankdata(frame[variable].to_numpy(dtype=float))
    controls = pd.get_dummies(
        frame[['macroregion', 'landcover_control']].astype(str),
        drop_first=True, dtype=float,
    ).to_numpy()
    design = np.column_stack([np.ones(len(frame)), controls])
    y_resid = y - design @ np.linalg.lstsq(design, y, rcond=None)[0]
    x_resid = x - design @ np.linalg.lstsq(design, x, rcond=None)[0]
    if np.std(x_resid) == 0 or np.std(y_resid) == 0:
        return float('nan')
    return float(np.corrcoef(x_resid, y_resid)[0, 1])


def read_remote_dem() -> tuple[np.ndarray, object, list[str], dict]:
    """Read only the Syria-bbox window from the public Copernicus GTI/COG mosaic."""
    import requests
    import rasterio
    from affine import Affine
    from rasterio.enums import Resampling
    from rasterio.windows import from_bounds, transform as window_transform

    os.environ.update({
        'GDAL_HTTP_TIMEOUT': '60',
        'GDAL_HTTP_MAX_RETRY': '2',
        'GDAL_DISABLE_READDIR_ON_OPEN': 'EMPTY_DIR',
        'CPL_VSIL_CURL_CACHE_SIZE': '33554432',
        'GDAL_HTTP_MULTIRANGE': 'YES',
    })
    response = requests.get(
        STAC_URL,
        params={
            'collections': 'cop-dem-glo-30',
            'bbox': ','.join(str(v) for v in BBOX),
            'limit': 1000,
        },
        timeout=45,
    )
    response.raise_for_status()
    items = response.json().get('features', [])
    print('STAC inventory received', len(items), flush=True)
    tile_ids = sorted(item['id'] for item in items)
    if len(tile_ids) != 48:
        raise RuntimeError(f'Expected 48 STAC tiles for the Syria bbox; found {len(tile_ids)}')

    width = math.ceil((BBOX[2] - BBOX[0]) / RESOLUTION_DEG)
    height = math.ceil((BBOX[3] - BBOX[1]) / RESOLUTION_DEG)
    remote_path = '/vsicurl/' + GTI_URL
    started = time.time()
    print('Opening remote GTI index', flush=True)
    with rasterio.open(remote_path) as dataset:
        print('Remote GTI opened', dataset.width, dataset.height, flush=True)
        source_window = from_bounds(*BBOX, transform=dataset.transform).round_offsets().round_lengths()
        elevation = dataset.read(
            1, window=source_window, out_shape=(height, width),
            resampling=Resampling.average, masked=True,
        )
        transform = window_transform(source_window, dataset.transform) * Affine.scale(
            source_window.width / width, source_window.height / height,
        )
        read_seconds = time.time() - started
        print('Remote DEM window read', elevation.shape, 'valid', elevation.count(), flush=True)
        valid_pct = float(elevation.count() / elevation.size * 100)
        if valid_pct < 99.9:
            raise RuntimeError(f'Unexpected missing elevation coverage in Syria bbox: {valid_pct:.2f}%')
        array = np.asarray(elevation.filled(np.nan), dtype='float32')
        metadata = {
            'remote_read_seconds': round(read_seconds, 2),
            'gti_width': int(dataset.width),
            'gti_height': int(dataset.height),
            'source_window': {
                'column_offset': int(source_window.col_off),
                'row_offset': int(source_window.row_off),
                'width': int(source_window.width),
                'height': int(source_window.height),
            },
            'resampled_shape': [int(height), int(width)],
            'valid_percent': round(valid_pct, 4),
            'resolution_arcseconds': float(abs(transform.a) * 3600),
        }
    return array, transform, tile_ids, metadata


def spatial_block_bootstrap(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Macroregion-stratified spatial block bootstrap for adjusted partial-rank associations."""
    rng = np.random.default_rng(SEED)
    replicate_rows = []
    summary_rows = []
    for width in BLOCK_WIDTHS:
        region_blocks = {}
        for region, group in frame.groupby('macroregion'):
            bx = np.floor((group.longitude - BBOX[0]) / width).astype(int)
            by = np.floor((group.latitude - BBOX[1]) / width).astype(int)
            block_frame = group.assign(_block=list(zip(bx, by)))
            region_blocks[region] = [part.index.to_numpy() for _, part in block_frame.groupby('_block')]
        for replicate in range(BOOTSTRAP_REPS):
            sampled_indices = []
            for blocks in region_blocks.values():
                selected = rng.integers(0, len(blocks), size=len(blocks))
                for block_index in selected:
                    sampled_indices.extend(blocks[block_index])
            sample = frame.loc[sampled_indices].copy()
            for model in ('raw_cluster', 'stability_cluster'):
                for variable in ('elevation_m', 'slope_deg'):
                    value = partial_spearman(sample, model, variable)
                    replicate_rows.append({
                        'block_width_deg': width,
                        'replicate': replicate + 1,
                        'model': model,
                        'variable': variable,
                        'partial_spearman_rho': value,
                        'sample_cells': len(sample),
                    })
        replicate_frame = pd.DataFrame([
            row for row in replicate_rows if row['block_width_deg'] == width
        ])
        for (model, variable), group in replicate_frame.groupby(['model', 'variable']):
            summary_rows.append({
                'block_width_deg': width,
                'model': model,
                'variable': variable,
                'replicates': int(group.partial_spearman_rho.notna().sum()),
                'median': float(group.partial_spearman_rho.median()),
                'q025': float(group.partial_spearman_rho.quantile(0.025)),
                'q975': float(group.partial_spearman_rho.quantile(0.975)),
                'positive_share': float((group.partial_spearman_rho > 0).mean()),
            })
    return pd.DataFrame(replicate_rows), pd.DataFrame(summary_rows)


def main() -> None:
    ASSET.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)
    cells = pd.read_csv(INPUT)
    if len(cells) != 6967 or cells.cell_id.nunique() != 6967:
        raise RuntimeError(f'Expected 6,967 unique clustered cells; got {len(cells)}')

    print('Starting national terrain analysis', flush=True)
    elevation_grid, transform, tile_ids, remote_meta = read_remote_dem()
    print('DEM surface ready', elevation_grid.shape, flush=True)
    slope_grid = slope_degrees(elevation_grid, transform)
    cells['elevation_m'] = bilinear_sample(
        elevation_grid, transform, cells.longitude, cells.latitude,
    )
    cells['slope_deg'] = bilinear_sample(
        slope_grid, transform, cells.longitude, cells.latitude,
    )
    cells['terrain_grid_resolution_arcsec'] = abs(transform.a) * 3600
    cells['terrain_valid'] = (
        np.isfinite(cells.elevation_m) & np.isfinite(cells.slope_deg)
        & cells.elevation_m.between(-1000, 9000)
        & cells.slope_deg.between(0, 90)
    )
    if not cells.terrain_valid.all():
        raise RuntimeError(f'Invalid terrain values for {(~cells.terrain_valid).sum()} cells')

    cells['dominant_class_label'] = cells.dominant_class.fillna('Unknown')
    class_counts = cells.dominant_class_label.value_counts()
    rare_classes = set(class_counts[class_counts < 30].index)
    cells['landcover_control'] = cells.dominant_class_label.where(
        ~cells.dominant_class_label.isin(rare_classes), 'Other (<30 cells)',
    )
    profiles = []
    for model in ('raw_cluster', 'stability_cluster'):
        for cluster, group in cells.groupby(model):
            profiles.append({
                'model': model, 'cluster': int(cluster), 'cells': len(group),
                'elevation_median_m': group.elevation_m.median(),
                'elevation_q25_m': group.elevation_m.quantile(0.25),
                'elevation_q75_m': group.elevation_m.quantile(0.75),
                'slope_median_deg': group.slope_deg.median(),
                'slope_q25_deg': group.slope_deg.quantile(0.25),
                'slope_q75_deg': group.slope_deg.quantile(0.75),
            })
    profile_frame = pd.DataFrame(profiles)

    strata_rows = []
    for model in ('raw_cluster', 'stability_cluster'):
        for field, group_field in (('macroregion', 'macroregion'), ('dominant_class', 'landcover_control')):
            for stratum, group in cells.groupby(group_field, dropna=False):
                for cluster, part in group.groupby(model):
                    strata_rows.append({
                        'model': model, 'stratum_type': field,
                        'stratum': str(stratum), 'cluster': int(cluster),
                        'cells': len(part),
                        'elevation_median_m': part.elevation_m.median(),
                        'slope_median_deg': part.slope_deg.median(),
                    })
    strata_frame = pd.DataFrame(strata_rows)

    point_rows = []
    for model in ('raw_cluster', 'stability_cluster'):
        for variable in ('elevation_m', 'slope_deg'):
            point_rows.append({
                'model': model, 'variable': variable,
                'partial_spearman_rho': partial_spearman(cells, model, variable),
                'controls': 'macroregion + dominant land-cover class; classes <30 cells grouped',
            })
    point_frame = pd.DataFrame(point_rows)
    print('Running spatial block bootstrap', flush=True)
    bootstrap_replicates, bootstrap_summary = spatial_block_bootstrap(cells)
    print('Spatial block bootstrap complete', flush=True)

    validation_rows = []
    if NATIVE_TERRAIN.exists():
        native = pd.read_csv(NATIVE_TERRAIN)
        native['key'] = native.lon.round(4).astype(str) + '_' + native.lat.round(4).astype(str)
        cloud = cells.copy()
        cloud['key'] = cloud.longitude.round(4).astype(str) + '_' + cloud.latitude.round(4).astype(str)
        overlap = cloud.merge(native, on='key', suffixes=('_cloud', '_native'))
        for variable in ('elevation_m', 'slope_deg'):
            cloud_values = overlap[f'{variable}_cloud']
            native_values = overlap[f'{variable}_native']
            validation_rows.append({
                'variable': variable, 'overlap_cells': len(overlap),
                'spearman_rho': float(spearmanr(cloud_values, native_values).statistic),
                'cloud_median': float(cloud_values.median()),
                'native_30m_median': float(native_values.median()),
                'median_cloud_minus_native': float((cloud_values - native_values).median()),
                'mean_absolute_difference': float(np.mean(np.abs(cloud_values - native_values))),
            })
    validation = pd.DataFrame(validation_rows)

    prefix = 'terrain_national'
    outputs = {
        'cells': ASSET / f'{prefix}_cell_assignments.csv',
        'profiles': ASSET / f'{prefix}_cluster_profiles.csv',
        'strata': ASSET / f'{prefix}_strata_profiles.csv',
        'partial': ASSET / f'{prefix}_partial_associations.csv',
        'bootstrap': ASSET / f'{prefix}_spatial_block_bootstrap.csv',
        'replicates': ASSET / f'{prefix}_spatial_block_bootstrap_replicates.csv',
        'validation': ASSET / f'{prefix}_native_overlap_validation.csv',
    }
    cells.to_csv(outputs['cells'], index=False)
    profile_frame.to_csv(outputs['profiles'], index=False)
    strata_frame.to_csv(outputs['strata'], index=False)
    point_frame.to_csv(outputs['partial'], index=False)
    bootstrap_summary.to_csv(outputs['bootstrap'], index=False)
    bootstrap_replicates.to_csv(outputs['replicates'], index=False)
    validation.to_csv(outputs['validation'], index=False)

    # Spatial overview: the two partitions and the two sampled terrain surfaces.
    fig, axes = plt.subplots(2, 2, figsize=(13, 10), sharex=True, sharey=True)
    panels = [
        ('raw_cluster', 'Raw-only partition', 'Set1', 1, 2),
        ('stability_cluster', 'LOSO-stability partition', 'Set1', 1, 2),
        ('elevation_m', 'Copernicus DEM elevation (m)', 'terrain', None, None),
        ('slope_deg', 'Slope on ~9-arcsec DEM (degrees)', 'magma', None, None),
    ]
    for ax, (field, title, cmap, vmin, vmax) in zip(axes.flat, panels):
        scatter = ax.scatter(
            cells.longitude, cells.latitude, c=cells[field], s=3,
            cmap=cmap, vmin=vmin, vmax=vmax, linewidths=0,
        )
        ax.set_title(title)
        ax.set_xlim(BBOX[0], BBOX[2]); ax.set_ylim(BBOX[1], BBOX[3])
        ax.set_xlabel('Longitude'); ax.set_ylabel('Latitude')
        ax.grid(alpha=0.15)
        fig.colorbar(scatter, ax=ax, shrink=0.78)
    fig.suptitle('Terrain context of the raw-only and LOSO-stability partitions\n6,967 Syria CHIRPS grid cells')
    fig.tight_layout()
    map_path = WEB / 'modis-lst-cluster-terrain-national-map.png'
    fig.savefig(map_path, dpi=240, bbox_inches='tight')
    plt.close(fig)

    # Distribution panels show broad overlap rather than a hard terrain boundary.
    fig, axes = plt.subplots(2, 2, figsize=(11, 8))
    for ax, model, variable, ylabel in [
        (axes[0, 0], 'raw_cluster', 'elevation_m', 'Elevation (m)'),
        (axes[0, 1], 'stability_cluster', 'elevation_m', 'Elevation (m)'),
        (axes[1, 0], 'raw_cluster', 'slope_deg', 'Slope (degrees)'),
        (axes[1, 1], 'stability_cluster', 'slope_deg', 'Slope (degrees)'),
    ]:
        groups = [cells.loc[cells[model] == c, variable] for c in (1, 2)]
        ax.boxplot(groups, tick_labels=['Cluster 1', 'Cluster 2'], showfliers=False)
        ax.set_title('Raw-only' if model == 'raw_cluster' else 'LOSO-stability')
        ax.set_ylabel(ylabel); ax.grid(axis='y', alpha=0.18)
    fig.suptitle('Terrain distributions overlap across both alternative partitions')
    fig.tight_layout()
    profile_path = WEB / 'modis-lst-cluster-terrain-national-profiles.png'
    fig.savefig(profile_path, dpi=240, bbox_inches='tight')
    plt.close(fig)

    manifest = {
        'source': 'Copernicus DEM GLO-30 Public (DSM), accessed through the public GTI/COG mosaic',
        'source_doi': '10.5270/ESA-c5d3d65',
        'stac_collection': 'cop-dem-glo-30',
        'stac_search_bbox_wgs84': list(BBOX),
        'stac_tile_count': len(tile_ids), 'stac_tile_ids': tile_ids,
        'gti_url': GTI_URL,
        'input_cells': len(cells), 'valid_cells': int(cells.terrain_valid.sum()),
        'resolution_degrees': RESOLUTION_DEG,
        'resolution_arcseconds': float(abs(transform.a) * 3600),
        'approx_ground_resolution_m': {
            'north_south': round(abs(transform.e) * 110574.0, 1),
            'east_west_at_bbox_midlatitude': round(abs(transform.a) * 111320.0 * math.cos(math.radians((BBOX[1] + BBOX[3]) / 2)), 1),
        },
        'resampling': 'Rasterio average resampling from the remote GTI mosaic to a 9-arcsecond grid',
        'slope_method': 'Central-difference gradient on the resampled elevation grid; longitude distance adjusted by latitude',
        'bootstrap': {
            'method': 'Macroregion-stratified spatial block resampling with replacement',
            'block_widths_degrees': list(BLOCK_WIDTHS), 'replicates_per_width': BOOTSTRAP_REPS,
            'seed': SEED, 'controls': 'macroregion + dominant land-cover class; classes with fewer than 30 cells grouped',
        },
        'remote_read': remote_meta,
        'limitations': [
            'The sampled surface is 9 arc-seconds (~276.4 m north-south and ~228.7 m east-west at the study-area mid-latitude), not native 30 m.',
            'Copernicus DEM GLO-30 is a digital surface model (DSM), including buildings and vegetation, not a bare-earth DTM.',
            'Slope is computed after average resampling and is smoother than native-resolution slope.',
            'The two partitions are exploratory statistical groupings, not validated environmental zones.',
            'The block-bootstrap intervals quantify spatial resampling stability, not temporal uncertainty or causal effects.',
            'Only 23 complete winters underpin the underlying cellwise temporal association features.',
        ],
    }
    manifest_path = ASSET / f'{prefix}_manifest.json'
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    (REPORTS / f'modis_lst_cluster_terrain_cloud_full_manifest.json').write_text(
        json.dumps(manifest, indent=2), encoding='utf-8',
    )
    cells.to_csv(REPORTS / 'modis_lst_cluster_terrain_cloud_full_cells.csv', index=False)
    profile_frame.to_csv(REPORTS / 'modis_lst_cluster_terrain_cloud_full_profiles.csv', index=False)
    bootstrap_summary.to_csv(REPORTS / 'modis_lst_cluster_terrain_cloud_full_block_bootstrap.csv', index=False)

    report = [
        '# Terrain context of the raw-only and LOSO-stability LST partitions', '',
        '## Coverage and cloud access', '',
        f'Terrain was sampled for **{len(cells):,} of {len(cells):,} clustered CHIRPS 0.05-degree cell centres**. A Copernicus DEM GLO-30 STAC search returned {len(tile_ids)} one-degree tile items across the study bounding box ({BBOX[0]}–{BBOX[2]}°E, {BBOX[1]}–{BBOX[3]}°N). The analysis reads the public Cloud-Optimized GeoTIFF mosaic through a remote GDAL GTI index; it does not download the full tile files.', '',
        'The source mosaic was average-resampled to a 9-arcsecond grid (approximately 276.4 m north-south and 228.7 m east-west at the study-area mid-latitude). Elevation and slope were then bilinearly sampled at the 6,967 CHIRPS cell centres. Slope was derived from central differences on the resampled surface, with longitude distance adjusted by latitude.', '',
        '## Cluster partitions', '',
        'The raw-only model uses six cellwise raw Spearman coefficients; the LOSO-stability model uses 12 leave-one-season-out sign-persistence features. The two partitions have low agreement (ARI = 0.018). Cluster 1 in both models follows the shared post-fit label convention: the group with the more negative median raw day–night LST-difference/NDVI association. Labels are model-specific and do not define environmental classes.', '',
        '## Overall terrain profiles', '',
        profile_frame.to_markdown(index=False, floatfmt='.2f'), '',
        '## Within-macroregion and dominant-land-cover profiles', '',
        strata_frame.to_markdown(index=False, floatfmt='.2f'), '',
        '## Partial rank associations after geographic and land-cover controls', '',
        'Partial Spearman correlations are calculated by residualising ranked terrain and ranked cluster membership against macroregion and dominant footprint land cover. Classes with fewer than 30 cells are combined into a small “other” category. These are descriptive adjusted associations, not causal effects.', '',
        point_frame.to_markdown(index=False, floatfmt='.3f'), '',
        '### Macroregion-stratified spatial block bootstrap', '',
        f'For each block width, {BOOTSTRAP_REPS} replicates resampled spatial blocks with replacement within each macroregion. The same macroregion and land-cover controls were retained in each replicate. Intervals describe spatial resampling stability of the adjusted rank association; they do not address temporal autocorrelation in the 23-winter source series or establish causal effects.', '',
        bootstrap_summary.to_markdown(index=False, floatfmt='.3f'), '',
        '## Comparison with the previously available native-resolution overlap', '',
        'The earlier four-tile terrain table provides a geographically limited 674-cell overlap. It is used here only as a cross-resolution check, not as the national analysis sample.', '',
        validation.to_markdown(index=False, floatfmt='.3f') if len(validation) else 'The native-resolution overlap validation table was unavailable.', '',
        '## Interpretation', '',
        'The raw-only partition shows higher median elevation in cluster 2 overall, but this contrast is not consistent within macroregions: cluster 2 is lower in the north/northeast and south/Damascus, and higher in the west/coastal/upland region. Its overall median slope is slightly lower. After controlling macroregion and dominant land cover, the partial rank associations are weakly negative; the spatial block bootstrap intervals remain below zero at 0.25° and 0.5°, while the 1 degree elevation interval crosses zero and the slope interval remains narrowly below zero (upper bound approximately -0.008).', '',
        'The LOSO-stability partition shows higher overall median elevation and slope in cluster 2, but within-macroregion contrasts vary in direction. Once macroregion and dominant land cover are controlled, both adjusted associations are close to zero; all three block-width intervals cross zero. The apparent overall terrain contrast therefore does not provide evidence that terrain independently separates the stability clusters.', '',
        'Neither partition should be described as a mountain/lowland classification, a climatic zone map, or a validated environmental boundary. Geographic composition, land cover, irrigation, phenology, climate gradients and spatial autocorrelation remain relevant. The analysis is exploratory and non-causal.', '',
        '## Resolution validation and limitations', '',
        'Copernicus DEM GLO-30 is a digital surface model (DSM), so buildings and vegetation can contribute to elevation. The 9-arcsecond average-resampled surface smooths local relief. In the 674-cell overlap with the earlier native-resolution terrain table, elevation ranks agree closely, while slope is less strongly aligned and has lower values after smoothing. The national slope values must therefore not be compared directly with native 30-m slope values as if they were the same measurement.', '',
        'The underlying LST/NDVI association features use 23 complete winters and are spatially autocorrelated. The spatial block bootstrap addresses spatial resampling only; it is not a temporal confidence interval, hypothesis test, or causal estimate. The daily CHIRPS v3 RNL event timing retains the previously documented ERA5-based temporal disaggregation limitation.', '',
        '## Reproducibility', '',
        'Script: `src/analyze_modis_lst_cluster_terrain_national.py`. Cell-level outputs, cluster profiles, within-stratum profiles, adjusted associations, bootstrap summaries and replicate records are published under `assets/modis_lst_multivariate_patterns/terrain_national_*`. STAC collection: `cop-dem-glo-30`; GTI index: the public Digital Atlas Copernicus DEM GLO-30 index. Source DOI: [10.5270/ESA-c5d3d65](https://doi.org/10.5270/ESA-c5d3d65).',
    ]
    report_path = WEB / 'MODIS_LST_CLUSTER_TERRAIN_NATIONAL.md'
    report_path.write_text('\n'.join(report) + '\n', encoding='utf-8')
    print('CELLS', len(cells), 'VALID', int(cells.terrain_valid.sum()))
    print('PROFILES\n', profile_frame.to_string(index=False))
    print('PARTIAL\n', point_frame.to_string(index=False))
    print('BOOTSTRAP\n', bootstrap_summary.to_string(index=False))
    print('VALIDATION\n', validation.to_string(index=False))
    print('REPORT', report_path)


if __name__ == '__main__':
    main()
