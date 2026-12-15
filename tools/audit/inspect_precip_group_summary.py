from pathlib import Path
import pandas as pd
for f in ['data/external/gpm_imerg_final_v07b','data/external/nasa_power_merra2_monthly_syria','data/external/chirps_v3_daily_rnl_syria']:
 p=Path(f); files=[x for x in p.rglob('*') if x.is_file()] if p.exists() else [];print('\nDIR',f,'files',len(files),'bytes',sum(x.stat().st_size for x in files));
 for x in files[:12]:print(' ',x.relative_to(p),x.stat().st_size)
print('\nMERRA outputs')
for f in sorted(Path('outputs/reports').glob('*merra2*')):
 if f.is_file():
  print('\n',f.name,f.stat().st_size)
  if f.suffix=='.csv':
   d=pd.read_csv(f);print(d.shape,list(d.columns));print(d.head(2).to_string(index=False))
  elif f.suffix=='.json':print(f.read_text(encoding='utf-8-sig')[:1000])
print('\nIMERG key files')
for pat in ['chirps_imerg_native_0p1deg_summary.json','chirps_imerg_native_event_episode_summary.csv','chirps_imerg_native_episode_summary.csv','chirps_imerg_event_episode_summary.csv']:
 f=Path('outputs/reports')/pat
 if f.exists():print('\n',pat, f.read_text(encoding='utf-8-sig')[:5000] if f.suffix=='.json' else pd.read_csv(f).to_string(index=False))
