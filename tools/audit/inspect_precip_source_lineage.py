from pathlib import Path
import pandas as pd
for f in ['data/external/gpm_imerg_final_v07b/README.md','data/external/nasa_power_merra2_monthly_syria/README.md','docs/DATA_SOURCES.md']:
 p=Path(f);print('\n###',f,p.exists());
 if p.exists():print(p.read_text(encoding='utf-8-sig')[:10000])
for f in ['catalog/dataset_source_details.csv','catalog/dataset_processing_graph.csv','catalog/product_script_lineage.csv']:
 p=Path(f);print('\n###',f,p.exists());
 if p.exists():
  d=pd.read_csv(p);print('cols',list(d.columns),'shape',d.shape)
  for c in d.columns:
   if d[c].astype(str).str.contains('imerg|merra2|nasa_power',case=False,na=False).any():
    print(d[d[c].astype(str).str.contains('imerg|merra2|nasa_power',case=False,na=False)].head(60).to_string(index=False));break
