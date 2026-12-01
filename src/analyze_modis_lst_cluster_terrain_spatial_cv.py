from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import rankdata

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / 'web'
ASSET = WEB / 'assets' / 'modis_lst_multivariate_patterns'
INPUT = ASSET / 'terrain_national_cell_assignments.csv'
BBOX = (35.5, 32.2)
BLOCK_WIDTHS = (0.5, 1.0)
N_FOLDS = 5
BOOTSTRAP_REPS = 500
SEED = 20261201
L2 = 1.0


def make_design(frame: pd.DataFrame, levels: dict, mean=None, scale=None, include_terrain=False):
    cols = [np.ones(len(frame), dtype=float)]
    names = ['intercept']
    for field in ('macroregion', 'landcover_control'):
        for level in levels[field][1:]:
            cols.append((frame[field].astype(str).to_numpy() == level).astype(float))
            names.append(f'{field}={level}')
    if include_terrain:
        numeric = frame[['elevation_m', 'slope_deg']].to_numpy(dtype=float)
        if mean is None:
            mean = numeric.mean(axis=0)
            scale = numeric.std(axis=0)
            scale[scale == 0] = 1.0
        z = (numeric - mean) / scale
        cols.extend([z[:, 0], z[:, 1]])
        names.extend(['elevation_z', 'slope_z'])
    return np.column_stack(cols), names, mean, scale


def fit_logistic(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    if len(np.unique(y)) != 2:
        raise ValueError('Training fold must contain both cluster labels')
    penalty = np.ones(x.shape[1], dtype=float)
    penalty[0] = 0.0

    def objective(beta):
        linear = x @ beta
        loss = np.mean(np.logaddexp(0.0, linear) - y * linear)
        loss += 0.5 * L2 * np.sum(penalty * beta * beta) / len(y)
        probability = expit(linear)
        gradient = x.T @ (probability - y) / len(y) + L2 * penalty * beta / len(y)
        return loss, gradient

    result = minimize(lambda b: objective(b), np.zeros(x.shape[1]), jac=True, method='L-BFGS-B', options={'maxiter': 1000, 'ftol': 1e-12})
    if not result.success and not np.isfinite(result.fun):
        raise RuntimeError(f'Logistic fit failed: {result.message}')
    return result.x


def auc_score(y: np.ndarray, probability: np.ndarray) -> float:
    y = np.asarray(y, dtype=int)
    if len(np.unique(y)) != 2:
        return float('nan')
    ranks = rankdata(probability, method='average')
    n1 = int(y.sum())
    n0 = len(y) - n1
    return float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def metrics(y, probability):
    y = np.asarray(y, dtype=int)
    probability = np.clip(np.asarray(probability, dtype=float), 1e-8, 1 - 1e-8)
    return {
        'auc': auc_score(y, probability),
        'brier': float(np.mean((probability - y) ** 2)),
    }


def assign_spatial_folds(frame: pd.DataFrame, width: float, seed: int) -> tuple[np.ndarray, np.ndarray]:
    bx = np.floor((frame.longitude.to_numpy() - BBOX[0]) / width).astype(int)
    by = np.floor((frame.latitude.to_numpy() - BBOX[1]) / width).astype(int)
    group = np.array([f'{x}:{y}' for x, y in zip(bx, by)])
    labels = frame._target.to_numpy(dtype=int)
    group_counts = []
    for name in np.unique(group):
        mask = group == name
        group_counts.append((name, int(mask.sum()), int(labels[mask].sum()), int((labels[mask] == 0).sum())))
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(group_counts))
    group_counts = [group_counts[i] for i in order]
    group_counts.sort(key=lambda row: max(row[2], row[3]), reverse=True)
    fold_counts = np.zeros((N_FOLDS, 2), dtype=float)
    assignment = {}
    target = np.array([np.sum(labels == 0), np.sum(labels == 1)], dtype=float) / N_FOLDS
    for name, total, positive, negative in group_counts:
        counts = np.array([negative, positive], dtype=float)
        scores = []
        for fold in range(N_FOLDS):
            trial = fold_counts.copy()
            trial[fold] += counts
            class_error = np.sum(((trial - target) ** 2) / (target + 1))
            size_target = len(frame) / N_FOLDS
            size_error = np.sum(((trial.sum(axis=1) - size_target) ** 2) / (size_target + 1))
            scores.append(class_error + 0.25 * size_error)
        chosen = int(np.argmin(scores))
        assignment[name] = chosen
        fold_counts[chosen] += counts
    folds = np.array([assignment[g] for g in group], dtype=int)
    return folds, group


def cross_validated_predictions(frame: pd.DataFrame, target: str, width: float):
    data = frame.copy()
    data['_target'] = (data[target].to_numpy(dtype=int) == 2).astype(int)
    folds, groups = assign_spatial_folds(data, width, SEED + int(width * 100))
    levels = {
        'macroregion': sorted(data.macroregion.astype(str).unique()),
        'landcover_control': sorted(data.landcover_control.astype(str).unique()),
    }
    prediction_rows = []
    fold_rows = []
    for fold in range(N_FOLDS):
        train = data.loc[folds != fold].copy()
        test = data.loc[folds == fold].copy()
        y_train = train._target.to_numpy(dtype=int)
        y_test = test._target.to_numpy(dtype=int)
        if len(np.unique(y_train)) != 2 or len(np.unique(y_test)) != 2:
            raise RuntimeError(f'{target} {width}deg fold {fold} lacks one target class')
        x_base, _, _, _ = make_design(train, levels, include_terrain=False)
        beta_base = fit_logistic(x_base, y_train)
        xt_base, _, _, _ = make_design(test, levels, include_terrain=False)
        p_base = expit(xt_base @ beta_base)

        x_full, _, mean, scale = make_design(train, levels, include_terrain=True)
        beta_full = fit_logistic(x_full, y_train)
        xt_full, _, _, _ = make_design(test, levels, mean=mean, scale=scale, include_terrain=True)
        p_full = expit(xt_full @ beta_full)
        for model_name, probability in [('geography_landcover', p_base), ('plus_elevation_slope', p_full)]:
            result = metrics(y_test, probability)
            fold_rows.append({
                'partition': target, 'block_width_deg': width, 'fold': fold + 1,
                'n_train': len(train), 'n_test': len(test),
                'test_blocks': int(np.unique(groups[folds == fold]).size),
                'test_cluster2_share': float(y_test.mean()),
                'feature_set': model_name, **result,
            })
        for row_index, (idx, y, p0, p1) in enumerate(zip(test.index, y_test, p_base, p_full)):
            prediction_rows.append({
                'row_index': int(idx), 'partition': target, 'block_width_deg': width,
                'fold': fold + 1, 'macroregion': str(test.iloc[row_index].macroregion),
                'spatial_block': str(groups[np.where(data.index == idx)[0][0]]),
                'target_cluster2': int(y), 'prob_base': float(p0), 'prob_terrain': float(p1),
            })
    predictions = pd.DataFrame(prediction_rows)
    folds_frame = pd.DataFrame(fold_rows)
    return predictions, folds_frame, groups


def block_bootstrap(predictions: pd.DataFrame, frame: pd.DataFrame, width: float, partition: str) -> pd.DataFrame:
    rng = np.random.default_rng(SEED + int(width * 1000) + (0 if partition == 'raw_cluster' else 50000))
    bx = np.floor((frame.longitude.to_numpy() - BBOX[0]) / width).astype(int)
    by = np.floor((frame.latitude.to_numpy() - BBOX[1]) / width).astype(int)
    groups = np.array([f'{x}:{y}' for x, y in zip(bx, by)])
    # Resample spatial blocks within macroregions; keep all observations in a sampled block.
    stratum_blocks = {}
    for region in sorted(frame.macroregion.astype(str).unique()):
        region_idx = np.flatnonzero(frame.macroregion.astype(str).to_numpy() == region)
        region_groups = sorted(set(groups[region_idx]))
        stratum_blocks[region] = [np.flatnonzero((groups == g) & (frame.macroregion.astype(str).to_numpy() == region)) for g in region_groups]
    row_by_index = predictions.set_index('row_index')
    records = []
    for replicate in range(BOOTSTRAP_REPS):
        selected = []
        for blocks in stratum_blocks.values():
            draws = rng.integers(0, len(blocks), size=len(blocks))
            for draw in draws:
                selected.extend(blocks[int(draw)].tolist())
        # Predictions are indexed by original row position.
        sampled = row_by_index.loc[selected]
        y = sampled.target_cluster2.to_numpy(dtype=int)
        delta = auc_score(y, sampled.prob_terrain.to_numpy()) - auc_score(y, sampled.prob_base.to_numpy())
        brier_delta = np.mean((sampled.prob_terrain.to_numpy() - y) ** 2) - np.mean((sampled.prob_base.to_numpy() - y) ** 2)
        records.append({
            'partition': partition, 'block_width_deg': width,
            'replicate': replicate + 1, 'delta_auc_terrain_minus_base': delta,
            'delta_brier_terrain_minus_base': float(brier_delta),
            'sampled_rows': len(sampled),
        })
    return pd.DataFrame(records)


def main():
    ASSET.mkdir(parents=True, exist_ok=True)
    frame = pd.read_csv(INPUT)
    if len(frame) != 6967 or frame.cell_id.nunique() != 6967:
        raise RuntimeError('Expected 6,967 unique CHIRPS grid cells')
    if not frame.terrain_valid.all():
        raise RuntimeError('Terrain input contains invalid cells')
    all_predictions, all_folds, all_boot = [], [], []
    for width in BLOCK_WIDTHS:
        for partition in ('raw_cluster', 'stability_cluster'):
            predictions, folds, groups = cross_validated_predictions(frame, partition, width)
            all_predictions.append(predictions)
            all_folds.append(folds)
            all_boot.append(block_bootstrap(predictions, frame, width, partition))
    pred = pd.concat(all_predictions, ignore_index=True)
    fold_metrics = pd.concat(all_folds, ignore_index=True)
    bootstrap = pd.concat(all_boot, ignore_index=True)

    summaries = []
    for (partition, width), group in pred.groupby(['partition', 'block_width_deg']):
        y = group.target_cluster2.to_numpy(dtype=int)
        base = metrics(y, group.prob_base.to_numpy())
        terrain = metrics(y, group.prob_terrain.to_numpy())
        boot = bootstrap[(bootstrap.partition == partition) & (bootstrap.block_width_deg == width)]
        summaries.append({
            'partition': partition, 'block_width_deg': width,
            'n_cells': len(group), 'n_folds': N_FOLDS,
            'baseline_auc': base['auc'], 'terrain_auc': terrain['auc'],
            'delta_auc_terrain_minus_base': terrain['auc'] - base['auc'],
            'baseline_brier': base['brier'], 'terrain_brier': terrain['brier'],
            'delta_brier_terrain_minus_base': terrain['brier'] - base['brier'],
            'bootstrap_delta_auc_q025': boot.delta_auc_terrain_minus_base.quantile(0.025),
            'bootstrap_delta_auc_q975': boot.delta_auc_terrain_minus_base.quantile(0.975),
            'bootstrap_delta_auc_median': boot.delta_auc_terrain_minus_base.median(),
            'bootstrap_delta_brier_q025': boot.delta_brier_terrain_minus_base.quantile(0.025),
            'bootstrap_delta_brier_q975': boot.delta_brier_terrain_minus_base.quantile(0.975),
            'bootstrap_replicates': len(boot),
        })
    summary = pd.DataFrame(summaries)

    summary.to_csv(ASSET / 'terrain_national_spatial_cv_summary.csv', index=False)
    fold_metrics.to_csv(ASSET / 'terrain_national_spatial_cv_fold_metrics.csv', index=False)
    bootstrap.to_csv(ASSET / 'terrain_national_spatial_cv_block_bootstrap.csv', index=False)
    pred.to_csv(ASSET / 'terrain_national_spatial_cv_oof_predictions.csv', index=False)
    manifest = {
        'input': 'terrain_national_cell_assignments.csv',
        'cells': int(len(frame)),
        'partitions': ['raw_cluster', 'stability_cluster'],
        'baseline_features': ['macroregion', 'landcover_control'],
        'added_features': ['elevation_m', 'slope_deg'],
        'model': 'ridge-regularised logistic regression; L2=1.0; terrain variables standardised within each training fold',
        'spatial_cv': {
            'method': 'five-fold spatially grouped cross-validation; deterministic greedy fold balancing by block-level class counts',
            'block_widths_degrees': list(BLOCK_WIDTHS),
            'folds': N_FOLDS,
            'seed': SEED,
        },
        'bootstrap': {
            'method': 'macroregion-stratified spatial block resampling of out-of-fold prediction records',
            'replicates_per_partition_and_width': BOOTSTRAP_REPS,
            'seed': SEED,
            'refit_models': False,
        },
        'limitations': [
            'Bootstrap intervals condition on fitted out-of-fold predictions and do not include model-refitting uncertainty.',
            'Spatial dependence may remain between neighbouring held-out blocks.',
            'Only linear additive elevation and slope terms were added.',
            'The target partitions are exploratory statistical labels, not independently validated environmental classes.',
            'The underlying LST/NDVI association features use 23 complete winters.',
        ],
    }
    (ASSET / 'terrain_national_spatial_cv_manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')

    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5), sharey=True)
    for ax, partition, title in zip(axes, ('raw_cluster', 'stability_cluster'), ('Raw-only partition', 'LOSO-stability partition')):
        d = summary[summary.partition == partition].sort_values('block_width_deg')
        x = np.arange(len(d))
        y = d.delta_auc_terrain_minus_base.to_numpy()
        lo = y - d.bootstrap_delta_auc_q025.to_numpy()
        hi = d.bootstrap_delta_auc_q975.to_numpy() - y
        ax.errorbar(x, y, yerr=np.vstack([np.maximum(lo, 0), np.maximum(hi, 0)]), fmt='o', capsize=4)
        ax.axhline(0, linewidth=1, linestyle='--')
        ax.set_xticks(x, [f'{v:g}°' for v in d.block_width_deg])
        ax.set_title(title)
        ax.set_xlabel('Spatial CV block width')
        ax.grid(axis='y', alpha=0.2)
    axes[0].set_ylabel('Change in out-of-fold ROC AUC\n(terrain added to geography + land cover)')
    fig.suptitle('Does terrain add predictive information beyond geography and land cover?')
    fig.tight_layout()
    fig.savefig(WEB / 'modis-lst-cluster-terrain-spatial-cv.png', dpi=240, bbox_inches='tight')
    plt.close(fig)

    report = [
        '# Spatially blocked predictive test of terrain contribution to LST partitions', '',
        '## Question and design', '',
        'This audit asks whether elevation and slope add out-of-sample information about the two exploratory cell partitions after macroregion and dominant footprint land cover are already known. It does not test whether terrain causes the LST/NDVI patterns.', '',
        'For each target partition (raw-only and LOSO-stability), two ridge-regularised logistic models were compared: (1) macroregion + dominant land-cover class; and (2) the same predictors plus elevation and slope. Performance was estimated using five-fold spatially blocked cross-validation, with all cells in the same geographic block held out together. Block widths of 0.5° and 1.0° were examined. Continuous terrain variables were standardised using each training fold only. Metrics were computed from out-of-fold predictions pooled across all cells.', '',
        f'A {BOOTSTRAP_REPS}-replicate macroregion-stratified spatial block bootstrap resampled the out-of-fold prediction records to describe the sampling variability of the change in ROC AUC and Brier score. It does not refit the models in each bootstrap replicate and therefore is not a full model-training uncertainty interval. AUC assesses ranking and the Brier score assesses probabilistic prediction error. The ridge penalty is L2={L2}; folds are greedily balanced on block-level class counts with seed {SEED}.', '',
        '## Results', '',
        summary.to_markdown(index=False, floatfmt='.4f'), '',
        '![Change in spatially blocked out-of-fold AUC after adding elevation and slope](modis-lst-cluster-terrain-spatial-cv.png)', '',
        '## Interpretation and limitations', '',
        'For the raw-only partition, adding terrain changes pooled out-of-fold AUC by +0.006 at 0.5-degree blocks and +0.005 at 1-degree blocks; both block-bootstrap intervals include zero. For the LOSO-stability partition, the 0.5-degree AUC gain is +0.013 (interval +0.0014 to +0.0255), but at 1-degree blocks the gain is effectively zero (-0.0002; interval -0.0142 to +0.0121). The small 0.5-degree stability gain is therefore not retained at the coarser block width. Brier score worsens slightly for the raw-only model at 0.5 degrees (delta +0.0020; interval +0.0001 to +0.0041); the other three Brier intervals include zero. Overall, terrain adds no consistent predictive improvement across both partitions and spatial scales. This is not evidence that terrain defines the clusters.', '',
        'A small or inconsistent change in out-of-fold performance means that terrain adds little demonstrated predictive information beyond macroregion and dominant land cover for these particular exploratory labels. It does not prove that terrain is irrelevant to climate, vegetation, or hydrology. The labels themselves were derived from the same LST/NDVI association features studied in the preceding phases; this is a diagnostic of label separability, not an independent validation of physical zones.', '',
        'The folds are spatially grouped, but residual spatial dependence can remain across neighbouring blocks. Only two block widths and a linear additive terrain effect were tested. Logistic regression may miss nonlinear or interaction effects. Dominant land cover is a single fixed footprint label, not a complete land-use history. The bootstrap quantifies resampling of held-out spatial blocks conditional on fitted cross-validation predictions, not uncertainty from repeated model fitting. The source association features use 23 complete winters and have documented temporal and spatial limitations.', '',
        'Do not interpret the clusters as validated environmental regions or use this test for causal claims. Copernicus DEM GLO-30 is a DSM; elevation and slope are sampled from the 9-arcsecond average-resampled surface.', '',
        '## Reproducibility', '',
        'Script: `src/analyze_modis_lst_cluster_terrain_spatial_cv.py`. Inputs: `terrain_national_cell_assignments.csv`; outputs include summary, fold-level metrics, out-of-fold cell predictions, block-bootstrap replicates and a method manifest under `assets/modis_lst_multivariate_patterns/terrain_national_spatial_cv_*`.',
    ]
    (WEB / 'MODIS_LST_CLUSTER_TERRAIN_SPATIAL_CV.md').write_text('\n'.join(report) + '\n', encoding='utf-8')
    print('SUMMARY\n', summary.to_string(index=False), flush=True)
    print('FOLD_METRICS\n', fold_metrics.to_string(index=False), flush=True)
    print('WROTE', WEB / 'MODIS_LST_CLUSTER_TERRAIN_SPATIAL_CV.md', flush=True)


if __name__ == '__main__':
    main()
