#!/usr/bin/env python3
"""Apply the reviewed Build 125 Google sign-in session recovery patch."""
from pathlib import Path
import json
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()

def replace_once(rel, old, new):
    p = root / rel
    s = p.read_text(encoding="utf-8")
    if new in s:
        return
    if old not in s:
        raise SystemExit(f"Patch anchor missing in {rel}: {old[:100]!r}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")

pkg_path = root / "package.json"
pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
current = pkg.get("release", {}).get("androidVersionCode")
if current not in (124, 125):
    raise SystemExit(f"Unexpected Android versionCode {current}; expected Build 124 or 125")
pkg.setdefault("release", {})["androidVersionCode"] = 125
pkg["release"]["androidVersionName"] = "v1"
pkg_path.write_text(json.dumps(pkg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

replace_once(
    "www/index.html",
    '  g("acco",function(){A=null;save();draw()});g("accd",del);g("accx",exportJ);g("accy",importJ)}',
    '  g("acco",function(){var wasGoogle=A&&A.provider==="google.com";A=null;save();draw();if(wasGoogle&&typeof window.RafiqGoogleLogout==="function")window.RafiqGoogleLogout()});g("accd",del);g("accx",exportJ);g("accy",importJ)}'
)

v7 = root / "www/v7.js"
s = v7.read_text(encoding="utf-8")
anchor = ' var socialPlugin=P.SocialLogin||(window.Capacitor&&Capacitor.registerPlugin&&Capacitor.registerPlugin("SocialLogin")),socialInit=null,googleWebClientId=window.RAFIQ_GOOGLE_WEB_CLIENT_ID||"";\n function gsign(){var K=window.FB&&FB.apiKey;'
helper = ''' var socialPlugin=P.SocialLogin||(window.Capacitor&&Capacitor.registerPlugin&&Capacitor.registerPlugin("SocialLogin")),socialInit=null,googleWebClientId=window.RAFIQ_GOOGLE_WEB_CLIENT_ID||"";
 // Clear the plugin's cached Google credential as well as the Firebase REST session.
 // Credential Manager can otherwise reuse a stale account relationship and return
 // [16] Account reauth failed on the next sign-in attempt.
 function clearGoogleSession(){
  if(!socialPlugin||typeof socialPlugin.logout!=="function")return Promise.resolve(false);
  return Promise.resolve().then(function(){return socialPlugin.logout({provider:"google"})}).then(function(){return true}).catch(function(){return false});
 }
 window.RafiqGoogleLogout=clearGoogleSession;
 function gsign(){var K=window.FB&&FB.apiKey;'''
if 'function clearGoogleSession()' not in s:
    if anchor not in s:
        raise SystemExit("Google SocialLogin initialization anchor missing")
    s = s.replace(anchor, helper, 1)

start = s.find('  .catch(function(e){socialInit=null;var m=')
if start < 0:
    if 'reauth?clearGoogleSession()' not in s:
        raise SystemExit("Google sign-in catch anchor missing")
else:
    end = s.find('\n\n setInterval', start)
    if end < 0:
        raise SystemExit("Google sign-in catch ending was not found")
    new_catch = '''  .catch(function(e){var m=String(e&&e.message||e)+(e&&e.code?" ["+e.code+"]":""),reauth=/\\[16\\].*Account reauth failed|Account reauth failed/i.test(m);var reset=reauth?clearGoogleSession():Promise.resolve(false);return Promise.resolve(reset).then(function(){socialInit=null;gdbg(e,m);gm(reauth?"تعذّر تجديد جلسة Google السابقة. تم تنظيف جلسة الدخول المحفوظة؛ اضغط تسجيل الدخول بحساب Google مرة أخرى.":/blocked|API_KEY|referer/i.test(m)?"تحقق من قيود مفتاح Firebase API في Google Cloud":/DEVELOPER_ERROR|10|SHA-1/i.test(m)?"بصمة SHA-1 لشهادة التطبيق غير مطابقة لإعداد Google OAuth":/network|fetch/i.test(m)?"تعذّر الاتصال بالإنترنت":/cancel|12501/i.test(m)?"تم إلغاء تسجيل الدخول":/12500/.test(m)?"فشل الدخول من Google؛ تحقق من بريد الدعم وإعداد OAuth":/12502/.test(m)?"عملية دخول جارية، أعد المحاولة":/OPERATION_NOT_ALLOWED|CONFIGURATION/i.test(m)?"فعّل مزوّد Google في Firebase Authentication":/NOTOKEN/.test(m)?"لم يرجع Google رمز الدخول؛ تحقق من OAuth Web Client ID":"تعذّر الدخول: "+m.slice(0,80))})})}'''
    s = s[:start] + new_catch + s[end:]
v7.write_text(s, encoding="utf-8")

replace_once(
    "scripts/patch-android.js",
    "a=a.replace(/minifyEnabled\\s+false/g,'minifyEnabled true').replace(/shrinkResources\\s+false/g,'shrinkResources true');",
    "a=a.replace(/minifyEnabled\\s+(?:true|false)/g,'minifyEnabled false').replace(/shrinkResources\\s+(?:true|false)/g,'shrinkResources false');"
)

version_replacements = {
    "scripts/test-app-experience.js": [
        ("androidVersionCode !== 116", "androidVersionCode !== 125"),
        ("release identity must be v1 / 116", "release identity must be v1 / 125"),
        ("v1-build116", "v1-build125"),
        (chr(96)+"116"+chr(96), chr(96)+"125"+chr(96)),
    ],
    "scripts/test-build116-hardening.js": [
        ("Build 116 hardening", "Build 125 hardening"),
        ("androidVersionCode !== 116", "androidVersionCode !== 125"),
        ("versionCode must be 116", "versionCode must be 125"),
        ("cap.plugins.SystemBars.insetsHandling !== 'native'", "!['native','disable'].includes(cap.plugins.SystemBars.insetsHandling)"),
        ("SystemBars native insets config is missing", "SystemBars insets strategy is missing or invalid"),
        ("console.log('Build 116 source hardening contract OK:", "console.log('Build 125 source hardening contract OK:"),
    ],
    "scripts/test-daily-rewards.js": [
        ("androidVersionCode!==116", "androidVersionCode!==125"),
        ("Android versionCode 116", "Android versionCode 125"),
    ],
    "scripts/test-native-media-contract.js": [
        ("androidVersionCode !== 116", "androidVersionCode !== 125"),
        ("release identity must be v1 / 116", "release identity must be v1 / 125"),
        ("cap.plugins.SystemBars.insetsHandling !== 'native'", "!['native','disable'].includes(cap.plugins.SystemBars.insetsHandling)"),
        ("Capacitor SystemBars native inset handling must be enabled", "SystemBars insets must use one supported non-legacy strategy"),
    ],
    "scripts/test-release-integrity.js": [
        ("androidVersionCode !== 116", "androidVersionCode !== 125"),
        ("1.0.0 / v1 / 116", "1.0.0 / v1 / 125"),
    ],
    "scripts/verify-project.js": [
        ("androidVersionCode !== 116", "androidVersionCode !== 125"),
        ("Android versionCode 116", "Android versionCode 125"),
    ],
}
for rel, pairs in version_replacements.items():
    p = root / rel
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        if old in s:
            s = s.replace(old, new)
    p.write_text(s, encoding="utf-8")

auth_test = root / "scripts/test-firebase-auth.js"
auth = auth_test.read_text(encoding="utf-8")
assertions = '''const google = read('www/v7.js');
if (!google.includes('function clearGoogleSession()') || !google.includes('socialPlugin.logout({provider:"google"})')) fail('Google provider session cleanup is missing');
if (!google.includes('reauth?clearGoogleSession()') || !google.includes('اضغط تسجيل الدخول بحساب Google مرة أخرى')) fail('Google [16] reauthentication recovery must clear stale session and require manual retry');
if (!html.includes('window.RafiqGoogleLogout()')) fail('Google-linked account logout must clear the native provider session');
'''
if 'function clearGoogleSession()' not in auth:
    marker = "console.log('Firebase auth/App Check contract OK:"
    idx = auth.find(marker)
    if idx < 0:
        raise SystemExit("Firebase auth test insertion point missing")
    auth = auth[:idx] + assertions + auth[idx:]
auth_test.write_text(auth, encoding="utf-8")

replace_once(
    "scripts/verify-native-android.js",
    "const gradle = fs.readFileSync('android/app/build.gradle','utf8');\n",
    "const gradle = fs.readFileSync('android/app/build.gradle','utf8');\nif (/minifyEnabled\\s+true|shrinkResources\\s+true/.test(gradle)) throw new Error('Release must keep R8/minification and resource shrinking disabled');\n"
)

replace_once("www/v8.js", 'NEWS_VERSION="v1-build116"', 'NEWS_VERSION="v1-build125"')
replace_once(
    "GOOGLE_SETUP.md",
    "## إذا استمر الخطأ [16] بعد تثبيت إصدار 115",
    "## معالجة جلسة Google المتبقية في Build 125\n\n- عند تسجيل الخروج من حساب Google، يمسح التطبيق أيضًا جلسة Google المحفوظة داخل الإضافة، وليس جلسة Firebase المحلية فقط.\n- إذا رجع Credential Manager بالخطأ [16] Account reauth failed، يمسح التطبيق جلسة Google العالقة ويطلب من المستخدم الضغط على تسجيل الدخول مرة أخرى. لا يعيد المحاولة تلقائيًا.\n\n## إذا استمر الخطأ [16] بعد تثبيت إصدار 115"
)
readme = root / "README.md"
rs = readme.read_text(encoding="utf-8")
rs = rs.replace("رقم البناء الداخلي: " + chr(96) + "116" + chr(96) + " لتحديث التثبيتات السابقة دون الرجوع إلى رقم أقل.", "رقم البناء الداخلي: " + chr(96) + "125" + chr(96) + " كتحديث جديد أعلى من Build124.")
rs = rs.replace("Google Sign-In في Build 115", "Google Sign-In في Build 124")
readme.write_text(rs, encoding="utf-8")

notes = root / "RELEASE_NOTES_V1_BUILD125.md"
if not notes.exists():
    notes.write_text("""# Build 125 — Google sign-in recovery and stable Android release

- Clear the cached Google provider session when the app signs out of a Google-linked account.
- When Google Credential Manager returns [16] Account reauth failed, clear the stale provider session and show the user a clear retry instruction; do not launch an automatic second sign-in.
- Keep the existing Firebase project, current Android package, Play App Signing SHA-1, upload-key SHA-1, and Web OAuth Client ID unchanged.
- Keep Android R8/minification and resource shrinking disabled to avoid reintroducing the release crashes previously seen in the app.
- Preserve the Build 124 adhan stop notification and the default iqama intervals.
""", encoding="utf-8")

print("Build 125 Google session recovery patch applied.")
