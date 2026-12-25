#!/usr/bin/env python3
"""Upgrade Rafiq Al-Muslim to Social Login 9.0.3's native [16] recovery."""
from pathlib import Path
import json
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()

def read(rel):
    return (root / rel).read_text(encoding="utf-8")

def write(rel, value):
    (root / rel).write_text(value, encoding="utf-8")

pkg = json.loads(read("package.json"))
if pkg.get("release", {}).get("androidVersionCode") != 125:
    raise SystemExit("Build 126 must start from the verified Build 125 source")
pkg.setdefault("release", {})["androidVersionCode"] = 126
pkg["release"]["androidVersionName"] = "v1"
pkg.setdefault("dependencies", {})["@capgo/capacitor-social-login"] = "9.0.3"
write("package.json", json.dumps(pkg, ensure_ascii=False, indent=2) + "\n")

cap_path = root / "capacitor.config.json"
cap = json.loads(cap_path.read_text(encoding="utf-8"))
providers = cap.setdefault("plugins", {}).setdefault("SocialLogin", {}).setdefault("providers", {})
providers["google"] = True
providers["apple"] = False
providers["facebook"] = False
cap_path.write_text(json.dumps(cap, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# The plugin now owns [16] recovery: clear Credential Manager selection state,
# then retry once with the standard Google account picker. Do not logout after
# the failed attempt or the app would undo the plugin's internal recovery.
v7 = read("www/v7.js")
old_catch_prefix = '  .catch(function(e){var m=String(e&&e.message||e)+(e&&e.code?" ["+e.code+"]":""),reauth=/\\[16\\].*Account reauth failed|Account reauth failed/i.test(m);'
start = v7.find(old_catch_prefix)
if start < 0:
    if "تعذّر إكمال تسجيل الدخول إلى Google بعد إعادة المحاولة" not in v7:
        raise SystemExit("Build 125 Google reauthentication catch was not found")
else:
    end = v7.find("\n", start)
    if end < 0:
        raise SystemExit("Google catch line ending was not found")
    new_catch = '''  .catch(function(e){var m=String(e&&e.message||e)+(e&&e.code?" ["+e.code+"]":"");socialInit=null;gdbg(e,m);gm(/blocked|API_KEY|referer/i.test(m)?"تحقق من قيود مفتاح Firebase API في Google Cloud":/DEVELOPER_ERROR|10|SHA-1|28444/i.test(m)?"تحقق من شهادة توقيع Google Play وعميل OAuth للحزمة الحالية":/Account reauth failed|\\[16\\]/i.test(m)?"تعذّر إكمال تسجيل الدخول إلى Google بعد إعادة المحاولة. تأكد من السماح للتطبيق في إعدادات حساب Google ثم أعد المحاولة.":/network|fetch/i.test(m)?"تعذّر الاتصال بالإنترنت":/cancel|12501/i.test(m)?"تم إلغاء تسجيل الدخول":/12500/.test(m)?"فشل الدخول من Google؛ تحقق من إعداد OAuth":/12502/.test(m)?"عملية دخول جارية، أعد المحاولة":/OPERATION_NOT_ALLOWED|CONFIGURATION/i.test(m)?"فعّل مزوّد Google في Firebase Authentication":/NOTOKEN/.test(m)?"لم يرجع Google رمز الدخول؛ تحقق من OAuth Web Client ID":"تعذّر الدخول: "+m.slice(0,100))})}'''
    v7 = v7[:start] + new_catch + v7[end:]
    write("www/v7.js", v7)

replacements = {
    "scripts/test-app-experience.js": [
        ("androidVersionCode !== 125", "androidVersionCode !== 126"),
        ("v1-build125", "v1-build126"),
        (chr(96)+"125"+chr(96), chr(96)+"126"+chr(96)),
        ("v1 / 125", "v1 / 126"),
    ],
    "scripts/test-build116-hardening.js": [
        ("Build 125 hardening", "Build 126 hardening"),
        ("androidVersionCode !== 125", "androidVersionCode !== 126"),
        ("versionCode must be 125", "versionCode must be 126"),
        ("Build 125 source hardening contract OK", "Build 126 source hardening contract OK"),
    ],
    "scripts/test-daily-rewards.js": [
        ("androidVersionCode!==125", "androidVersionCode!==126"),
        ("versionCode 125", "versionCode 126"),
    ],
    "scripts/test-native-media-contract.js": [
        ("androidVersionCode !== 125", "androidVersionCode !== 126"),
        ("v1 / 125", "v1 / 126"),
        ("'@capgo/capacitor-social-login':'9.0.2'", "'@capgo/capacitor-social-login':'9.0.3'"),
    ],
    "scripts/test-release-integrity.js": [
        ("androidVersionCode !== 125", "androidVersionCode !== 126"),
        ("1.0.0 / v1 / 125", "1.0.0 / v1 / 126"),
    ],
    "scripts/verify-project.js": [
        ("androidVersionCode !== 125", "androidVersionCode !== 126"),
        ("Android versionCode 125", "Android versionCode 126"),
    ],
}
for rel, pairs in replacements.items():
    s = read(rel)
    for old, new in pairs:
        s = s.replace(old, new)
    write(rel, s)

auth = read("scripts/test-firebase-auth.js")
auth = auth.replace("!== '9.0.2'", "!== '9.0.3'")
auth = auth.replace("Capacitor 9 SocialLogin dependency is missing", "Capacitor 9 SocialLogin 9.0.3 recovery dependency is missing")
auth = auth.replace(
    "if (!google.includes('reauth?clearGoogleSession()') || !google.includes('اضغط تسجيل الدخول بحساب Google مرة أخرى')) fail('Google [16] reauthentication recovery must clear stale session and require manual retry');",
    "if (google.includes('reauth?clearGoogleSession()')) fail('Google [16] recovery must remain inside SocialLogin 9.0.3 and must not logout after its retry');\nconst cap = JSON.parse(read('capacitor.config.json'));\nif (cap.plugins?.SocialLogin?.providers?.google !== true) fail('Google provider must be explicitly enabled in Capacitor config');\nif (!google.includes('تعذّر إكمال تسجيل الدخول إلى Google بعد إعادة المحاولة')) fail('Google [16] retry failure needs a user-facing recovery message');"
)
write("scripts/test-firebase-auth.js", auth)

about = read("www/v8.js").replace('NEWS_VERSION="v1-build125"', 'NEWS_VERSION="v1-build126"')
write("www/v8.js", about)
write("README.md", read("README.md").replace(chr(96)+"125"+chr(96), chr(96)+"126"+chr(96)))
setup = read("GOOGLE_SETUP.md")
setup = setup.replace(
    "## معالجة جلسة Google المتبقية في Build 125\n\n- عند تسجيل الخروج من حساب Google، يمسح التطبيق أيضًا جلسة Google المحفوظة داخل الإضافة، وليس جلسة Firebase المحلية فقط.\n- إذا رجع Credential Manager بالخطأ [16] Account reauth failed، يمسح التطبيق جلسة Google العالقة ويطلب من المستخدم الضغط على تسجيل الدخول مرة أخرى. لا يعيد المحاولة تلقائيًا.",
    "## معالجة خطأ Google [16] في Build 126\n\n- تمت ترقية "+chr(96)+"@capgo/capacitor-social-login"+chr(96)+" إلى "+chr(96)+"9.0.3"+chr(96)+". هذا الإصدار يعالج أول خطأ "+chr(96)+"[16] Account reauth failed"+chr(96)+" داخل Credential Manager: يمسح حالة اختيار الحساب المحفوظة ثم يعيد المحاولة مرة واحدة بنافذة اختيار الحساب المعتادة.\n- لا يمسح التطبيق جلسة Google مباشرة بعد فشل المحاولة؛ حتى لا يلغي آلية الإصلاح الداخلية في الإضافة. ويظل تنظيف الجلسة مخصصًا لتسجيل الخروج الصريح من التطبيق.\n- تم تفعيل مزوّد Google صراحة في "+chr(96)+"capacitor.config.json"+chr(96)+" قبل توليد مشروع Android."
)
write("GOOGLE_SETUP.md", setup)
write("RELEASE_NOTES_V1_BUILD126.md", """# Build 126 — Google Sign-In recovery

- Upgrade @capgo/capacitor-social-login from 9.0.2 to 9.0.3.
- Use the plugin's native recovery for Google Credential Manager [16] Account reauth failed: clear cached credential-selection state and retry once with the standard account picker.
- Explicitly enable the Google provider in Capacitor config before generating Android.
- Keep the Firebase project, package name, Web OAuth Client ID, registered Play App Signing SHA-1 and upload-key SHA-1 unchanged.
- Preserve Build125 adhan stop controls, iqama defaults, Quran data and the disabled R8/resource shrinking release configuration.
""")
print("Build 126 Google Sign-In 9.0.3 upgrade and source checks applied.")
