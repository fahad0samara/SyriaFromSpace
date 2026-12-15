from pathlib import Path
import json, subprocess
p=Path('web/assets/unified/app.js')
s=p.read_text(encoding='utf-8')
checks={
 'heatmap_click_listener_registered': "heat.on('plotly_click'" in s,
 'heatmap_listener_removed_before_registration': "heat.removeAllListeners?.('plotly_click')" in s,
 'cell_row_and_column_indices_used': 'point?.pointNumber||point?.pointIndex' in s,
 'season_state_updated_from_cell': 'S.season=season;$(' in s,
 'global_season_selector_synchronized': "$('season').value=season" in s,
 'seasonal_timeline_restored_on_click': "S.timelineMode='seasonal'" in s,
 'selected_governorate_opened_through_shared_handler': 'selectGovernorate(g.code)' in s,
 'bilingual_click_hint_present': 'Click any cell to open that governorate and season together.' in s and 'انقر على أي خلية لفتح المحافظة والموسم معاً.' in s,
 'matrix_season_remembered': 'S.matrixSeason=season' in s,
}
report={
 'feature':'Click a national seasonal anomaly heatmap cell to synchronize governorate and season in the unified explorer',
 'implementation':{
  'event':'Plotly heatmap plotly_click',
  'cell_mapping':'pointNumber [row,column] with pointIndex fallback; row maps to sorted governorate list and column maps to sorted season list',
  'actions':['stop active timeline playback','switch to seasonal mode','set shared season state and main season selector','remember selected matrix season','clear seasonal change/trend map modes','select governorate using the shared application handler'],
  'hint':'Bilingual click hint added below heatmap'
 },
 'static_checks':checks,
 'static_checks_passed':all(checks.values()),
 'browser_runtime_test':'NOT_COMPLETED: local Playwright-driven Edge launch did not return within the remote execution window; no browser pass is claimed.',
 'source_data_modified':False,
 'new_html_page_added':False,
 'files_moved_or_deleted':False,
 'git_commit_or_deploy':False
}
Path('outputs/reports/unified_national_matrix_cell_click_qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
if not report['static_checks_passed']: raise SystemExit('STATIC_CHECK_FAILED')
print('STATIC_CHECKS',sum(checks.values()),'/',len(checks),'PASS')
