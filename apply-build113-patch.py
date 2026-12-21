#!/usr/bin/env python3
"""Apply the reviewed Build 113 account-deletion/privacy source patch to an extracted app2.zip."""
from pathlib import Path
import json, sys
root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()

def replace_once(rel, old, new):
    p = root / rel
    s = p.read_text(encoding="utf-8")
    if new in s:
        return
    if old not in s:
        raise SystemExit(f"Patch anchor missing in {rel}: {old[:90]!r}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")

old_del = ''' function del(){if(!confirm("سيُحذف حسابك وبياناته المحفوظة في السحابة. متابعة؟"))return;
  api("DELETE",docUrl()).then(function(r){if(!r.ok&&r.status!==404)throw new Error("SYNC "+r.status);return token()}).then(function(t){return post(ID+"delete?key="+FB.apiKey,{idToken:t})}).then(function(){A=null;save();try{localStorage.removeItem("acc_mod");localStorage.removeItem("acc_last")}catch(e){}draw()}).catch(function(x){msg(why(x))})}'''
new_del = ''' function del(){if(!confirm("سيُحذف حساب تسجيل الدخول ونسخته الاحتياطية السحابية. ستبقى بيانات هذا الجهاز ما لم تحذف بيانات التطبيق من إعدادات Android. متابعة؟"))return;
  var deleteToken="",cloudBackup=null,cloudWasPresent=false;
  token().then(function(t){deleteToken=t;return appCheckHeaders({"Authorization":"Bearer "+t,"Content-Type":"application/json"})}).then(function(headers){return fetch(docUrl(),{method:"GET",headers:headers}).then(function(r){if(r.status===404)return null;if(!r.ok)throw new Error("تعذّر التحقق من النسخة السحابية ("+r.status+")");return r.json()})}).then(function(doc){cloudBackup=doc;cloudWasPresent=!!doc;return appCheckHeaders({"Authorization":"Bearer "+deleteToken,"Content-Type":"application/json"})}).then(function(headers){return fetch(docUrl(),{method:"DELETE",headers:headers})}).then(function(r){if(!r.ok&&r.status!==404)throw new Error("تعذّر حذف النسخة السحابية ("+r.status+")");return post(ID+"delete?key="+FB.apiKey,{idToken:deleteToken})}).then(function(){A=null;save();try{localStorage.removeItem("acc_mod");localStorage.removeItem("acc_last")}catch(e){}draw();msg("تم حذف حسابك ونسخته الاحتياطية السحابية. بقيت بيانات هذا الجهاز محليًا.",true)}).catch(function(x){
   if(!deleteToken||!cloudWasPresent||!cloudBackup||!cloudBackup.fields){msg(why(x));return}
   appCheckHeaders({"Authorization":"Bearer "+deleteToken,"Content-Type":"application/json"}).then(function(headers){return fetch(docUrl(),{method:"PATCH",headers:headers,body:JSON.stringify({fields:cloudBackup.fields})})}).then(function(r){if(!r.ok)throw new Error("RESTORE "+r.status);msg("تعذّر إكمال حذف الحساب، وتمت استعادة النسخة السحابية. "+why(x))}).catch(function(restoreError){msg("تعذّر إكمال حذف الحساب أو تأكيد استعادة النسخة السحابية. لا تسجّل الخروج؛ تواصل مع الدعم فورًا. "+why(restoreError))})
  })}'''
replace_once("www/index.html", old_del, new_del)
replace_once('www/index.html', '<button class="btn" id="accd">حذف الحساب</button></div>\';', '<button class="btn" id="accd">حذف الحساب</button><p class="mut" style="font-size:12px;margin:8px 0 0"><a href="https://rafiq-al-muslim-dz.pages.dev/delete-account.html" target="_blank" rel="noopener noreferrer">طلب حذف الحساب عبر الموقع</a></p></div>\';')
replace_once("scripts/test-firebase-auth.js", "'function refreshVerificationStatus()'])", "'function refreshVerificationStatus()','https://rafiq-al-muslim-dz.pages.dev/delete-account.html','function del(){','cloudBackup.fields','method:\"PATCH\"','تم حذف حسابك ونسخته الاحتياطية السحابية'])")
pkg_path = root / 'package.json'
pkg = json.loads(pkg_path.read_text(encoding='utf-8'))
if pkg.get('release', {}).get('androidVersionCode') not in (112, 113):
    raise SystemExit('Unexpected Android versionCode; refusing to overwrite it')
pkg['release']['androidVersionCode'] = 113
pkg_path.write_text(json.dumps(pkg, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
for rel in ['scripts/test-release-integrity.js','scripts/test-native-media-contract.js','scripts/test-app-experience.js','scripts/test-daily-rewards.js','scripts/verify-project.js']:
    p=root/rel; s=p.read_text(encoding='utf-8')
    s=s.replace('androidVersionCode !== 112','androidVersionCode !== 113').replace('androidVersionCode!==112','androidVersionCode!==113')
    s=s.replace('versionCode 112','versionCode 113').replace('v1 / 112','v1 / 113').replace('v1 / Android versionCode 112','v1 / Android versionCode 113')
    p.write_text(s,encoding='utf-8')
replace_once('scripts/test-app-experience.js', 'NEWS_VERSION="v1-build112"', 'NEWS_VERSION="v1-build113"')
replace_once('scripts/test-app-experience.js', "'`112`'", "'`113`'")
replace_once('scripts/test-app-experience.js', 'length !== 9', 'length !== 10')
replace_once('www/v8.js', 'NEWS_VERSION="v1-build112"', 'NEWS_VERSION="v1-build113"')
for old,new in [
('"نسخ احتياطي محلي أكثر أمانًا: لا يتضمن بيانات تسجيل الدخول، ويتحقق من الملف قبل الاستعادة."]','"نسخ احتياطي محلي أكثر أمانًا: لا يتضمن بيانات تسجيل الدخول، ويتحقق من الملف قبل الاستعادة.","إتاحة حذف الحساب والنسخة السحابية من التطبيق، مع صفحة ويب مستقلة لطلب الحذف."]'),
('"Local backups are safer: login credentials are excluded, and files are validated before restore."]','"Local backups are safer: login credentials are excluded, and files are validated before restore.","Account deletion now covers the cloud backup, with a separate public web page for deletion requests."]'),
('"Les sauvegardes locales sont plus sûres : les identifiants sont exclus et le fichier est vérifié avant restauration."]','"Les sauvegardes locales sont plus sûres : les identifiants sont exclus et le fichier est vérifié avant restauration.","La suppression du compte couvre la sauvegarde cloud, avec une page Web dédiée aux demandes de suppression."]'),
('"Yerel yedekler artık daha güvenli: oturum bilgileri dışarıda bırakılır ve geri yüklemeden önce dosya doğrulanır."]','"Yerel yedekler artık daha güvenli: oturum bilgileri dışarıda bırakılır ve geri yüklemeden önce dosya doğrulanır.","Hesap silme işlemi bulut yedeğini de kapsar; silme talepleri için ayrı bir web sayfası sunulur."]')]:
    replace_once('www/v8.js',old,new)
replace_once('README.md','`112`','`113`')
notes = '''# Build 113 — Safer account deletion and privacy transparency

- Add a public account-deletion request page to the Rafiq Al-Muslim website.
- Align the public privacy policy with the in-app deletion flow and clearly explain that device-local data is not erased automatically.
- Add a direct link to the deletion-request page in the signed-in account screen.
- Read and retain the cloud backup before deletion; if Firebase Authentication deletion fails after the cloud document is removed, attempt to restore the backup and report the outcome.
- Keep the visible release label at v1 and increase Android versionCode to 113.

Source-level verification and CI build success do not replace testing the signed APK on physical Android devices.
'''
notes_path=root/'RELEASE_NOTES_V1_BUILD113.md'
if not notes_path.exists(): notes_path.write_text(notes,encoding='utf-8')
print('Build 113 source patch applied.')
