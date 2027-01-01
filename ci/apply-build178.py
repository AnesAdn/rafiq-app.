#!/usr/bin/env python3
import json, shutil, sys
from pathlib import Path
project = Path(sys.argv[1]).resolve()
assets = Path(sys.argv[2]).resolve()
files = {
    "www/build178.css": "build178.css",
    "www/build178.js": "build178.js",
    "scripts/test-build178-mushaf-theme-polish.js": "test-build178-mushaf-theme-polish.js",
}
for target, source in files.items():
    destination = project / target
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(assets / source, destination)

index = project / "www/index.html"
html = index.read_text(encoding="utf-8")
assert '<link rel="stylesheet" href="build177.css">' in html
assert '<script src="build177.js"></script>' in html
if 'href="build178.css"' not in html:
    html = html.replace('<link rel="stylesheet" href="build177.css">',
                        '<link rel="stylesheet" href="build177.css">\n<link rel="stylesheet" href="build178.css">', 1)
if 'src="build178.js"' not in html:
    html = html.replace('<script src="build177.js"></script>',
                        '<script src="build177.js"></script>\n<script src="build178.js"></script>', 1)
index.write_text(html, encoding="utf-8")

package = project / "package.json"
data = json.loads(package.read_text(encoding="utf-8"))
data["release"]["androidVersionCode"] = 178
data["release"]["androidVersionName"] = "v1"
test_command = "node scripts/test-build178-mushaf-theme-polish.js"
verify = data["scripts"]["verify"]
if test_command not in verify:
    data["scripts"]["verify"] = verify + " && " + test_command
package.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

legacy_test = project / "scripts/test-build177-undefined-theme.js"
legacy = legacy_test.read_text(encoding="utf-8")
old = "if (pkg.release?.androidVersionCode !== 177 || pkg.release?.androidVersionName !== 'v1') fail('release identity must be v1 / 177');"
new = "if (Number(pkg.release?.androidVersionCode || 0) < 177 || pkg.release?.androidVersionName !== 'v1') fail('release identity must be v1 / 177 or later');"
assert old in legacy, "Expected Build177 version assertion was not found"
legacy_test.write_text(legacy.replace(old, new, 1), encoding="utf-8")

assert json.loads(package.read_text(encoding="utf-8"))["release"]["androidVersionCode"] == 178
print("Build178 source files applied; package version, asset references, and forward-compatible legacy contract updated.")
