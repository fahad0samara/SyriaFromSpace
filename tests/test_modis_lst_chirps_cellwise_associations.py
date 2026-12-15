from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
ASSET=ROOT/'web/assets/modis_lst_spatial'

def test_cellwise_association_summary():
    d=pd.read_csv(ASSET/'relationship_summary.csv')
    assert len(d)==6
    assert d.cells.min()>6000
    assert (d.median_raw.notna()).all()
    r=d.set_index('relationship')
    assert r.loc['Day-night LST difference -> NDVI','median_raw']<-.4
    assert r.loc['Nighttime LST -> NDVI','median_raw']>.2

def test_bootstrap_table_and_scope():
    d=pd.read_csv(ASSET/'macroregion_landcover_block_bootstrap.csv')
    assert len(d)==96
    assert set(d.block_width_degrees)=={.5}
    assert set(d.bootstrap_replicates)<= {0,500}
    assert (d.spatial_blocks>=1).all()
