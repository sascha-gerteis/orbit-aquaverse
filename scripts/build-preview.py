"""Build a static preview without changing the GitHub Pages source layout."""
from pathlib import Path
import shutil, json
root=Path(__file__).resolve().parents[1]
out=root/'dist'
out.mkdir(exist_ok=True)
excluded={'.git','.openai','dist','node_modules','scripts','tests','connected-source','qa-output','__pycache__'}
count=0
for p in list(root.rglob('*')):
 rel=p.relative_to(root)
 if any(part in excluded for part in rel.parts) or not p.is_file(): continue
 target=out/rel
 if target.exists() and target.stat().st_size==p.stat().st_size and target.stat().st_mtime_ns==p.stat().st_mtime_ns: continue
 target.parent.mkdir(parents=True,exist_ok=True)
 shutil.copy2(p,target)
 count+=1
(root/'.openai').mkdir(exist_ok=True)
(root/'.openai/hosting.json').write_text(json.dumps({'static':{'directory':'dist'}},indent=2)+'\n')
print(f'Preview ready: {count} files updated')
