import csv, collections
p='outputs/reports/winter_scene_inventory.csv'
with open(p,encoding='utf-8-sig',newline='') as f:
 r=csv.DictReader(f); rows=list(r); cols=r.fieldnames
print('ROWS',len(rows)); print('COLS',cols); print('HEAD',rows[:2])
for c in cols:
 vals=[x.get(c,'') for x in rows]
 if len(set(vals))<80: print('\n',c,collections.Counter(vals))
