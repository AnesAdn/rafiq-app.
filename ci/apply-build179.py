#!/usr/bin/env python3
import json, shutil, sys
from pathlib import Path
project = Path(sys.argv[1]).resolve()
assets = Path(sys.argv[2]).resolve()
for target, source in {
    "www/build179.css": "build179.css",
    "www/build179.js": "build179.js",
    "scripts/test-build179-dark-light-mushaf.js": "test-build179-dark-light-mushaf.js",
}.items():
    dest = project / target
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(assets / source, dest)

index = project / "www/index.html"
html = index.read_text(encoding="utf-8")
assert 'href="build178.css"' in html
assert 'src="build178.js"' in html
if 'href="build179.css"' not in html:
    html = html.replace('href="build178.css"', 'href="build178.css">\n<link rel="stylesheet" href="build179.css"', 1)
if 'src="build179.js"' not in html:
    html = html.replace('<script src="build178.js"></script>', '<script src="build178.js"></script>\n<script src="build179.js"></script>', 1)
index.write_text(html, encoding="utf-8")

package = project / "package.json"
data = json.loads(package.read_text(encoding="utf-8"))
data["release"]["androidVersionCode"] = 179
data["release"]["androidVersionName"] = "v1"
command = "node scripts/test-build179-dark-light-mushaf.js"
if command not in data["scripts"]["verify"]:
    data["scripts"]["verify"] += " && " + command
package.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# The prior Build178 test is a historical contract; it must remain valid on later releases.
old_test = project / "scripts/test-build178-mushaf-theme-polish.js"
old = old_test.read_text(encoding="utf-8")
strict = "if (pkg.release?.androidVersionCode !== 178 || pkg.release?.androidVersionName !== 'v1') fail('release identity must be v1 / 178');"
forward = "if (Number(pkg.release?.androidVersionCode || 0) < 178 || pkg.release?.androidVersionName !== 'v1') fail('release identity must be v1 / 178 or later');"
assert strict in old, "Build178 historical assertion was not found"
old_test.write_text(old.replace(strict, forward, 1), encoding="utf-8")
assert json.loads(package.read_text(encoding="utf-8"))["release"]["androidVersionCode"] == 179
print("Build179 source, theme assets, app references and version installed.")
