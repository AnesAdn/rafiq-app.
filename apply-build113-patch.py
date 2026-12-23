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

# ---- Build 115 additions: Google auth diagnostics and controllable adhan ----
pkg_path = root / "package.json"
pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
current_code = pkg.get("release", {}).get("androidVersionCode")
if current_code not in (113, 115):
    raise SystemExit(f"Expected Build 113 before Build 115, found {current_code!r}")
pkg.setdefault("release", {})["androidVersionCode"] = 115
verify_cmd = pkg.get("scripts", {}).get("verify", "")
if "test-adhan-controls.js" not in verify_cmd:
    pkg["scripts"]["verify"] = verify_cmd + " && node scripts/test-adhan-controls.js"
pkg_path.write_text(json.dumps(pkg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

tick = chr(96)
for rel in ["scripts/test-release-integrity.js", "scripts/test-native-media-contract.js", "scripts/test-app-experience.js", "scripts/test-daily-rewards.js", "scripts/verify-project.js"]:
    p = root / rel
    s = p.read_text(encoding="utf-8")
    for old, new in [
        ("androidVersionCode !== 113", "androidVersionCode !== 115"),
        ("androidVersionCode!==113", "androidVersionCode!==115"),
        ("versionCode 113", "versionCode 115"),
        ("v1 / 113", "v1 / 115"),
        ("'" + tick + "113" + tick + "'", "'" + tick + "115" + tick + "'"),
        ("'" + tick + "112" + tick + "'", "'" + tick + "115" + tick + "'"),
        ("v1 / Android versionCode 113", "v1 / Android versionCode 115"),
        ("!readme.includes('" + tick + "113" + tick + "')", "!readme.includes('" + tick + "115" + tick + "')"),
        ("!readme.includes('" + tick + "114" + tick + "')", "!readme.includes('" + tick + "115" + tick + "')"),
    ]:
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8")

for rel in ["scripts/test-app-experience.js", "www/v8.js"]:
    p = root / rel
    s = p.read_text(encoding="utf-8")
    s = s.replace('NEWS_VERSION="v1-build113"', 'NEWS_VERSION="v1-build115"')
    s = s.replace('NEWS_VERSION="v1-build114"', 'NEWS_VERSION="v1-build115"')
    p.write_text(s, encoding="utf-8")

readme_path = root / "README.md"
readme = readme_path.read_text(encoding="utf-8")
for old in ["112", "113", "114"]:
    readme = readme.replace(old, "115")
readme_path.write_text(readme, encoding="utf-8")

replace_once("www/index.html",
'''   <div class="set"><span>صوت تنبيه الصلاة</span><select id="ssn"><option value="0">النغمة الافتراضية</option><option value="1">🕌 الحرم المكي</option><option value="2">🕌 الحرم المدني</option><option value="3">🕌 المسجد الأقصى</option><option value="4">🕌 مشاري العفاسي</option><option value="5">🕌 الجزائر</option></select></div>
   <div class="set" id="adrow">''',
'''   <div class="set"><span>صوت تنبيه الصلاة</span><select id="ssn"><option value="0">النغمة الافتراضية</option><option value="1">🕌 الحرم المكي</option><option value="2">🕌 الحرم المدني</option><option value="3">🕌 المسجد الأقصى</option><option value="4">🕌 مشاري العفاسي</option><option value="5">🕌 الجزائر</option></select></div>
   <div class="set"><span>تشغيل صوت الأذان</span><select id="sadon"><option value="1">مفعّل</option><option value="0">متوقف</option></select></div>
   <div class="set" style="display:block"><span style="display:block;margin-bottom:8px">الصلوات التي يُرفع فيها الأذان</span><div id="adprayer-controls" style="display:flex;flex-wrap:wrap;gap:10px;align-items:center"></div></div>
   <div class="set" id="adrow">''')

replace_once("www/index.html",
'''const S=Object.assign({m:"mwl",asr:1,th:"auto"},st.get("s",{}));''',
'''const S=Object.assign({m:"mwl",asr:1,th:"auto",sn:"4",ad:"1",ap:"11111"},st.get("s",{}));''')

replace_once("www/index.html",
''' if(!/^[0-5]$/.test(S.sn||"")){S.sn="5";st.set("s",S)}''',
''' if(S.adhanDefaultMigration!=="115"){
  if(!/^[0-5]$/.test(S.sn||"")||S.sn==="5")S.sn="4";
  S.adhanDefaultMigration="115";st.set("s",S)
 }
 if(!/^[0-5]$/.test(S.sn||"")){S.sn="4";st.set("s",S)}
 if(!/^[01]$/.test(S.ad||"")){S.ad="1";st.set("s",S)}
 if(!/^[01]{5}$/.test(S.ap||"")){S.ap="11111";st.set("s",S)}''')

replace_once("www/index.html",
''' var sn=$$("ssn"),adn=$$("adnote"),adt=$$("adtest");
 if(sn){sn.value=ADOK?S.sn:"0";sn.onchange=function(){if(sn.value!=="0"&&!ADOK){sn.value="0";return}S.sn=sn.value;st.set("s",S)}}''',
''' var sn=$$("ssn"),adn=$$("adnote"),adt=$$("adtest"),adOn=$("sadon"),adPrayerBox=$("adprayer-controls");
 var AD_PRAYERS=["الفجر","الظهر","العصر","المغرب","العشاء"];
 function adPrayerEnabled(name){var i=AD_PRAYERS.indexOf(name);return S.ad==="1"&&i>=0&&(S.ap||"11111").charAt(i)==="1"}
 if(sn){sn.value=ADOK?S.sn:"0";sn.onchange=function(){if(sn.value!=="0"&&!ADOK){sn.value="0";return}S.sn=sn.value;st.set("s",S)}}
 if(adOn){adOn.value=S.ad;adOn.onchange=function(){S.ad=adOn.value==="0"?"0":"1";st.set("s",S);setTimeout(again,350)}}
 if(adPrayerBox){
  adPrayerBox.innerHTML=AD_PRAYERS.map(function(name,i){return '<label style="display:inline-flex;align-items:center;gap:5px;padding:5px 8px;border:1px solid var(--bd,#ddd);border-radius:10px"><input type="checkbox" data-ad-prayer="'+i+'" '+((S.ap||"11111").charAt(i)==="1"?'checked':'')+'><span>'+name+'</span></label>'}).join("");
  adPrayerBox.querySelectorAll("input[data-ad-prayer]").forEach(function(box){box.addEventListener("change",function(){var bits=(S.ap||"11111").split("");bits[+box.getAttribute("data-ad-prayer")]=box.checked?"1":"0";S.ap=bits.join("");st.set("s",S);setTimeout(again,350)})})
 }''')

replace_once("www/index.html",
''' var at2=$$("adtest2");if(at2)at2.onclick=function(){if(!(window.Capacitor&&Capacitor.isNativePlatform&&Capacitor.isNativePlatform())){alert("متاح في تطبيق الأندرويد فقط");return}pushNative([["الفجر",Date.now()+10000]]);at2.textContent="⏳ أغلق الشاشة وانتظر…";setTimeout(function(){at2.textContent="🔔 جرّب بعد 10 ثوانٍ"},12000)};''',
''' var at2=$$("adtest2");if(at2)at2.onclick=function(){if(!(window.Capacitor&&Capacitor.isNativePlatform&&Capacitor.isNativePlatform())){alert("متاح في تطبيق الأندرويد فقط");return}if(!adPrayerEnabled("الفجر")){at2.textContent="فعّل أذان الفجر أولًا";setTimeout(function(){at2.textContent="🔔 جرّب بعد 10 ثوانٍ"},2200);return}pushNative([["الفجر",Date.now()+10000]]);at2.textContent="⏳ أغلق الشاشة وانتظر…";setTimeout(function(){at2.textContent="🔔 جرّب بعد 10 ثوانٍ"},12000)};''')

replace_once("www/index.html",
''' function sig(){return JSON.stringify([pos.lat.toFixed(2),pos.lng.toFixed(2),S.m,S.asr,S.al,S.bf,S.dk,S.sn,ADOK,new Date().toDateString(),localStorage.getItem("v15_adj")])}''',
''' function sig(){return JSON.stringify([pos.lat.toFixed(2),pos.lng.toFixed(2),S.m,S.asr,S.al,S.bf,S.dk,S.sn,S.ad,S.ap,ADOK,new Date().toDateString(),localStorage.getItem("v15_adj")])}''')

replace_once("www/index.html",
''' function pushNative(extra){try{var P=window.Capacitor&&Capacitor.Plugins;if(!P||!P.Preferences)return;var out=extra||[],now0=Date.now(),t0=new Date();
  for(var d=0;d<14;d++){var day=new Date(t0.getFullYear(),t0.getMonth(),t0.getDate()+d),t=calc(day,pos.lat,pos.lng,-day.getTimezoneOffset()/60);
   t.forEach(function(x){if(x[0]==="الشروق"||isNaN(x[1]))return;var a=new Date(day.getFullYear(),day.getMonth(),day.getDate(),0,Math.round(x[1]*60)).getTime();if(a>now0)out.push([x[0],a])})}
  P.Preferences.set({key:"adhan_times",value:JSON.stringify(out)})}catch(e){}}''',
''' function pushNative(extra){try{var P=window.Capacitor&&Capacitor.Plugins;if(!P||!P.Preferences)return;var out=[],now0=Date.now(),t0=new Date();
  if(S.ad==="1"){
   (extra||[]).forEach(function(x){if(x&&x.length===2&&adPrayerEnabled(x[0])&&+x[1]>now0)out.push([x[0],+x[1]])});
   for(var d=0;d<14;d++){var day=new Date(t0.getFullYear(),t0.getMonth(),t0.getDate()+d),t=calc(day,pos.lat,pos.lng,-day.getTimezoneOffset()/60);
    t.forEach(function(x){if(x[0]==="الشروق"||isNaN(x[1])||!adPrayerEnabled(x[0]))return;var a=new Date(day.getFullYear(),day.getMonth(),day.getDate(),0,Math.round(x[1]*60)).getTime();if(a>now0)out.push([x[0],a])})}
  }
  P.Preferences.set({key:"adhan_times",value:JSON.stringify(out)})}catch(e){}}''')

replace_once("www/index.html",
'''try{Object.assign(D,{"تنبيه قبل الصلاة":["Reminder before prayer","Rappel avant la prière","Namazdan önce hatırlat"],''',
'''try{Object.assign(D,{"تشغيل صوت الأذان":["Adhan sound","Son de l'adhan","Ezan sesi"],"الصلوات التي يُرفع فيها الأذان":["Prayers with adhan","Prières avec adhan","Ezan okunacak namazlar"],"مفعّل":["On","Activé","Açık"],"متوقف":["Off","Arrêté","Kapalı"],"تنبيه قبل الصلاة":["Reminder before prayer","Rappel avant la prière","Namazdan önce hatırlat"],''')

replace_once("native-assets/adhan/PrayerAlarmScheduler.java.tpl",
'''            if (!"1".equals(s.optString("al", "1"))) return;
            String voice = s.optString("sn", "5");
            if (!voice.matches("[0-5]")) voice = "5";''',
'''            if (!"1".equals(s.optString("ad", "1"))) return;
            String voice = s.optString("sn", "4");
            if (!voice.matches("[0-5]")) voice = "4";''')
replace_once("native-assets/adhan/AdhanAlarmReceiver.java.tpl", 'if (voice == null) voice = "5";', 'if (voice == null) voice = "4";')
replace_once("native-assets/adhan/AdhanService.java.tpl", 'if (voice == null) voice = "5";', 'if (voice == null) voice = "4";')

replace_once("native-assets/widget/MainActivity.java.tpl",
'''                if ("s".equals(key) || "loc".equals(key) || "adhan_times".equals(key)) {
                    try { PrayerAlarmScheduler.schedule(ctx); } catch (Throwable ignored) { }
                }''',
'''                if ("s".equals(key) || "loc".equals(key) || "adhan_times".equals(key)) {
                    if ("s".equals(key)) {
                        try {
                            org.json.JSONObject settings = new org.json.JSONObject(prefs.getString("s", "{}"));
                            if ("0".equals(settings.optString("ad", "1"))) ctx.stopService(new Intent(ctx, AdhanService.class));
                        } catch (Throwable ignored) { }
                    }
                    try { PrayerAlarmScheduler.schedule(ctx); } catch (Throwable ignored) { }
                }''')

replace_once("scripts/verify-project.js",
'''if (!hasFirebaseClient) throw new Error('google-services.json is missing the current Android package');
if (patch.includes('if(false){fs.copyFileSync(gs'))''',
'''if (!hasFirebaseClient) throw new Error('google-services.json is missing the current Android package');
const currentFirebaseClient=(googleServices.client||[]).find(c=>c.client_info&&c.client_info.android_client_info&&c.client_info.android_client_info.package_name===appId);
if (!(currentFirebaseClient.oauth_client||[]).some(o=>o.client_type===1)) console.warn('FIREBASE OAUTH ACTION REQUIRED: the current package has a Web OAuth client but no Android OAuth client (type 1). Register the Play App Signing and upload-key SHA-1 fingerprints in Firebase/Google Cloud, then replace native-assets/google-services.json.');
if (patch.includes('if(false){fs.copyFileSync(gs'))''')

(root / "GOOGLE_SETUP.md").write_text("""# إعداد Google Sign-In وFirebase — رفيق المسلم v1 / Build 115

حزمة Android المعتمدة: com.muslimpartnerstudio.rafiqalmuslim2.

## نتيجة الفحص

ملف native-assets/google-services.json يحتوي تطبيق Android بالحزمة الحالية ومعرّف OAuth Web client، لكنه لا يحتوي Android OAuth client من النوع 1 لهذه الحزمة. يوجد Client Android قديم للحزمة com.muslimpartnerstudio.rafiqalmuslim فقط. هذا النقص يفسّر الخطأ [16] Account reauth failed / DEVELOPER_ERROR؛ لا يمكن إنشاء Android OAuth client بمجرد تعديل JSON محليًا.

## بصمات الشهادات

أضف إلى تطبيق Firebase Android بالحزمة الحالية:

- Google Play App Signing SHA-1: 4A:F2:5C:AF:EC:65:E7:27:A9:92:12:12:AD:7C:D7:7E:27:21:0B:C9 (البصمة التي نسختها من صفحة App signing في Play Console).
- Upload key SHA-1: 83:EE:34:35:47:EB:DC:E0:46:A9:95:7B:1D:22:58:24:3B:43:61:AA (مستخرجة من شهادة AAB Build 114 الموقّع بمفتاح الرفع الحالي).
- Upload key SHA-256: 28:7D:4F:9B:00:3E:78:49:B2:E7:BB:EB:85:27:51:94:AB:FA:95:10:C3:87:D0:DB:77:BE:2D:1D:12:88:3E:1C.

أضف أيضًا Play App Signing SHA-256 إذا كان ظاهرًا في Play Console. بصمة App Signing هي المستخدمة عند تثبيت التطبيق من Google Play؛ وبصمة Upload key تفيد عند تثبيت نسخة موقّعة بمفتاح الرفع.

## الخطوات المطلوبة

1. Firebase Console → المشروع rafiq-al-muslim-adn → Project settings → تطبيق Android بالحزمة الحالية.
2. أضف بصمتي SHA-1 أعلاه وSHA-256 المتاح لكل شهادة.
3. Authentication → Sign-in method: تأكد من تفعيل Google وضبط بريد الدعم.
4. Google Cloud Console → APIs & Services → Credentials: تأكد من وجود Android OAuth client للحزمة الحالية والبصمات الصحيحة، ولا تستخدم Client الخاص بالحزمة القديمة.
5. نزّل google-services.json مجددًا من إعدادات تطبيق Android الحالي واستبدل native-assets/google-services.json. يجب أن يظهر داخل client الخاص بالحزمة الحالية OAuth client من النوع 1 إضافة إلى Web client من النوع 3.
6. أبقِ Web client ID متطابقًا بين native-assets/google-web-client-id.txt وwww/google-auth-config.js وgoogle-services.json. لا تضع Client Secret في التطبيق.
7. اختبر الدخول عبر تثبيت التطبيق من رابط الاختبار الداخلي في Google Play لاستخدام شهادة App Signing.

مهم: تسجيل بصمات الشهادات وإنشاء Android OAuth client يتطلب إجراءً من لوحة Firebase/Google Cloud. أضاف Build 115 طباعة بصمة AAB في سجل CI لتسهيل التحقق مستقبلًا.

لا ترفع ملف keystore أو كلمات مروره أو OAuth Client Secret إلى المستودع.
""", encoding="utf-8")

test = """'use strict';
const fs=require('fs');
const fail=m=>{throw new Error('Adhan controls: '+m)};
const index=fs.readFileSync('www/index.html','utf8');
const scheduler=fs.readFileSync('native-assets/adhan/PrayerAlarmScheduler.java.tpl','utf8');
const receiver=fs.readFileSync('native-assets/adhan/AdhanAlarmReceiver.java.tpl','utf8');
const service=fs.readFileSync('native-assets/adhan/AdhanService.java.tpl','utf8');
const activity=fs.readFileSync('native-assets/widget/MainActivity.java.tpl','utf8');
const pkg=JSON.parse(fs.readFileSync('package.json','utf8'));
if(pkg.release?.androidVersionCode!==115)fail('package versionCode must be 115');
for(const t of ['id="sadon"','id="adprayer-controls"','S.adhanDefaultMigration!=="115"','S.sn="4"','function adPrayerEnabled(name)','S.ad,S.ap','value:JSON.stringify(out)'])if(!index.includes(t))fail('missing UI/state/native scheduling token '+t);
if(!index.includes('if(S.ad==="1")')||!index.includes('S.ad==="1"&&i>=0'))fail('global/per-prayer switches must gate adhan');
if(!scheduler.includes('s.optString("ad", "1")')||!scheduler.includes('s.optString("sn", "4")'))fail('native scheduler must honor global switch and Mishary default');
if(!receiver.includes('if (voice == null) voice = "4";')||!service.includes('if (voice == null) voice = "4";'))fail('native fallbacks must use Mishary');
if(!activity.includes('ctx.stopService(new Intent(ctx, AdhanService.class))'))fail('turning off adhan must stop current playback');
for(const f of ['www/adhan/ad4.mp3','www/adhan/af4.mp3'])if(!fs.existsSync(f))fail('Mishary audio asset missing: '+f);
const gs=JSON.parse(fs.readFileSync('native-assets/google-services.json','utf8'));
const app=gs.client?.find(c=>c.client_info?.android_client_info?.package_name==='com.muslimpartnerstudio.rafiqalmuslim2');
if(!app||(app.oauth_client||[]).every(o=>o.client_type!==3))fail('matching Web OAuth client must remain present');
if(!(app.oauth_client||[]).some(o=>o.client_type===1))console.warn('WARNING: Firebase needs Android OAuth client type 1 for the current package and signing SHA-1 fingerprints.');
console.log('Adhan controls OK: Mishary defaults, master switch, per-prayer settings and audio assets verified.');
"""
(root / "scripts/test-adhan-controls.js").write_text(test, encoding="utf-8")
(root / "RELEASE_NOTES_V1_BUILD115.md").write_text("""# Build 115 — Google sign-in and adhan

- Set Mishary Alafasy as the default adhan voice, including Fajr audio.
- Add a master adhan switch and independent switches for the five prayers.
- Turning off adhan cancels future alarms and stops current playback.
- Keep pre-prayer reminders and adhkar notifications separate from adhan audio.
- Add upload-key certificate fingerprints and Google OAuth setup diagnostics.
- Preserve the existing Google Web OAuth configuration and document the missing Android OAuth client registration required in Firebase/Google Cloud.

Firebase Console registration is still required before Google sign-in can be confirmed end-to-end.
""", encoding="utf-8")

print("Build 115 source patch applied.")

