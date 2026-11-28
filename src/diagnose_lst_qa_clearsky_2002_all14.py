from pathlib import Path
from collections import defaultdict
import numpy as np
import pandas as pd
import geopandas as gpd
import planetary_computer
import rasterio
from rasterio.mask import raster_geometry_mask
from pystac_client import Client
from shapely.geometry import box

ROOT = Path.cwd()
OUT_DAILY = ROOT / "outputs/reports/modis_lst_qa_clearsky_2002_all14_daily.csv"
OUT_SUMMARY = ROOT / "outputs/reports/modis_lst_qa_clearsky_2002_all14_summary.csv"
TARGET = ["Al-Hasakeh", "Aleppo", "Ar-Raqqa", "As-Sweida", "Damascus", "Dar'a", "Deir-ez-Zor", "Hama", "Homs", "Idleb", "Lattakia", "Quneitra", "Rural Damascus", "Tartous"]
COLLECTION = "modis-11A2-061"
START, END = "2002-10-01", "2003-04-30"
LUT = np.unpackbits(np.arange(256, dtype=np.uint8)[:, None], axis=1).sum(axis=1)

def empty_stats():
    return {
        "inside": 0, "lst_valid": 0, "qa_accepted": 0, "qa_reviewed": 0, "qa_reviewed_from_01": 0,
        "mandatory_00": 0, "mandatory_01": 0, "mandatory_10": 0, "mandatory_11": 0,
        "data_quality_00": 0, "data_quality_01": 0, "data_quality_10": 0, "data_quality_11": 0,
        "emissivity_00": 0, "emissivity_01": 0, "emissivity_10": 0, "emissivity_11": 0,
        "lst_error_00": 0, "lst_error_01": 0, "lst_error_10": 0, "lst_error_11": 0,
        "fail_mandatory": 0, "fail_data_quality": 0, "fail_emissivity": 0, "fail_lst_error": 0,
        "clear_valid": 0, "clear_sum_days": 0,
        "clear_valid_with_lst": 0, "clear_sum_days_with_lst": 0,
    }

def accumulate(s, inside, lst, qc, clear):
    s["inside"] += int(inside.sum())
    valid = inside & (lst >= 7500)
    q = qc[valid].astype(np.uint8)
    s["lst_valid"] += int(valid.sum())
    if q.size:
        mandatory = q & 3
        data_quality = (q >> 2) & 3
        emissivity = (q >> 4) & 3
        lst_error = (q >> 6) & 3
        for code, label in enumerate(["00", "01", "10", "11"]):
            s[f"mandatory_{label}"] += int((mandatory == code).sum())
            s[f"data_quality_{label}"] += int((data_quality == code).sum())
            s[f"emissivity_{label}"] += int((emissivity == code).sum())
            s[f"lst_error_{label}"] += int((lst_error == code).sum())
        fail_m = mandatory != 0
        fail_d = data_quality != 0
        fail_e = emissivity > 1
        fail_l = lst_error > 1
        good = ~(fail_m | fail_d | fail_e | fail_l)
        # QA=01 is explicitly a "produced, other quality" class; retain only
        # pixels whose detailed data-quality, emissivity and LST-error fields pass.
        reviewed = (mandatory <= 1) & (data_quality == 0) & (emissivity <= 1) & (lst_error <= 1)
        reviewed_01 = (mandatory == 1) & (data_quality == 0) & (emissivity <= 1) & (lst_error <= 1)
        s["qa_accepted"] += int(good.sum())
        s["qa_reviewed"] += int(reviewed.sum())
        s["qa_reviewed_from_01"] += int(reviewed_01.sum())
        s["fail_mandatory"] += int(fail_m.sum())
        s["fail_data_quality"] += int(fail_d.sum())
        s["fail_emissivity"] += int(fail_e.sum())
        s["fail_lst_error"] += int(fail_l.sum())
    cv = inside & (clear > 0)  # zero is the COG/product fill value for clear-sky layers
    if cv.any():
        counts = LUT[clear[cv]]
        s["clear_valid"] += int(cv.sum())
        s["clear_sum_days"] += int(counts.sum())
    cv_lst = cv & valid
    if cv_lst.any():
        counts_lst = LUT[clear[cv_lst]]
        s["clear_valid_with_lst"] += int(cv_lst.sum())
        s["clear_sum_days_with_lst"] += int(counts_lst.sum())

def pct(n, d):
    return 100.0 * n / d if d else np.nan

def emit(prefix, s):
    out = {f"{prefix}_{k}": v for k, v in s.items()}
    out[f"{prefix}_lst_availability_pct"] = pct(s["lst_valid"], s["inside"])
    out[f"{prefix}_qa_acceptance_pct"] = pct(s["qa_accepted"], s["lst_valid"])
    out[f"{prefix}_qa_reviewed_pct"] = pct(s["qa_reviewed"], s["lst_valid"])
    out[f"{prefix}_qa_reviewed_from_01_pct"] = pct(s["qa_reviewed_from_01"], s["lst_valid"])
    out[f"{prefix}_clear_valid_pct_of_inside"] = pct(s["clear_valid"], s["inside"])
    out[f"{prefix}_mean_clear_days_valid_pixels"] = s["clear_sum_days"] / s["clear_valid"] if s["clear_valid"] else np.nan
    out[f"{prefix}_mean_clear_days_paired_lst"] = s["clear_sum_days_with_lst"] / s["clear_valid_with_lst"] if s["clear_valid_with_lst"] else np.nan
    return out

print("DIAGNOSTIC_START_2002", START, END, flush=True)
bound = gpd.read_file(ROOT / "data/external/hdx_cod_ab_syr/syr_admin1.geojson")
bound = bound[bound.adm1_name.isin(TARGET)].copy()
cat = Client.open("https://planetarycomputer.microsoft.com/api/stac/v1")
items = list(cat.search(collections=[COLLECTION], bbox=[35.5,32.3,42.4,37.4],
                        datetime=f"{START}/{END}", limit=1000).items())
items = [i for i in items if i.id.startswith("MOD11A2.") and i.properties.get("platform") == "terra"]
items.sort(key=lambda i: (i.properties.get("start_datetime", ""), i.id))
if len(items) != 54:
    raise RuntimeError(f"Expected 54 Terra tile-items; got {len(items)}")
by_date = defaultdict(list)
for item in items:
    by_date[item.properties["start_datetime"][:10]].append(item)
if len(by_date) != 27 or any(len(v) != 2 for v in by_date.values()):
    raise RuntimeError(f"Expected 27 dates x 2 tiles; got {len(by_date)} dates with counts {[len(v) for v in by_date.values()]}")
print("STAC_QA_PASS", "items", len(items), "dates", len(by_date), "platforms", sorted({i.properties.get("platform") for i in items}), flush=True)

daily_rows = []
for date_index, (date, date_items) in enumerate(sorted(by_date.items()), 1):
    stats = {name: {"day": empty_stats(), "night": empty_stats()} for name in TARGET}
    for item in date_items:
        signed = planetary_computer.sign(item)
        required = ["LST_Day_1km", "QC_Day", "Clear_sky_days",
                    "LST_Night_1km", "QC_Night", "Clear_sky_nights"]
        missing = [k for k in required if k not in signed.assets]
        if missing:
            raise RuntimeError(f"Missing assets {missing} in {item.id}")
        with rasterio.open(signed.assets["LST_Day_1km"].href) as d, \
             rasterio.open(signed.assets["QC_Day"].href) as qd, \
             rasterio.open(signed.assets["Clear_sky_days"].href) as cd, \
             rasterio.open(signed.assets["LST_Night_1km"].href) as n, \
             rasterio.open(signed.assets["QC_Night"].href) as qn, \
             rasterio.open(signed.assets["Clear_sky_nights"].href) as cn:
            ref = (d.crs, d.transform, d.width, d.height)
            for label, ds in [("QC_Day", qd), ("Clear_sky_days", cd), ("LST_Night", n),
                              ("QC_Night", qn), ("Clear_sky_nights", cn)]:
                if (ds.crs, ds.transform, ds.width, ds.height) != ref:
                    raise RuntimeError(f"Grid mismatch {item.id}: {label}")
            geoms = bound.to_crs(d.crs)
            for _, row in geoms.iterrows():
                if not row.geometry.intersects(box(*d.bounds)):
                    continue
                try:
                    geom_mask, _, window = raster_geometry_mask(d, [row.geometry], crop=True)
                except ValueError:
                    continue
                inside = ~geom_mask
                if not inside.any():
                    continue
                arrays = {
                    "day": (d.read(1, window=window, masked=False),
                            qd.read(1, window=window, masked=False),
                            cd.read(1, window=window, masked=False)),
                    "night": (n.read(1, window=window, masked=False),
                              qn.read(1, window=window, masked=False),
                              cn.read(1, window=window, masked=False)),
                }
                for period, (lst, qc, clear) in arrays.items():
                    if not (lst.shape == qc.shape == clear.shape == inside.shape):
                        raise RuntimeError(f"Window shape mismatch {item.id} {row.adm1_name} {period}")
                    accumulate(stats[row.adm1_name][period], inside, lst, qc, clear)
    for name in TARGET:
        row = {"date": date, "winter_season": "2002-03", "adm1_name": name}
        row.update(emit("day", stats[name]["day"]))
        row.update(emit("night", stats[name]["night"]))
        daily_rows.append(row)
    if date_index % 5 == 0 or date_index == 27:
        print("DATE_PROGRESS", date_index, "/ 27", date, flush=True)

daily = pd.DataFrame(daily_rows)
OUT_DAILY.parent.mkdir(parents=True, exist_ok=True)
daily.to_csv(OUT_DAILY, index=False, float_format="%.4f")

summary_rows = []
for name, group in daily.groupby("adm1_name", sort=False):
    row = {"winter_season": "2002-03", "adm1_name": name, "composite_dates": int(group.date.nunique())}
    for period in ["day", "night"]:
        for key in ["inside", "lst_valid", "qa_accepted", "qa_reviewed", "qa_reviewed_from_01", "mandatory_00", "mandatory_01", "mandatory_10", "mandatory_11",
                    "data_quality_00", "data_quality_01", "data_quality_10", "data_quality_11",
                    "emissivity_00", "emissivity_01", "emissivity_10", "emissivity_11",
                    "lst_error_00", "lst_error_01", "lst_error_10", "lst_error_11",
                    "fail_mandatory", "fail_data_quality", "fail_emissivity", "fail_lst_error",
                    "clear_valid", "clear_sum_days", "clear_valid_with_lst", "clear_sum_days_with_lst"]:
            row[f"{period}_{key}"] = int(group[f"{period}_{key}"].sum())
        row[f"{period}_lst_availability_pct"] = pct(row[f"{period}_lst_valid"], row[f"{period}_inside"])
        row[f"{period}_qa_acceptance_pct"] = pct(row[f"{period}_qa_accepted"], row[f"{period}_lst_valid"])
        row[f"{period}_qa_reviewed_pct"] = pct(row[f"{period}_qa_reviewed"], row[f"{period}_lst_valid"])
        row[f"{period}_qa_reviewed_from_01_pct"] = pct(row[f"{period}_qa_reviewed_from_01"], row[f"{period}_lst_valid"])
        row[f"{period}_clear_valid_pct_of_inside"] = pct(row[f"{period}_clear_valid"], row[f"{period}_inside"])
        row[f"{period}_mean_clear_days_valid_pixels"] = row[f"{period}_clear_sum_days"] / row[f"{period}_clear_valid"] if row[f"{period}_clear_valid"] else np.nan
        row[f"{period}_mean_clear_days_paired_lst"] = row[f"{period}_clear_sum_days_with_lst"] / row[f"{period}_clear_valid_with_lst"] if row[f"{period}_clear_valid_with_lst"] else np.nan
    summary_rows.append(row)
summary = pd.DataFrame(summary_rows)
summary.to_csv(OUT_SUMMARY, index=False, float_format="%.4f")
if len(daily) != 378 or not (daily.groupby("adm1_name").date.nunique() == 27).all():
    raise RuntimeError("Daily output completeness check failed")
if not (summary.day_qa_accepted <= summary.day_lst_valid).all() or not (summary.night_qa_accepted <= summary.night_lst_valid).all():
    raise RuntimeError("QA accepted counts exceed valid LST counts")
if not (summary.day_qa_reviewed <= summary.day_lst_valid).all() or not (summary.night_qa_reviewed <= summary.night_lst_valid).all():
    raise RuntimeError("Reviewed QA counts exceed valid LST counts")
print("OUTPUT_DAILY", OUT_DAILY, "ROWS", len(daily), flush=True)
print("OUTPUT_SUMMARY", OUT_SUMMARY, "ROWS", len(summary), flush=True)
print("SUMMARY", summary[["adm1_name","day_lst_availability_pct","day_qa_acceptance_pct","day_qa_reviewed_pct","day_qa_reviewed_from_01_pct","day_clear_valid_pct_of_inside","day_mean_clear_days_paired_lst","night_lst_availability_pct","night_qa_acceptance_pct","night_qa_reviewed_pct","night_qa_reviewed_from_01_pct","night_clear_valid_pct_of_inside","night_mean_clear_days_paired_lst"]].to_string(index=False), flush=True)
print("DIAGNOSTIC_COMPLETE_2002_ALL14", flush=True)
