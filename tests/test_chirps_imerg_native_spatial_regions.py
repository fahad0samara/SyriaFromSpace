from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]

def test_spatial_region_episode_outputs_and_support():
    out=ROOT/"outputs/reports"
    s=pd.read_csv(out/"chirps_imerg_native_region_episode_summary.csv")
    assert len(s)==12
    assert set(s.episode)=={"2002-03","2018-19"}
    assert (s.n_months==7).all()
    assert set(s.n_cells)=={820,619,349}
    assert (s.n_cell_months==s.n_cells*7).all()
    a=s[s.metric=="absolute_difference_mm"]
    north=a[a.macro_region=="Northern and northeastern interior"].set_index("episode")
    assert abs(north.loc["2002-03","partial_rank_correlation"]-0.119078)<1e-5
    assert abs(north.loc["2018-19","partial_rank_correlation"]-0.139031)<1e-5
    b=pd.read_csv(out/"chirps_imerg_native_region_episode_spatial_bootstrap.csv")
    assert len(b)==24 and (b.n_valid_draws==60).all()
    assert (b.interval_95_low<=b.interval_95_high).all()
    assert b.n_blocks.min()>=9

def test_spatial_region_publication_assets():
    assert (ROOT/"docs/CHIRPS_IMERG_SPATIAL_REGION_DIAGNOSTICS.md").is_file()
    assert (ROOT/"web/chirps-imerg-native-region-episode.png").is_file()
    assert (ROOT/"web/chirps-imerg-native-region-monthly.png").is_file()
    page=(ROOT/"web/spatial-clusters.html").read_text(encoding="utf-8")
    assert "Spatial-region diagnostics of IMERG internal uncertainty" in page
