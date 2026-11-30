from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
def test_intensity_definition_outputs_are_complete():
    out=ROOT/"outputs/reports"
    p=pd.read_csv(out/"chirps_imerg_intensity_definition_partial_rank.csv")
    assert set(p.intensity_definition)=={"IMERG","CHIRPS","Two-product mean"}
    assert set(p.metric)=={"absolute_difference_mm","relative_absolute_difference"}
    assert (p.n==26820).all()
    assert p.partial_rank_correlation.notna().all()
    b=pd.read_csv(out/"chirps_imerg_intensity_definition_spatial_bootstrap.csv")
    assert len(b)==12
    assert (b.n_bootstrap==60).all()
    assert (b.interval_95_low<=b.interval_95_high).all()
def test_intensity_definition_publication_assets_exist():
    assert (ROOT/"docs/CHIRPS_IMERG_INTENSITY_STRATIFICATION_SENSITIVITY.md").is_file()
    assert (ROOT/"web/chirps-imerg-intensity-definition-sensitivity.png").is_file()
    page=(ROOT/"web/spatial-clusters.html").read_text(encoding="utf-8")
    assert "Sensitivity to precipitation-intensity definition" in page
