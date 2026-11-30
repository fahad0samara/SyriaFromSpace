from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
def test_season_phase_outputs_and_sample_support():
    out=ROOT/"outputs/reports"
    s=pd.read_csv(out/"chirps_imerg_native_season_phase_summary.csv")
    assert set(s.season_phase)=={"Early wet season (Oct-Nov)","Core winter (Dec-Feb)","Late wet season (Mar-Apr)"}
    assert (s.n_cells==1788).all()
    assert (s.n_cell_months.sum()==53640)
    a=s[s.metric=="absolute_difference_mm"].set_index("season_phase")
    assert abs(a.loc["Early wet season (Oct-Nov)","partial_rank_correlation"]-(-0.009067))<1e-5
    assert abs(a.loc["Core winter (Dec-Feb)","partial_rank_correlation"]-0.178386)<1e-5
    assert abs(a.loc["Late wet season (Mar-Apr)","partial_rank_correlation"]-(-0.014971))<1e-5
    b=pd.read_csv(out/"chirps_imerg_native_season_phase_spatial_bootstrap.csv")
    assert len(b)==12
    assert (b.n_bootstrap==200).all()
    assert (b.interval_95_low<=b.interval_95_high).all()
def test_season_phase_publication_assets():
    assert (ROOT/"docs/CHIRPS_IMERG_SEASON_PHASE_SENSITIVITY.md").is_file()
    assert (ROOT/"web/chirps-imerg-native-season-phase-sensitivity.png").is_file()
    assert (ROOT/"web/chirps-imerg-native-season-monthly-stability.png").is_file()
    page=(ROOT/"web/spatial-clusters.html").read_text(encoding="utf-8")
    assert "Seasonal-phase sensitivity of IMERG internal diagnostics" in page
