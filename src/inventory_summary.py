import csv,collections,statistics,json
p='outputs/reports/winter_scene_inventory.csv'
with open(p,encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
groups=collections.defaultdict(list)
for r in rows: groups[(r['winter'],r['collection'])].append(r)
out=[]
for (w,c),rr in sorted(groups.items()):
 vals=[float(r['cloud_percent']) for r in rr if r.get('cloud_percent') not in ('','None')]
 out.append({'winter':w,'collection':c,'count':len(rr),'cloud_mean':round(statistics.mean(vals),2) if vals else None,'cloud_median':round(statistics.median(vals),2) if vals else None,'cloud_lt20':sum(v<20 for v in vals),'cloud_lt10':sum(v<10 for v in vals),'platforms':dict(collections.Counter(r['platform'] for r in rr))})
with open('outputs/reports/winter_inventory_summary.json','w') as f: json.dump(out,f,indent=2)
with open('outputs/reports/winter_inventory_summary.csv','w',newline='') as f:
 wri=csv.DictWriter(f,fieldnames=['winter','collection','count','cloud_mean','cloud_median','cloud_lt20','cloud_lt10','platforms']);wri.writeheader();wri.writerows(out)
print(json.dumps(out,indent=2))
