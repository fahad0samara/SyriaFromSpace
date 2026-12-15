from pathlib import Path
import csv,collections,re,json,subprocess,datetime
R=Path.cwd(); inv=list(csv.DictReader((R/'catalog/file_inventory.csv').open(encoding='utf-8-sig'))); byfolder=collections.defaultdict(list)
for x in inv: byfolder[x['folder']].append(x)
tracked=set(subprocess.check_output(['git','ls-files'],text=True).splitlines())
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
updated=0
for p in R.rglob('README.md'):
 rel=p.relative_to(R).as_posix()
 if rel in tracked or not any(rel.startswith(x+'/') for x in ['data','outputs','src','web','tests','national_database']): continue
 folder=p.parent.relative_to(R).as_posix(); items=byfolder.get(folder,[])
 recursive=[x for x in inv if x['path'].startswith(folder+'/')]
 folder_parts=folder.split('/')
 subdirs=sorted({x['path'].split('/')[len(folder_parts)] for x in recursive if len(x['path'].split('/'))>len(folder_parts)+1})
 lines=p.read_text(encoding='utf-8',errors='replace').splitlines()
 for i,line in enumerate(lines):
  if line.startswith('## ') and i+4<len(lines) and ('\u0627\u0644\u062c\u0631\u062f' in line or 'inventory' in line.lower()):
   # update count, size and timestamp lines in this local inventory block
   for j in range(i+1,min(i+5,len(lines))):
    if 'bytes' in lines[j]: lines[j]=re.sub(r': [\d,]+ bytes$',f': {sum(int(x["size_bytes"]) for x in items):,} bytes',lines[j])
    elif re.search(r': [\d,]+$',lines[j]) and j==i+2: lines[j]=re.sub(r': [\d,]+$',f': {len(items):,}',lines[j])
    elif 'T' in lines[j] and '+' in lines[j]: lines[j]=re.sub(r': .*$',f': {now}',lines[j])
   # Add/refresh recursive scope so parent READMEs do not report zero when products live in subfolders.
   recursive_lines=[f'- Recursive files (including subfolders): {len(recursive)}',f'- Immediate subfolders: {', '.join(subdirs) if subdirs else 'none'}',f'- Recursive size: {sum(int(x["size_bytes"]) for x in recursive):,} bytes']
   existing={line.split(':',1)[0] for line in lines if line.startswith('- Recursive files') or line.startswith('- Immediate subfolders') or line.startswith('- Recursive size')}
   for label in ['- Recursive files','- Immediate subfolders','- Recursive size']:
    for j,line in enumerate(lines):
     if line.startswith(label):
      k=label.split(':')[0]; repl=next(z for z in recursive_lines if z.startswith(k)); lines[j]=repl; break
    else:
     insert_at=next((j+1 for j,line in enumerate(lines) if 'bytes' in line),len(lines))
     repl=next(z for z in recursive_lines if z.startswith(label)); lines.insert(insert_at,repl)
   updated+=1; break
 p.write_text('\n'.join(lines)+'\n',encoding='utf-8')
# status summary table replace
s=json.loads((R/'catalog/inventory_summary.json').read_text(encoding='utf-8'))
status=R/'docs/STATUS.md'; t=status.read_text(encoding='utf-8')
t=t.replace('Dataset-folder records: **13**',f"Dataset-folder records: **{s['dataset_registry_rows']}**")
start=t.find('| Area | Files | Size (MiB) |')
if start>=0:
 end=t.find('\n\n',start)
 table='| Area | Files | Size (MiB) |\n|---|---:|---:|\n'
 for k,v in s['by_area'].items(): table+=f"| {k} | {v['files']:,} | {v['bytes']/1024**2:.2f} |\n"
 t=t[:start]+table.rstrip()+t[end:]
status.write_text(t,encoding='utf-8')
# add audit report link to root README and status details
p=R/'README.md'; t=p.read_text(encoding='utf-8')
if 'REORGANIZATION_AUDIT_2026-12-14.md' not in t:
 t=t.replace('- **Current status:** [docs/STATUS.md](docs/STATUS.md)', '- **Current status:** [docs/STATUS.md](docs/STATUS.md)\n- **Latest organization audit:** [docs/REORGANIZATION_AUDIT_2026-12-14.md](docs/REORGANIZATION_AUDIT_2026-12-14.md)')
p.write_text(t,encoding='utf-8')
print(json.dumps({'folder_readmes_refreshed':updated,'inventory_files':s['files'],'dataset_records':s['dataset_registry_rows'],'status_table_rows':len(s['by_area'])},ensure_ascii=False))
