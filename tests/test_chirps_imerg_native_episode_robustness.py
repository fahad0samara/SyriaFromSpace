from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
def test_episode_outputs_and_support():
    out=ROOT/"outputs/reports"
    s=pd.read_csv(out/"chirps_imerg_native_episode_summary.csv")
    assert set(s.episode)=={"2002-03","2018-19"}
    assert (s.n_months==7).all() and (s.n_cells==1788).all()
    assert (s.n_cell_months==12516).all()
    a=s[s.metric=="absolute_difference_mm"].set_index("episode")
    assert abs(a.loc["2002-03","partial_rank_correlation"]-0.069844)<1e-5
    assert abs(a.loc["2018-19","partial_rank_correlation"]-0.057230)<1e-5
    loo=pd.read_csv(out/"chirps_imerg_native_episode_leave_one_month_out.csv")
    assert len(loo)==28 and (loo.remaining_months==6).all()
    assert not loo.omitted_month.eq("2012-12").any()
    absolute=loo[loo.metric=="absolute_difference_mm"]
    assert (absolute.partial_rank_correlation>0).all()
    b=pd.read_csv(out/"chirps_imerg_native_episode_spatial_bootstrap.csv")
    assert len(b)==8 and (b.n_bootstrap==100).all()
    assert (b.interval_95_low<=b.interval_95_high).all()
def test_episode_publication_assets():
    assert (ROOT/"docs/CHIRPS_IMERG_EPISODE_ROBUSTNESS.md").is_file()
    assert (ROOT/"web/chirps-imerg-native-episode-sensitivity.png").is_file()
    assert (ROOT/"web/chirps-imerg-native-episode-leave-one-out.png").is_file()
    page=(ROOT/"web/spatial-clusters.html").read_text(encoding="utf-8")
    assert "Episode-specific robustness of IMERG internal diagnostics" in page
