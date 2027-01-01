#!/usr/bin/env python3
import json, shutil, sys
from pathlib import Path
project=Path(sys.argv[1]).resolve()
assets=Path(sys.argv[2]).resolve()
for target,source in {
 "www/build180.css":"build180.css",
 "www/build180.js":"build180.js",
 "scripts/test-build180-balanced-colour-card.js":"test-build180-balanced-colour-card.js",
}.items():
 dest=project/target
 dest.parent.mkdir(parents=True,exist_ok=True)
 shutil.copy2(assets/source,dest)

index=project/"www/index.html"
html=index.read_text(encoding="utf-8")
assert 'href="build179.css"' in html and 'src="build179.js"' in html
if 'href="build180.css"' not in html:
 html=html.replace('href="build179.css"','href="build179.css">\n<link rel="stylesheet" href="build180.css"',1)
if 'src="build180.js"' not in html:
 html=html.replace('<script src="build179.js"></script>','<script src="build179.js"></script>\n<script src="build180.js"></script>',1)
index.write_text(html,encoding="utf-8")

package=project/"package.json"
data=json.loads(package.read_text(encoding="utf-8"))
data["release"]["androidVersionCode"]=180
data["release"]["androidVersionName"]="v1"
command="node scripts/test-build180-balanced-colour-card.js"
if command not in data["scripts"]["verify"]:
 data["scripts"]["verify"]+=" && "+command
package.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

# Keep Build179 as a historical contract that accepts later release codes.
old_test=project/"scripts/test-build179-dark-light-mushaf.js"
old=old_test.read_text(encoding="utf-8")
strict="if (pkg.release?.androidVersionCode !== 179 || pkg.release?.androidVersionName !== 'v1') fail('release identity must be v1 / 179');"
forward="if (Number(pkg.release?.androidVersionCode || 0) < 179 || pkg.release?.androidVersionName !== 'v1') fail('release identity must be v1 / 179 or later');"
assert strict in old, "Build179 version assertion was not found"
old_test.write_text(old.replace(strict,forward,1),encoding="utf-8")
assert json.loads(package.read_text(encoding="utf-8"))["release"]["androidVersionCode"]==180
print("Build180 assets and contract installed; Build179 historical test is forward-compatible.")
