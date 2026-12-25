#!/usr/bin/env python3
"""Build 127: make Google account selection explicit and remove misleading [16] errors."""
from pathlib import Path
import json
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()

def read(rel):
    return (root / rel).read_text(encoding="utf-8")

def write(rel, value):
    (root / rel).write_text(value, encoding="utf-8")

pkg = json.loads(read("package.json"))
if pkg.get("release", {}).get("androidVersionCode") != 126:
    raise SystemExit("Build 127 must start from Build 126 source")
pkg.setdefault("release", {})["androidVersionCode"] = 127
pkg["release"]["androidVersionName"] = "v1"
write("package.json", json.dumps(pkg, ensure_ascii=False, indent=2) + "\n")

v7 = read("www/v7.js")
old_login = 'socialPlugin.login({provider:"google",options:{}})'
new_login = 'socialPlugin.login({provider:"google",options:{style:"bottom",filterByAuthorizedAccounts:false,scopes:["profile","email"]}})'
if new_login not in v7:
    if old_login not in v7:
        raise SystemExit("Google login call changed unexpectedly; refusing to patch blindly")
    v7 = v7.replace(old_login, new_login, 1)

# Avoid showing a raw technical alert for [16]; show an account-specific instruction.
catch_anchor = '  .catch(function(e){var m=String(e&&e.message||e)+(e&&e.code?" ["+e.code+"]":"");socialInit=null;gdbg(e,m);gm(/blocked|API_KEY|referer/i.test(m)?'
start = v7.find(catch_anchor)
new_catch = r'''  .catch(function(e){var m=String(e&&e.message||e)+(e&&e.code?" ["+e.code+"]":""),reauth=/Account reauth failed|\[16\]/i.test(m);socialInit=null;if(!reauth)gdbg(e,m);gm(reauth?"تعذّر تجديد جلسة حساب Google. اختر الحساب من جديد أو جرّب حسابًا آخر. إذا كان OAuth في وضع Testing فأضف هذا البريد إلى Test users في Google Cloud Console.":/blocked|API_KEY|referer/i.test(m)?"تحقق من قيود مفتاح Firebase API في Google Cloud":/DEVELOPER_ERROR|10|SHA-1|28444/i.test(m)?"تحقق من شهادة توقيع Google Play وعميل OAuth للحزمة الحالية":/network|fetch/i.test(m)?"تعذّر الاتصال بالإنترنت":/cancel|12501/i.test(m)?"تم إلغاء تسجيل الدخول":/12500/.test(m)?"فشل الدخول من Google؛ تحقق من إعداد OAuth":/12502/.test(m)?"عملية دخول جارية، أعد المحاولة":/OPERATION_NOT_ALLOWED|CONFIGURATION/i.test(m)?"فعّل مزوّد Google في Firebase Authentication":/NOTOKEN/.test(m)?"لم يرجع Google رمز الدخول؛ تحقق من OAuth Web Client ID":"تعذّر الدخول: "+m.slice(0,100))})}'''
if start >= 0:
    end = v7.find("\n", start)
    if end < 0:
        raise SystemExit("Google error handler line ending missing")
    v7 = v7[:start] + new_catch + v7[end:]
elif new_catch.strip() not in v7:
    raise SystemExit("Build 126 Google error handler was not found")
write("www/v7.js", v7)

replacements = {
    "scripts/test-app-experience.js": [
        ("androidVersionCode !== 126", "androidVersionCode !== 127"),
        ("v1-build126", "v1-build127"),
        (chr(96)+"126"+chr(96), chr(96)+"127"+chr(96)),
        ("v1 / 126", "v1 / 127"),
    ],
    "scripts/test-build116-hardening.js": [
        ("Build 126 hardening", "Build 127 hardening"),
        ("androidVersionCode !== 126", "androidVersionCode !== 127"),
        ("versionCode must be 126", "versionCode must be 127"),
        ("Build 126 source hardening contract OK", "Build 127 source hardening contract OK"),
    ],
    "scripts/test-daily-rewards.js": [
        ("androidVersionCode!==126", "androidVersionCode!==127"),
        ("versionCode 126", "versionCode 127"),
    ],
    "scripts/test-native-media-contract.js": [
        ("androidVersionCode !== 126", "androidVersionCode !== 127"),
        ("v1 / 126", "v1 / 127"),
    ],
    "scripts/test-release-integrity.js": [
        ("androidVersionCode !== 126", "androidVersionCode !== 127"),
        ("1.0.0 / v1 / 126", "1.0.0 / v1 / 127"),
    ],
    "scripts/verify-project.js": [
        ("androidVersionCode !== 126", "androidVersionCode !== 127"),
        ("Android versionCode 126", "Android versionCode 127"),
    ],
}
for rel, pairs in replacements.items():
    s = read(rel)
    for old, new in pairs:
        s = s.replace(old, new)
    write(rel, s)

auth_path = root / "scripts/test-firebase-auth.js"
auth = auth_path.read_text(encoding="utf-8")
auth = auth.replace(
    "تعذّر إكمال تسجيل الدخول إلى Google بعد إعادة المحاولة",
    "تعذّر تجديد جلسة حساب Google. اختر الحساب من جديد أو جرّب حسابًا آخر"
)
if "filterByAuthorizedAccounts:false" not in auth:
    marker = "console.log('Firebase auth/App Check contract OK:"
    idx = auth.find(marker)
    if idx < 0:
        raise SystemExit("Firebase auth test insertion point missing")
    extra = """if (!read('www/v7.js').includes('filterByAuthorizedAccounts:false') || !read('www/v7.js').includes('style:"bottom"')) fail('Google bottom-sheet login must allow all accounts');
if (!read('www/v7.js').includes('if(!reauth)gdbg(e,m);gm(reauth?')) fail('Google [16] must suppress raw technical alerts');
const oauthConfig = read('www/google-auth-config.js');
if (!oauthConfig.includes('719851226756-g4pfjql6ce09cms1dba61annvhuto8l6.apps.googleusercontent.com')) fail('Google Web Client ID is missing');
const configScript = html.indexOf('<script src="google-auth-config.js"></script>');
const googleScript = html.indexOf('<script src="v7.js"></script>');
if (configScript < 0 || googleScript < 0 || configScript > googleScript) fail('Google Web Client config must load before v7.js');
"""
    auth = auth[:idx] + extra + auth[idx:]
auth_path.write_text(auth, encoding="utf-8")

about = read("www/v8.js").replace('NEWS_VERSION="v1-build126"', 'NEWS_VERSION="v1-build127"')
write("www/v8.js", about)
write("README.md", read("README.md").replace("126", "127"))

setup_path = root / "GOOGLE_SETUP.md"
setup = setup_path.read_text(encoding="utf-8")
start = setup.find("## معالجة خطأ Google [16] في Build 126")
section = """## معالجة خطأ Google [16] في Build 127

- ملف google-services.json يتضمن الحزمة الحالية وبصمتي Play App Signing ومفتاح الرفع، ويُنسخ إلى مشروع Android أثناء البناء.
- ملف google-auth-config.js يوفّر Web OAuth Client ID ويُحمّل قبل كود تسجيل الدخول.
- يستخدم Build 127 واجهة اختيار الحساب السفلية مع filterByAuthorizedAccounts=false، وتنتقل الإضافة تلقائيًا إلى الواجهة القياسية إذا تعذر إظهار السفلية حتى لا يقتصر الاختيار على الحسابات التي سبق اعتمادها.
- إذا استمر الخطأ لحساب معيّن فقط، افحص Audience في Google Auth Platform: استخدم External لمستخدمي Gmail، وأضف الحساب إلى Test users إذا كانت الحالة Testing. افحص أيضًا إعداد Sign in with Google في حساب Google وقيود Family Link.
"""
if start >= 0:
    end = setup.find("\n## ", start + 3)
    if end < 0:
        end = len(setup)
    setup = setup[:start] + section + setup[end:]
elif "## معالجة خطأ Google [16] في Build 127" not in setup:
    raise SystemExit("Build 126 Google recovery section not found")
write("GOOGLE_SETUP.md", setup)

write("RELEASE_NOTES_V1_BUILD127.md", """# Build 127 — Google account chooser recovery

- Explicitly use the standard Google account picker with filterByAuthorizedAccounts=false and profile/email scopes.
- Suppress the raw Credential Manager [16] technical alert and show an account-specific recovery message instead of a misleading SHA-1 setup warning.
- Verify that the Web OAuth Client ID config loads before the Google login code.
- Preserve Social Login 9.0.3, Firebase config, Play/upload SHA-1 clients, adhan stop controls, iqama defaults, Quran data and Android safe-area fixes.
- Keep R8/minification and resource shrinking disabled.
""")
print("Build 127 Google account-picker fix and regression checks applied.")
