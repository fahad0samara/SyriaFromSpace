from pathlib import Path
w="ROOT/'outputs/work/imerg_recovery_20261215'"
# Diagnostics script.
s=Path('src/analyze_chirps_imerg_native_diagnostics.py').read_text(encoding='utf-8-sig')
s=s.replace('ROOT=Path(__file__).resolve().parents[1]', 'ROOT=Path(__file__).resolve().parents[2]')
s=s.replace("OUT=ROOT/'outputs/reports'; WEB=ROOT/'web'; DOC=ROOT/'docs'",f"SOURCE_OUT=ROOT/'outputs/reports'\nOUT={w}/'reports'\nWEB={w}/'web'\nDOC={w}/'docs'\nOUT.mkdir(exist_ok=True,parents=True); WEB.mkdir(exist_ok=True,parents=True); DOC.mkdir(exist_ok=True,parents=True)")
Path('tools/audit/rebuild_imerg_native_diagnostics_isolated.py').write_text(s,encoding='utf-8')
# Event concordance script.
s=Path('src/analyze_chirps_imerg_native_grid_events.py').read_text(encoding='utf-8-sig')
s=s.replace('ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/\'outputs/reports\'; WEB=ROOT/\'web\'',f"ROOT=Path(__file__).resolve().parents[2]; SOURCE_OUT=ROOT/'outputs/reports'; OUT={w}/'reports'; WEB={w}/'web'; DOC={w}/'docs'\nOUT.mkdir(exist_ok=True,parents=True); WEB.mkdir(exist_ok=True,parents=True); DOC.mkdir(exist_ok=True,parents=True)")
s=s.replace("old=pd.read_csv(OUT/'chirps_imerg_event_episode_summary.csv')", "old=pd.read_csv(SOURCE_OUT/'chirps_imerg_event_episode_summary.csv')")
s=s.replace("(ROOT/'docs/CHIRPS_IMERG_NATIVE_EVENT_CONCORDANCE.md').write_text", "(DOC/'CHIRPS_IMERG_NATIVE_EVENT_CONCORDANCE.md').write_text")
Path('tools/audit/rebuild_imerg_native_events_isolated.py').write_text(s,encoding='utf-8')
print('Prepared isolated downstream scripts')
