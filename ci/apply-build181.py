#!/usr/bin/env python3
import json,shutil,sys
from pathlib import Path
project=Path(sys.argv[1]).resolve(); assets=Path(sys.argv[2]).resolve()
for target,source in {
 "www/build181.css":"build181.css",
 "www/build181.js":"build181.js",
 "scripts/test-build181-accent-derived-mushaf.js":"test-build181-accent-derived-mushaf.js",
}.items():
 dest=project/target;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(assets/source,dest)
index=project/"www/index.html";html=index.read_text(encoding="utf-8")
assert 'href="build180.css"' in html and 'src="build180.js"' in html
if 'href="build181.css"' not in html:html=html.replace('href="build180.css"','href="build180.css">\n<link rel="stylesheet" href="build181.css"',1)
if 'src="build181.js"' not in html:html=html.replace('<script src="build180.js"></script>','<script src="build180.js"></script>\n<script src="build181.js"></script>',1)
index.write_text(html,encoding="utf-8")
package=project/"package.json";data=json.loads(package.read_text(encoding="utf-8"))
data["release"]["androidVersionCode"]=181;data["release"]["androidVersionName"]="v1"
command="node scripts/test-build181-accent-derived-mushaf.js"
if command not in data["scripts"]["verify"]:data["scripts"]["verify"]+=" && "+command
package.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
# Preserve older release checks while allowing later versions.
old_test=project/"scripts/test-build180-calculated-colors.js";old=old_test.read_text(encoding="utf-8")
strict="if(pkg.release?.androidVersionCode!==180||pkg.release?.androidVersionName!=='v1')fail('release identity must be v1 / 180');"
forward="if(Number(pkg.release?.androidVersionCode||0)<180||pkg.release?.androidVersionName!=='v1')fail('release identity must be v1 / 180 or later');"
assert strict in old,"Build180 historical version assertion missing"
old_test.write_text(old.replace(strict,forward,1),encoding="utf-8")
assert json.loads(package.read_text(encoding="utf-8"))["release"]["androidVersionCode"]==181
print("Build181 accent-derived card and version applied.")
