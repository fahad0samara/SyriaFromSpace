from pathlib import Path
import csv,json,datetime,unicodedata
R=Path.cwd(); rows=[]
for p in R.rglob('*'):
 if not p.is_file() or p.suffix.lower() not in {'.md','.py'}: continue
 rel=p.relative_to(R)
 if any(x in rel.parts for x in ['.git','.venv','.cache','__pycache__','.pytest_cache']): continue
 raw=p.read_bytes()
 try: text=raw.decode('utf-8-sig'); encoding='utf-8'
 except UnicodeDecodeError:
  try: text=raw.decode('cp1252'); encoding='cp1252 fallback'
  except Exception: text=''; encoding='undecodable'
 replacements=text.count('\ufffd')
 controls=sum(1 for c in text if unicodedata.category(c)=='Cc' and c not in '\n\r\t')
 status='clean UTF-8' if encoding=='utf-8' and not replacements and not controls else ('contains replacement characters' if replacements else ('legacy non-UTF-8 text' if encoding!='utf-8' else 'contains control characters'))
 rows.append({'path':rel.as_posix(),'extension':p.suffix.lower(),'encoding_detected':encoding,'replacement_char_count':replacements,'control_char_count':controls,'bytes':len(raw),'status':status})
with (R/'catalog'/'text_encoding_audit.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
summary={'generated_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'text_files_scanned':len(rows),'clean_utf8':sum(x['status']=='clean UTF-8' for x in rows),'non_utf8_or_anomalous':sum(x['status']!='clean UTF-8' for x in rows),'issues':[x for x in rows if x['status']!='clean UTF-8']}
(R/'catalog'/'text_encoding_audit_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False,indent=2))
