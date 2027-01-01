#!/usr/bin/env python3
import json
import shutil
import sys
from pathlib import Path

if len(sys.argv) != 3:
    raise SystemExit("usage: apply-build189.py PROJECT WORKSPACE")
project = Path(sys.argv[1]).resolve()
workspace = Path(sys.argv[2]).resolve()

# Copy assets that are committed in the Build189 workflow branch into the
# verified Build188 source artifact before packaging the release.
for source, target in [
    (workspace / "www/build189.css", project / "www/build189.css"),
    (workspace / "scripts/test-build189-quran-card-colors.js",
     project / "scripts/test-build189-quran-card-colors.js"),
]:
    if not source.is_file():
        raise SystemExit(f"Missing Build189 asset: {source}")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)

# Add the new stylesheet after the existing Quran progress stylesheet so
# its palette takes precedence without changing reading or resume behavior.
html_path = project / "www/index.html"
html = html_path.read_text(encoding="utf-8")
anchor = '<link rel="stylesheet" href="build187.css">'
link = '<link rel="stylesheet" href="build189.css">'
if link not in html:
    if html.count(anchor) != 1:
        raise SystemExit("Could not locate the single Build187 stylesheet anchor")
    html = html.replace(anchor, anchor + "\n" + link, 1)
html_path.write_text(html, encoding="utf-8")

# Older milestone tests remain active on later releases; make the Build188
# assertion forward-compatible while retaining its functional checks.
old_test_path = project / "scripts/test-build188-mushaf-clarity.js"
old_test = old_test_path.read_text(encoding="utf-8")
old_guard = "pkg.release?.androidVersionCode !== 188"
new_guard = "pkg.release?.androidVersionCode < 188"
if old_guard in old_test:
    old_test = old_test.replace(old_guard, new_guard, 1)
    old_test = old_test.replace("release identity must be v1 / 188", "release identity must be v1 / 188 or later", 1)
elif new_guard not in old_test:
    raise SystemExit("Build188 release guard was not found")
old_test_path.write_text(old_test, encoding="utf-8")

package_path = project / "package.json"
package = json.loads(package_path.read_text(encoding="utf-8"))
if package.get("release", {}).get("androidVersionName") != "v1":
    raise SystemExit("Unexpected release channel")
if int(package["release"]["androidVersionCode"]) < 188:
    raise SystemExit("Base source is older than Build188")
package["release"]["androidVersionCode"] = 189
package["release"]["androidVersionName"] = "v1"
verify = package["scripts"]["verify"]
command = "node scripts/test-build189-quran-card-colors.js"
if command not in verify:
    package["scripts"]["verify"] = verify + " && " + command
package_path.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# Preserve a concise implementation note alongside the exact source archive.
note = workspace / "RELEASE_NOTES_V1_BUILD189.md"
if note.is_file():
    shutil.copy2(note, project / note.name)

print("Build189 applied: restrained Quran-card palette, distinct resume CTA, progress tile, light/dark/AMOLED colors and regression test.")
