#!/usr/bin/env python3
import json
import sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()

js_path = root / "www/build170.js"
js = js_path.read_text(encoding="utf-8")
old = """  backdrop.className = 'b170-backdrop';
  backdrop.id = 'b170-backdrop';
  backdrop.setAttribute('aria-label', 'إغلاق قائمة أدوات المصحف');
"""
new = """  backdrop.className = 'b170-backdrop';
  backdrop.id = 'b170-backdrop';
  backdrop.setAttribute('aria-label', 'إغلاق قائمة أدوات المصحف');
  // The scrim is an opt-in surface: never cover or blur the Mushaf on first open.
  backdrop.hidden = true;
  backdrop.setAttribute('aria-hidden', 'true');
"""
if old not in js:
    raise SystemExit("Build170 backdrop creation block was not found")
js = js.replace(old, new, 1)
old = """  drawer.setAttribute('aria-label', 'أدوات المصحف');
  drawer.hidden = true;
"""
new = """  drawer.setAttribute('aria-label', 'أدوات المصحف');
  drawer.hidden = true;
  reader.classList.remove('b170-tools-open');
  more.setAttribute('aria-expanded', 'false');
"""
if old not in js:
    raise SystemExit("Build170 drawer initialization block was not found")
js = js.replace(old, new, 1)
old = """    drawer.hidden = !visible;
    backdrop.hidden = !visible;
    reader.classList.toggle('b170-tools-open', visible);
"""
new = """    drawer.hidden = !visible;
    backdrop.hidden = !visible;
    backdrop.setAttribute('aria-hidden', visible ? 'false' : 'true');
    reader.classList.toggle('b170-tools-open', visible);
"""
if old not in js:
    raise SystemExit("Build170 setOpen block was not found")
js_path.write_text(js.replace(old, new, 1), encoding="utf-8")

css_path = root / "www/build170.css"
css = css_path.read_text(encoding="utf-8")
old = """#rd.b134-reader-active .b170-backdrop{
  position:absolute!important;inset:50px 0 0!important;z-index:28!important;width:100%!important;height:auto!important;
  border:0!important;border-radius:0!important;background:rgba(10,18,14,.24)!important;
  -webkit-backdrop-filter:blur(1px);backdrop-filter:blur(1px);
}
"""
new = """#rd.b134-reader-active .b170-backdrop{
  display:none!important;position:absolute!important;inset:50px 0 0!important;z-index:28!important;width:100%!important;height:auto!important;
  border:0!important;border-radius:0!important;background:rgba(10,18,14,.24)!important;
  -webkit-backdrop-filter:blur(1px);backdrop-filter:blur(1px);
}
/* A dimmed/blurred reading surface is permitted only while the tools drawer is open. */
#rd.b134-reader-active.b170-tools-open .b170-backdrop:not([hidden]){display:block!important}
"""
if old not in css:
    raise SystemExit("Build170 backdrop CSS block was not found")
css_path.write_text(css.replace(old, new, 1), encoding="utf-8")

test = r'''\"use strict\";
const fs = require('fs');
const path = require('path');
const root = path.resolve(__dirname, '..');
const read = p => fs.readFileSync(path.join(root, p), 'utf8');
const fail = message => { throw new Error('Build188 Mushaf clarity: ' + message); };
const pkg = JSON.parse(read('package.json'));
const js = read('www/build170.js');
const css = read('www/build170.css');
if (pkg.release?.androidVersionCode !== 188 || pkg.release?.androidVersionName !== 'v1') fail('release identity must be v1 / 188');
if (!pkg.scripts.verify.includes('test-build188-mushaf-clarity.js')) fail('test must be part of complete verification');
for (const token of [
  "backdrop.hidden = true;",
  "backdrop.setAttribute('aria-hidden', 'true');",
  "reader.classList.remove('b170-tools-open');",
  "more.setAttribute('aria-expanded', 'false');",
  "backdrop.setAttribute('aria-hidden', visible ? 'false' : 'true');",
  "reader.classList.toggle('b170-tools-open', visible);"
]) if (!js.includes(token)) fail('safe initial/backdrop state missing: ' + token);
if (!/#rd\\.b134-reader-active \\.b170-backdrop\\{\\s*display:none!important/.test(css)) fail('backdrop must be hidden by default even if its JS state is stale');
if (!css.includes('#rd.b134-reader-active.b170-tools-open .b170-backdrop:not([hidden]){display:block!important}')) fail('backdrop may appear only with the tools drawer');
if (!css.includes('backdrop-filter:blur(1px)')) fail('drawer backdrop styling unexpectedly removed');
console.log('Build188 passed: Mushaf opens fully clear; tools scrim is initially hidden, aria state is synchronized, and blur is enabled only while the three-dot tools drawer is open.');
'''
test = test.replace('\\"', '"')
(root / "scripts/test-build188-mushaf-clarity.js").write_text(test, encoding="utf-8")

legacy_test = root / "scripts/test-build187-progress-adhan-reader.js"
legacy = legacy_test.read_text(encoding="utf-8")
old = "if (pkg.release?.androidVersionCode !== 187 || pkg.release?.androidVersionName !== 'v1') fail('release identity must be v1 / 187');"
new = "if (pkg.release?.androidVersionCode < 187 || pkg.release?.androidVersionName !== 'v1') fail('release identity must be v1 / 187 or later');"
if old not in legacy:
    raise SystemExit("Build187 test version guard was not found")
legacy_test.write_text(legacy.replace(old, new, 1), encoding="utf-8")

package_path = root / "package.json"
package = json.loads(package_path.read_text(encoding="utf-8"))
package["release"]["androidVersionCode"] = 188
package["release"]["androidVersionName"] = "v1"
command = "node scripts/test-build188-mushaf-clarity.js"
if command not in package["scripts"]["verify"]:
    package["scripts"]["verify"] += " && " + command
package_path.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("Build188 applied: hide Mushaf tools scrim until explicitly opened and synchronize its accessible state.")
