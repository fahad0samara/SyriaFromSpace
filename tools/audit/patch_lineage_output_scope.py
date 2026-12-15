from pathlib import Path
p=Path('tools/audit/build_precipitation_product_lineage_review.py');s=p.read_text(encoding='utf-8-sig')
s=s.replace("and str(r.file_path).startswith(('outputs/','web/'))", "and str(r.file_path).startswith(('outputs/reports/','outputs/figures/','web/'))")
p.write_text(s,encoding='utf-8')
print('restricted lineage product list to deliverable output folders')
