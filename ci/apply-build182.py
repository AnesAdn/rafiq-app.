#!/usr/bin/env python3
import json,shutil,sys
from pathlib import Path
p=Path(sys.argv[1]).resolve();a=Path(sys.argv[2]).resolve()
for dst,src in {"www/build182.css":"build182.css","www/build182.js":"build182.js","scripts/test-build182-vibrant-mushaf.js":"test-build182-vibrant-mushaf.js"}.items():
 d=p/dst;d.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(a/src,d)
idx=p/"www/index.html";s=idx.read_text(encoding="utf-8")
assert 'href="build181.css"' in s and 'src="build181.js"' in s
if 'href="build182.css"' not in s:s=s.replace('href="build181.css"','href="build181.css">\n<link rel="stylesheet" href="build182.css"',1)
if 'src="build182.js"' not in s:s=s.replace('<script src="build181.js"></script>','<script src="build181.js"></script>\n<script src="build182.js"></script>',1)
idx.write_text(s,encoding="utf-8")
pkg=p/"package.json";v=json.loads(pkg.read_text(encoding="utf-8"));v["release"]["androidVersionCode"]=182;v["release"]["androidVersionName"]="v1"
cmd="node scripts/test-build182-vibrant-mushaf.js"
if cmd not in v["scripts"]["verify"]:v["scripts"]["verify"]+=" && "+cmd
pkg.write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
oldfile=p/"scripts/test-build181-accent-derived-mushaf.js";old=oldfile.read_text(encoding="utf-8")
strict="if(pkg.release?.androidVersionCode!==181||pkg.release?.androidVersionName!=='v1')fail('release identity must be v1 / 181');"
forward="if(Number(pkg.release?.androidVersionCode||0)<181||pkg.release?.androidVersionName!=='v1')fail('release identity must be v1 / 181 or later');"
assert strict in old,"Build181 historical assertion missing"
oldfile.write_text(old.replace(strict,forward,1),encoding="utf-8")
assert json.loads(pkg.read_text(encoding="utf-8"))["release"]["androidVersionCode"]==182
print("Build182 applied.")
