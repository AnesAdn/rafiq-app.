#!/usr/bin/env python3
import json,shutil,sys
from pathlib import Path
p=Path(sys.argv[1]).resolve();a=Path(sys.argv[2]).resolve()
for dst,src in {"www/build184.css":"build184.css","www/build184.js":"build184.js","scripts/test-build184-premium-card.js":"test-build184-premium-card.js"}.items():
 d=p/dst;d.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(a/src,d)
idx=p/"www/index.html";s=idx.read_text(encoding="utf-8")
assert 'href="build183.css"' in s and 'src="build183.js"' in s
if 'href="build184.css"' not in s:s=s.replace('href="build183.css"','href="build183.css">\n<link rel="stylesheet" href="build184.css"',1)
if 'src="build184.js"' not in s:s=s.replace('<script src="build183.js"></script>','<script src="build183.js"></script>\n<script src="build184.js"></script>',1)
idx.write_text(s,encoding="utf-8")
pkg=p/"package.json";v=json.loads(pkg.read_text(encoding="utf-8"));v["release"]["androidVersionCode"]=184;v["release"]["androidVersionName"]="v1"
cmd="node scripts/test-build184-premium-card.js"
if cmd not in v["scripts"]["verify"]:v["scripts"]["verify"]+=" && "+cmd
pkg.write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
oldfile=p/"scripts/test-build183-mushaf-background-tint.js";old=oldfile.read_text(encoding="utf-8")
strict="if(p.release?.androidVersionCode!==183||p.release?.androidVersionName!=='v1')fail('release must be v1 / 183');"
forward="if(Number(p.release?.androidVersionCode||0)<183||p.release?.androidVersionName!=='v1')fail('release must be v1 / 183 or later');"
assert strict in old,"Build183 historical version check missing"
oldfile.write_text(old.replace(strict,forward,1),encoding="utf-8")
assert json.loads(pkg.read_text(encoding="utf-8"))["release"]["androidVersionCode"]==184
print("Build184 premium card and release identity applied.")
