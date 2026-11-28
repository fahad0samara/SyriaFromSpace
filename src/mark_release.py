import sys
from pathlib import Path
published=sys.argv[1].lower()=='true'; pages=sys.argv[2].lower()=='true'
root=Path(__file__).resolve().parents[1]
p=root/'docs/RELEASE_CHECKLIST.md'; s=p.read_text(encoding='utf-8')
s=s.replace('- [ ] Public repository pushed.','- [x] Public repository pushed.' if published else '- [ ] Public repository pushed.')
s=s.replace('- [ ] Portfolio site deployment checked.','- [x] Portfolio site deployment checked.' if pages else '- [ ] Portfolio site deployment checked.')
p.write_text(s,encoding='utf-8')
p=root/'docs/ROADMAP.md'; s=p.read_text(encoding='utf-8')
if published: s=s.replace('- [ ] Public GitHub repository and portfolio site.','- [x] Public GitHub repository.')
if pages: s=s.replace('- [x] Public GitHub repository.','- [x] Public GitHub repository and Pages site.')
p.write_text(s,encoding='utf-8')
p=root/'docs/STATUS.md'; s=p.read_text(encoding='utf-8')
s=s.replace('- Public repository and Pages site: publish after QA and successful push.', '- Public repository: https://github.com/fahad0samara/SyriaFromSpace\n- Portfolio site: https://fahad0samara.github.io/SyriaFromSpace/' if pages else '- Public repository: https://github.com/fahad0samara/SyriaFromSpace\n- Portfolio site deployment: pending verification.')
p.write_text(s,encoding='utf-8')
print('RELEASE_MARKERS',published,pages)
