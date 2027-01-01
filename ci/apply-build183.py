#!/usr/bin/env python3
import json,shutil,sys
from pathlib import Path
p=Path(sys.argv[1]).resolve();a=Path(sys.argv[2]).resolve()
for dst,src in {"www/build183.css":"build183.css","www/build183.js":"build183.js","scripts/test-build183-mushaf-background-tint.js":"test-build183-mushaf-background-tint.js"}.items():
 d=p/dst;d.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(a/src,d)
idx=p/"www/index.html";s=idx.read_text(encoding="utf-8")
assert 'href="build182.css"' in s and 'src="build182.js"' in s
if 'href="build183.css"' not in s:s=s.replace('href="build182.css"','href="build182.css">\n<link rel="stylesheet" href="build183.css"',1)
if 'src="build183.js"' not in s:s=s.replace('<script src="build182.js"></script>','<script src="build182.js"></script>\n<script src="build183.js"></script>',1)
idx.write_text(s,encoding="utf-8")
pkg=p/"package.json";v=json.loads(pkg.read_text(encoding="utf-8"));v["release"]["androidVersionCode"]=183;v["release"]["androidVersionName"]="v1"
cmd="node scripts/test-build183-mushaf-background-tint.js"
if cmd not in v["scripts"]["verify"]:v["scripts"]["verify"]+=" && "+cmd
pkg.write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
oldfile=p/"scripts/test-build182-vibrant-mushaf.js";old=oldfile.read_text(encoding="utf-8")
strict="if(p.release?.androidVersionCode!==182||p.release?.androidVersionName!=='v1')fail('release must be v1 / 182');"
forward="if(Number(p.release?.androidVersionCode||0)<182||p.release?.androidVersionName!=='v1')fail('release must be v1 / 182 or later');"
assert strict in old,"Build182 historical assertion not found"
oldfile.write_text(old.replace(strict,forward,1),encoding="utf-8")
assert json.loads(pkg.read_text(encoding="utf-8"))["release"]["androidVersionCode"]==183
print("Build183 applied.")
