from pathlib import Path
src=Path('src/analyze_chirps_imerg_native_grid.py').read_text(encoding='utf-8-sig')
work="ROOT/'outputs/work/imerg_recovery_20261215'"
src=src.replace("CH=ROOT/'data/processed/chirps_codab_monthly'",f"CH={work}/'chirps_monthly_inputs'")
src=src.replace("IM=ROOT/'data/external/gpm_imerg_final_v07b'", "IM=ROOT/'data/external/gpm_imerg_final_v07b'")
src=src.replace("OUT=ROOT/'outputs/reports'",f"SOURCE_OUT=ROOT/'outputs/reports'\nOUT={work}/'reports'\nOUT.mkdir(parents=True,exist_ok=True)\nWEB={work}/'web'\nWEB.mkdir(parents=True,exist_ok=True)\nDOC={work}/'docs'\nDOC.mkdir(parents=True,exist_ok=True)")
src=src.replace("pd.read_csv(OUT/'chirps_imerg_spatial_comparison_15months_full_syria.csv')", "pd.read_csv(SOURCE_OUT/'chirps_imerg_spatial_comparison_15months_full_syria.csv')")
src=src.replace("fig.savefig(ROOT/'web/chirps-imerg-native-grid.png'", "fig.savefig(WEB/'chirps-imerg-native-grid.png'")
src=src.replace("(ROOT/'docs/CHIRPS_IMERG_NATIVE_GRID.md').write_text", "(DOC/'CHIRPS_IMERG_NATIVE_GRID.md').write_text")
path=Path('tools/audit/rebuild_imerg_native_grid_isolated.py');path.write_text(src,encoding='utf-8')
print('isolated script written',path,'source refs:',"SOURCE_OUT/'chirps_imerg_spatial_comparison_15months_full_syria.csv'" in src,'CH',"chirps_monthly_inputs" in src,'outputs to work only',"OUT=ROOT/'outputs/reports'" not in src)
